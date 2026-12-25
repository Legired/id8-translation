// Moteur de l'installateur : applique traduction.dat (des differences, pas des fichiers du jeu) au jeu du joueur.
// Compile sur place par installer.ps1 avec le compilateur fourni dans Windows : rester en C# 5.
using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Security.Cryptography;
using System.Text;
public class Arret : Exception { public Arret(string m) : base(m) { } }
public static class Moteur {
    class Ligne { public string genre, chemin, sha1, sha2, entree; public long t1, t2; }
    class Entree { public int i; public string nom; public uint drap; public int parent; public int taille, stock; public long secteur; }
    static bool fr; const string SAUVE = "sauvegarde-traduction", JOURNAL = "journal.txt", ARCHIVE = "data/ACROBATA.xaf", ARCHIVE2 = "data/ACROBATA_PATCH.xaf"; const int SECTEUR = 0x800;
    static string D(string f, string e) { return fr ? f : e; }
    static void Dire(string f, string e) { Console.WriteLine(D(f, e)); }
    static string Chemin(string racine, string c) { return Path.Combine(racine, c.Replace('/', '\\')); }
    static string Hexa(byte[] h) { return BitConverter.ToString(h).Replace("-", "").ToLowerInvariant(); }
    static string Sha(byte[] b) { using (SHA1 s = SHA1.Create()) return Hexa(s.ComputeHash(b)); }
    static string ShaFichier(string p) { using (SHA1 s = SHA1.Create()) using (FileStream f = File.OpenRead(p)) return Hexa(s.ComputeHash(f)); }

    // ---- differences
    static byte[] Appliquer(byte[] a, byte[] d, long taille) {
        byte[] r = new byte[taille]; int p = 0, q = 0;
        while (p < d.Length) {
            if (d[p] == 1) { int n = BitConverter.ToInt32(d, p + 1); Buffer.BlockCopy(d, p + 5, r, q, n); p += 5 + n; q += n; }
            else { int o = BitConverter.ToInt32(d, p + 1), n = BitConverter.ToInt32(d, p + 5); Buffer.BlockCopy(a, o, r, q, n); p += 9; q += n; }
        }
        if (q != taille) throw new Arret(D("traduction.dat est abîmé.", "traduction.dat is damaged.")); return r;
    }
    static uint[] table;
    static uint Crc(byte[] b, int o, int n) {
        if (table == null) { uint[] t = new uint[256]; for (uint k = 0; k < 256; k++) { uint c = k; for (int j = 0; j < 8; j++) c = (c & 1) != 0 ? 0xEDB88320 ^ (c >> 1) : c >> 1; t[k] = c; } table = t; }
        uint x = 0xFFFFFFFF; for (int k = 0; k < n; k++) x = table[(x ^ b[o + k]) & 255] ^ (x >> 8); return x ^ 0xFFFFFFFF;
    }
    // Modifie l'executable du joueur ; null si ses octets ne sont pas ceux attendus aux endroits a changer.
    static byte[] Exe(byte[] a, byte[] d) {
        int t1 = BitConverter.ToInt32(d, 0), t2 = BitConverter.ToInt32(d, 4), n = BitConverter.ToInt32(d, 8), p = 12; if (a.Length != t1) return null;
        byte[] r = new byte[t2]; Buffer.BlockCopy(a, 0, r, 0, t1);
        for (int k = 0; k < n; k++) {
            int o = BitConverter.ToInt32(d, p), l = BitConverter.ToInt32(d, p + 4); uint c = BitConverter.ToUInt32(d, p + 8); p += 12;
            if (Crc(a, o, l) != c) return null; Buffer.BlockCopy(d, p, r, o, l); p += l;
        }
        Buffer.BlockCopy(d, p, r, t1, t2 - t1); return r;
    }

    // ---- archives .xaf
    static byte[] Lire(Stream f, long pos, int n) { byte[] b = new byte[n]; f.Position = pos; int k = 0; while (k < n) { int m = f.Read(b, k, n - k); if (m <= 0) throw new EndOfStreamException(); k += m; } return b; }
    static Dictionary<string, Entree> Entrees(Stream f) {
        byte[] h = Lire(f, 0, 0x100); if (Encoding.ASCII.GetString(h, 0, 4) != "xaf0") throw new Arret(D("ACROBATA.xaf n'est pas une archive du jeu.", "ACROBATA.xaf is not a game archive."));
        int n = BitConverter.ToInt32(h, 12); byte[] t = Lire(f, 0x100, n * 0xB0); Encoding sj = Encoding.GetEncoding(932); Entree[] es = new Entree[n];
        for (int k = 0; k < n; k++) {
            int o = k * 0xB0, l = 0; while (l < 0x80 && t[o + l] != 0) l++; int c = o + 0x80;
            es[k] = new Entree { i = k, nom = sj.GetString(t, o, l), drap = BitConverter.ToUInt32(t, c), parent = BitConverter.ToInt32(t, c + 4), taille = BitConverter.ToInt32(t, c + 20), stock = BitConverter.ToInt32(t, c + 24), secteur = BitConverter.ToUInt32(t, c + 32) };
        }
        Dictionary<string, Entree> r = new Dictionary<string, Entree>();
        foreach (Entree e in es) { if ((e.drap & 1) == 0) continue; string s = e.nom; int p = e.parent; while (p != 0) { s = es[p].nom + "/" + s; p = es[p].parent; } r[s] = e; }
        return r;
    }
    static byte[] Lzw(byte[] d, int debut, int taille) {
        byte[] r = new byte[taille]; int q = 0; int[] ou = new int[4096], lg = new int[4096]; int nb = 256, larg = 9, pos = debut, bits = 0; uint acc = 0; int po = -1, pl = 0;
        while (q < taille) {
            while (bits < larg) { if (pos >= d.Length) throw new Arret(D("ACROBATA.xaf est abîmé.", "ACROBATA.xaf is damaged.")); acc = (acc << 8) | d[pos++]; bits += 8; }
            bits -= larg; int code = (int)(acc >> bits); acc &= (1u << bits) - 1; int o, l, ici = q;
            if (code < 256) { if (q < taille) r[q++] = (byte)code; l = 1; }
            else {
                if (code < nb) { o = ou[code]; l = lg[code]; } else { o = po; l = pl + 1; }
                for (int k = 0; k < l && q < taille; k++) r[q++] = r[o + k];
            }
            if (po >= 0) { ou[nb] = po; lg[nb] = pl + 1; nb++; }    // precedent + premier octet de celui-ci : deja a la suite dans la sortie
            po = ici; pl = l;
            if (nb == (1 << larg) - 1) { if (larg < 12) larg++; else { nb = 256; larg = 9; po = -1; } }
        }
        return r;
    }
    static byte[] Contenu(Stream f, Entree e) { byte[] b = Lire(f, e.secteur * SECTEUR, e.stock); return b.Length > 4 && b[0] == 'Y' && b[1] == 'S' ? Lzw(b, 4, e.taille) : b; }

    // ---- fichiers fabriques a partir du jeu du joueur (genre I)
    // Transparence d'une texture DXT5, un octet par point : meme calcul que alpha_dxt5 dans fabriquer.py.
    static byte[] Alpha(byte[] b, int pos, int l, int h) {
        byte[] r = new byte[l * h]; int[] c = new int[8]; int p = pos + 128;
        for (int y = 0; y < h; y += 4) for (int x = 0; x < l; x += 4, p += 16) {
            int a = b[p], z = b[p + 1]; c[0] = a; c[1] = z;
            if (a > z) for (int i = 1; i < 7; i++) c[i + 1] = ((7 - i) * a + i * z + 3) / 7;
            else { for (int i = 1; i < 5; i++) c[i + 1] = ((5 - i) * a + i * z + 2) / 5; c[6] = 0; c[7] = 255; }
            ulong bits = 0; for (int i = 0; i < 6; i++) bits |= (ulong)b[p + 2 + i] << (8 * i);
            for (int i = 0; i < 16; i++) r[(y + i / 4) * l + x + i % 4] = (byte)c[(int)((bits >> (3 * i)) & 7)];
        }
        return r;
    }
    static string[][] Sources(byte[] d) { return Array.ConvertAll(Encoding.UTF8.GetString(d, 4, BitConverter.ToInt32(d, 0)).Split('\n'), x => x.Split('\t')); }
    // Les fichiers modifies par la traduction sont lus dans la sauvegarde : il faut ceux d'origine.
    static byte[] Fabriquer(string jeu, byte[] d, long taille, Stream f, Stream f2, Dictionary<string, Entree> es, Dictionary<string, Entree> es2) {
        MemoryStream m = new MemoryStream();
        foreach (string[] c in Sources(d)) {
            byte[] a; Entree e;
            if (c[0] == "alpha") { string p = Chemin(Path.Combine(jeu, SAUVE), c[1]); a = Alpha(File.ReadAllBytes(File.Exists(p) ? p : Chemin(jeu, c[1])), int.Parse(c[2]), int.Parse(c[3]), int.Parse(c[4])); }
            else if (es2 != null && es2.TryGetValue(c[1], out e)) a = Contenu(f2, e);
            else a = Contenu(f, es[c[1]]);
            m.Write(a, 0, a.Length);
        }
        int n = 4 + BitConverter.ToInt32(d, 0); byte[] reste = new byte[d.Length - n]; Buffer.BlockCopy(d, n, reste, 0, reste.Length); return Appliquer(m.ToArray(), reste, taille);
    }

    // ---- sauvegarde et retour en arriere
    static void Ecrire(string p, byte[] b) { Directory.CreateDirectory(Path.GetDirectoryName(p)); File.WriteAllBytes(p, b); }
    static void Pousser(string de, string vers) { Directory.CreateDirectory(Path.GetDirectoryName(vers)); if (File.Exists(vers)) { File.SetAttributes(vers, FileAttributes.Normal); File.Delete(vers); } File.Move(de, vers); }
    static bool Remettre(string jeu) {
        string s = Path.Combine(jeu, SAUVE), j = Path.Combine(s, JOURNAL); if (!File.Exists(j)) return false;
        string[] L = File.ReadAllLines(j, Encoding.UTF8);
        foreach (string l in L) {
            if (l.Length < 3) continue; string c = l.Substring(2), ici = Chemin(jeu, c), garde = Chemin(s, c);
            if (l[0] == 'M') { if (File.Exists(garde)) Pousser(garde, ici); }                      // fichier modifie : l'original revient
            else if (l[0] == 'N' && File.Exists(ici)) { File.SetAttributes(ici, FileAttributes.Normal); File.Delete(ici); }   // fichier que nous avions ajoute
        }
        File.Delete(j); foreach (string d in Directory.GetDirectories(s)) Vider(d); if (Directory.GetFileSystemEntries(s).Length == 0) Directory.Delete(s); return true;
    }
    static void Vider(string d) { foreach (string x in Directory.GetDirectories(d)) Vider(x); if (Directory.GetFileSystemEntries(d).Length == 0) Directory.Delete(d); }

    public static bool EstJeu(string d) { return d.Length > 0 && File.Exists(Chemin(d, ARCHIVE)); }
    public static bool Retirer(string jeu, bool francais) {
        fr = francais; if (!Remettre(jeu)) { Dire("Aucune traduction à retirer ici.", "No translation to remove here."); return false; }
        Dire("Le jeu d'origine est remis.", "The original game is back."); return true;
    }
    static byte[] Donnee(ZipArchive z, string nom) { using (Stream s = z.GetEntry(nom).Open()) using (MemoryStream m = new MemoryStream()) { s.CopyTo(m); return m.ToArray(); } }

    public static void Installer(string jeu, string dat, bool francais) {
        fr = francais;
        using (ZipArchive z = ZipFile.OpenRead(dat)) {
            List<Ligne> L = new List<Ligne>(); string[] T = Encoding.UTF8.GetString(Donnee(z, "manifeste.txt")).Split(new[] { '\n' }, StringSplitOptions.RemoveEmptyEntries);
            for (int k = 1; k < T.Length; k++) { string[] c = T[k].Split('\t'); L.Add(new Ligne { genre = c[0], chemin = c[1], t1 = long.Parse(c[2]), sha1 = c[3], t2 = long.Parse(c[4]), sha2 = c[5], entree = c[6] }); }
            if (Remettre(jeu)) Dire("Une traduction était déjà installée : elle est retirée avant de mettre la nouvelle.", "A translation was already installed: it was removed before installing the new one.");
            // 1. tout controler avant de toucher a quoi que ce soit
            Dire("Vérification du jeu...", "Checking the game..."); long place = 100000000; List<string> exes = new List<string>(); List<byte[]> neufs = new List<byte[]>();
            List<Ligne> X = L.FindAll(l => l.genre == "X"); List<byte[]> dx = X.ConvertAll(l => Donnee(z, l.entree)); HashSet<string> comptes = new HashSet<string>();
            foreach (Ligne l in L) if (l.genre != "X" && comptes.Add(l.genre + l.chemin)) place += l.t2;
            foreach (string p in Directory.GetFiles(jeu, "*.exe")) {           // tous les .exe reconnus, quel que soit leur nom : on ne sait pas lequel le joueur lance
                if (X.TrueForAll(l => l.t1 != new FileInfo(p).Length)) continue; byte[] b = File.ReadAllBytes(p);
                for (int k = 0; k < X.Count; k++) { if (b.Length != X[k].t1) continue; byte[] r = Exe(b, dx[k]); if (r == null) continue; if (Sha(b) == X[k].sha1 && Sha(r) != X[k].sha2) throw new Arret(D("traduction.dat est abîmé.", "traduction.dat is damaged.")); exes.Add(Path.GetFileName(p)); neufs.Add(r); break; }
            }
            if (exes.Count == 0) throw new Arret(D("Aucun .exe de ce dossier n'est celui que la traduction connaît. Rien n'a été modifié.\nIl faut le jeu japonais d'origine, avec son exécutable déchiffré (dump), sans autre patch de traduction dans le .exe.",
                "No .exe in this folder is the one this translation knows. Nothing was changed.\nYou need the original Japanese game with its decrypted executable (dump), without another translation patch in the .exe."));
            string archive = Chemin(jeu, ARCHIVE), archive2 = Chemin(jeu, ARCHIVE2); bool deux = L.Exists(l => l.genre == "W"), refaite = L.Exists(l => l.genre == "A");
            DriveInfo disque = null; try { disque = new DriveInfo(Path.GetPathRoot(Path.GetFullPath(jeu))); } catch (ArgumentException) { }
            if (disque != null && disque.AvailableFreeSpace < place) throw new Arret(D("Il faut " + place / 1000000 + " Mo libres sur le disque du jeu.", "You need " + place / 1000000 + " MB free on the game's drive."));
            // un fichier peut avoir plusieurs originaux connus : on garde la ligne qui correspond a celui du joueur
            Dictionary<string, Ligne> bon = new Dictionary<string, Ligne>(); List<string> autres = new List<string>(); Dictionary<string, string> shas = new Dictionary<string, string>();
            foreach (Ligne l in L) { if (l.genre != "F" || bon.ContainsKey(l.chemin)) continue; string h; if (!shas.TryGetValue(l.chemin, out h)) { string p = Chemin(jeu, l.chemin); h = File.Exists(p) ? ShaFichier(p) : ""; shas[l.chemin] = h; } if (h == l.sha1) bon[l.chemin] = l; }
            foreach (string c in shas.Keys) if (!bon.ContainsKey(c)) autres.Add(c);
            if (deux && !File.Exists(archive2)) throw new Arret(D("Il manque " + ARCHIVE2 + " : installe d'abord la mise à jour du jeu. Rien n'a été modifié.", ARCHIVE2 + " is missing: install the game update first. Nothing was changed."));
            Dictionary<string, Entree> es, es2 = null; using (FileStream f = File.OpenRead(archive)) es = Entrees(f); if (deux) using (FileStream f = File.OpenRead(archive2)) es2 = Entrees(f);
            foreach (Ligne l in L) { Entree e; bool w = l.genre == "W"; if ((l.genre == "A" || l.genre == "V" || w) && (!(w ? es2 : es).TryGetValue(l.chemin, out e) || e.taille != l.t1)) throw new Arret(D((w ? "ACROBATA_PATCH.xaf" : "ACROBATA.xaf") + " n'est pas celui du jeu d'origine. Rien n'a été modifié.", (w ? "ACROBATA_PATCH.xaf" : "ACROBATA.xaf") + " is not the original one. Nothing was changed.")); }
            foreach (Ligne l in L) if (l.genre == "I") foreach (string[] c in Sources(Donnee(z, l.entree))) if (c[0] == "alpha" ? !File.Exists(Chemin(jeu, c[1])) : !es.ContainsKey(c[1]) && !(deux && es2.ContainsKey(c[1])))
                throw new Arret(D("Il manque " + c[1] + " dans le jeu. Rien n'a été modifié.", c[1] + " is missing from the game. Nothing was changed."));
            if (autres.Count > 0) {
                Dire(autres.Count + " fichier(s) du jeu ne sont pas d'origine, par exemple " + autres[0] + ".", autres.Count + " game file(s) are not original, for example " + autres[0] + ".");
                throw new Arret(D("Rien n'a été modifié. Repars du jeu japonais d'origine, ou retire l'autre patch.", "Nothing was changed. Start from the original Japanese game, or remove the other patch."));
            }
            L.RemoveAll(l => l.genre == "F" && bon[l.chemin] != l);
            // 2. le journal d'abord : meme si l'installation est coupee, on peut revenir en arriere
            string s = Path.Combine(jeu, SAUVE); Directory.CreateDirectory(s); StringBuilder J = new StringBuilder(); foreach (string e in exes) J.Append("M ").Append(e).Append('\n');
            L.RemoveAll(l => l.genre == "N" && l.chemin.EndsWith(".ini") && File.Exists(Chemin(jeu, l.chemin))); HashSet<string> notes = new HashSet<string>(StringComparer.OrdinalIgnoreCase); List<string> ecartes = new List<string>();
            foreach (Ligne l in L) { if (l.genre == "X" || l.genre == "P") continue; string c = Ecran(l) ? "data/ACROBATA/" + l.chemin : l.chemin; notes.Add(c); J.Append(File.Exists(Chemin(jeu, c)) ? "M " : "N ").Append(c).Append('\n'); }
            foreach (Ligne l in L) { if (l.genre != "P" || !Directory.Exists(Chemin(jeu, l.chemin))) continue; foreach (string p in Directory.GetFiles(Chemin(jeu, l.chemin), "*", SearchOption.AllDirectories)) { string c = l.chemin + p.Substring(Chemin(jeu, l.chemin).Length).Replace('\\', '/'); if (notes.Add(c)) { ecartes.Add(c); J.Append("M ").Append(c).Append('\n'); } } }
            if (ecartes.Count > 0) Dire("Un autre patch est présent : ses images sont mises de côté (" + ecartes.Count + " fichiers).", "Another patch is present: its pictures are set aside (" + ecartes.Count + " files).");
            File.WriteAllText(Path.Combine(s, JOURNAL), J.ToString(), new UTF8Encoding(false));
            try {
                // 3. textes, puis executable, puis ecrans
                Dire("Textes...", "Texts..."); foreach (Ligne l in L) { if (l.genre != "F") continue; string p = Chemin(jeu, l.chemin); byte[] r = Appliquer(File.ReadAllBytes(p), Donnee(z, l.entree), l.t2); Verifier(r, l); Garder(jeu, l.chemin); Ecrire(p, r); }
                for (int k = 0; k < exes.Count; k++) { Garder(jeu, exes[k]); Ecrire(Path.Combine(jeu, exes[k]), neufs[k]); }
                foreach (Ligne l in L) { if (l.genre != "N") continue; byte[] r = Appliquer(new byte[0], Donnee(z, l.entree), l.t2); Verifier(r, l); if (File.Exists(Chemin(jeu, l.chemin))) Garder(jeu, l.chemin); Ecrire(Chemin(jeu, l.chemin), r); }
                foreach (string c in ecartes) Garder(jeu, c);
                Dire("Écrans et images (une minute environ)...", "Screens and images (about a minute)..."); string garde = archive; int fait = 0, total = L.FindAll(Ecran).Count;
                if (refaite) { Garder(jeu, ARCHIVE); garde = Chemin(s, ARCHIVE); File.Copy(garde, archive); File.SetAttributes(archive, FileAttributes.Normal); }
                using (FileStream f = File.OpenRead(garde)) using (FileStream f2 = deux ? File.OpenRead(archive2) : null) using (FileStream o = refaite ? new FileStream(archive, FileMode.Open, FileAccess.ReadWrite) : null) {
                    L.Sort((a, b) => string.CompareOrdinal(a.chemin, b.chemin)); byte[] tete = refaite ? Lire(o, 0, 0x100) : null; long fin = refaite ? o.Length : 0;
                    foreach (Ligne l in L) {
                        if (!Ecran(l)) continue; bool w = l.genre == "W"; Entree e = (w ? es2 : es)[l.chemin]; byte[] a = Contenu(w ? f2 : f, e);
                        if (Sha(a) != l.sha1) throw new Arret(D("Une archive ACROBATA n'est pas celle du jeu d'origine.", "An ACROBATA archive is not the original one.")); byte[] r = Appliquer(a, Donnee(z, l.entree), l.t2); Verifier(r, l);
                        string c = "data/ACROBATA/" + l.chemin; if (File.Exists(Chemin(jeu, c))) Garder(jeu, c); Ecrire(Chemin(jeu, c), r);
                        if (l.genre == "A") {
                            long champs = 0x100 + (long)e.i * 0xB0 + 0x80; o.Position = fin; o.Write(r, 0, r.Length); byte[] vide = new byte[(SECTEUR - r.Length % SECTEUR) % SECTEUR]; o.Write(vide, 0, vide.Length); long secteur = fin / SECTEUR; fin = o.Position;
                            Poser(o, champs, 1); Poser(o, champs + 0x14, (uint)r.Length); Poser(o, champs + 0x18, (uint)r.Length); Poser(o, champs + 0x20, (uint)secteur);
                        }
                        fait++; if (fait % 50 == 0) Console.WriteLine("  " + fait + " / " + total);
                    }
                    foreach (Ligne l in L) { if (l.genre != "I") continue; byte[] r = Fabriquer(jeu, Donnee(z, l.entree), l.t2, f, f2, es, es2); Verifier(r, l); if (File.Exists(Chemin(jeu, l.chemin))) Garder(jeu, l.chemin); Ecrire(Chemin(jeu, l.chemin), r); }
                    if (refaite) { long sect = fin / SECTEUR, idx = BitConverter.ToInt64(tete, 0x20); Buffer.BlockCopy(BitConverter.GetBytes(sect), 0, tete, 0x18, 8); Buffer.BlockCopy(BitConverter.GetBytes(sect - idx), 0, tete, 0x28, 8); o.Position = 0; o.Write(tete, 0, 0x100); }
                }
                foreach (Ligne l in L) if (l.genre == "Z" && (new FileInfo(archive).Length != l.t2 || ShaFichier(archive) != l.sha2)) throw new Arret(D("L'archive terminée n'est pas celle attendue.", "The finished archive is not the expected one."));
            } catch (Exception) { Dire("Problème pendant l'installation : je remets le jeu d'origine.", "Something went wrong: putting the original game back."); Remettre(jeu); throw; }
            Dire("Terminé. Exécutable modifié : " + string.Join(", ", exes.ToArray()) + ". Les fichiers d'origine sont dans le dossier " + SAUVE + ".", "Done. Patched executable: " + string.Join(", ", exes.ToArray()) + ". The original files are in the folder " + SAUVE + ".");
        }
    }
    static bool Ecran(Ligne l) { return l.genre == "A" || l.genre == "V" || l.genre == "W"; }
    static void Verifier(byte[] r, Ligne l) { if (Sha(r) != l.sha2) throw new Arret(D("Contrôle raté : ", "Check failed: ") + l.chemin); }
    static void Garder(string jeu, string c) { Pousser(Chemin(jeu, c), Chemin(Path.Combine(jeu, SAUVE), c)); }
    static void Poser(FileStream o, long p, uint v) { o.Position = p; o.Write(BitConverter.GetBytes(v), 0, 4); }
}
