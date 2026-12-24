/* id8sub.dll: subtitles of the race monologues of Initial D Arcade Stage 8 Infinity (fan translation EN + FR).
   Loaded by the exe at start (a few bytes put in by outils/soustitres.py). Four hooks:
   - the routine that starts a monologue line (0x779d93: the line is kept in object + 0x58c): we keep its text;
   - the routine that plays a passenger's voice in the "make them faint" races (0x6dc939: Iketani, Mika, Natsuki): the game
     has no text for these lines, so it is looked up by voice name in id8sub.txt (name TAB voice length in ms TAB text);
   - SwapBuffers (the exe's import table): just before the picture is shown, the text is drawn over it with OpenGL,
     so it works in a window and in full screen alike.
   - the routine that loads the rival's face for the race screen (0x50f879): we keep the number of the portrait.
   The text is shown in a talk window (translucent bar, speaker's name, portrait), drawn here; the portraits and the names come from
   id8sub.pic, cut out of the game's own files by soustitres.py. window=0 in the settings gives the plain text.
   The letters come from the game's own bubble font (data/DEMO/balloon.rfo), cut out by soustitres.py into id8sub.fnt.
   Nothing is drawn outside a race: only a monologue line starts a subtitle, and it goes away after a few seconds.
   Settings: id8sub.ini beside the exe (size, position, width, colours...), read again when it changes.
   Build: outils/soustitres.py dll (llvm-mingw, i686). */
#include <windows.h>
#include <GL/gl.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>

#define HOOK_LINE   0x779d93u   /* mov [esi+0x58c], eax ; mov dword [esi+0x590], 300 (16 bytes) */
#define HOOK_VOIX   0x6dc939u   /* call [std::string::c_str] -> eax = voice name, just before it is played (6 bytes) */
#define HOOK_FACE   0x50f879u   /* mov edx, [ebx+0x730] -> number of the rival's portrait (6 bytes) */
#define IAT_SWAP    0xf29070u   /* gdi32!SwapBuffers in the exe's import table */
static const unsigned char ORIG_LINE[16] = {0x89,0x86,0x8c,0x05,0,0, 0xc7,0x86,0x90,0x05,0,0, 0x2c,0x01,0,0};
static const unsigned char ORIG_VOIX[6] = {0xff,0x15,0xc8,0x92,0xf2,0};
static const unsigned char ORIG_FACE[6] = {0x8b,0x93,0x30,0x07,0,0};

typedef BOOL (WINAPI *swap_t)(HDC);
static swap_t swap_orig;
static char dossier[MAX_PATH];

/* ---- font: header 'ID8F', w, h, n, then n glyphs {code, advance, left, top, x, y, w, h} (int16), then w*h alpha bytes */
typedef struct { short code, adv, left, top, x, y, w, h; } glyphe;
static glyphe G[256]; static int fw, fh, ligne_h = 28; static unsigned char *pix;
static GLuint tex; static HGLRC tex_ctx;

static int charger_police(void) {
    char p[MAX_PATH]; FILE *f; int n, i; glyphe g; int hd[4];
    snprintf(p, sizeof p, "%sid8sub.fnt", dossier); f = fopen(p, "rb"); if (!f) return 0;
    if (fread(hd, 4, 4, f) != 4 || hd[0] != 0x46384449) { fclose(f); return 0; }
    fw = hd[1]; fh = hd[2]; n = hd[3]; memset(G, 0, sizeof G);
    for (i = 0; i < n; i++) { if (fread(&g, sizeof g, 1, f) != 1) break; if (g.code > 0 && g.code < 256) G[g.code] = g; }
    pix = (unsigned char *)malloc(fw * fh); if (!pix || fread(pix, 1, fw * fh, f) != (size_t)(fw * fh)) { fclose(f); free(pix); pix = 0; return 0; }
    fclose(f); return 1;
}

/* ---- talk window: id8sub.pic = 'ID8P', number of portraits, number of speakers, the two tables, then the portraits (DXT5, or BGRA when the size is w * h * 4) */
typedef struct { int num, w, h, pos, taille; } portrait;
typedef struct { char voix[16], nom[32]; int num[8]; } parleur;      /* num: portraits of this speaker, the usual one first, 0 = end */
static portrait *P; static parleur *Q; static int nP, nQ; static unsigned char *pics;
static const parleur *qui; static int face;      /* who is talking, with which portrait (0 = none) */
static GLuint tex_face, tex_points; static int face_tex;
volatile int visage;                             /* portrait the game loaded for this race */

static void charger_portraits(void) {
    char p[MAX_PATH]; FILE *f; long n; int i, *hd; snprintf(p, sizeof p, "%sid8sub.pic", dossier); f = fopen(p, "rb"); if (!f) return;
    fseek(f, 0, SEEK_END); n = ftell(f); fseek(f, 0, SEEK_SET);
    if (n > 12 && n < 64000000 && (pics = (unsigned char *)malloc(n)) && fread(pics, 1, n, f) == (size_t)n) {
        hd = (int *)pics;
        if (hd[0] == 0x50384449 && hd[1] >= 0 && hd[1] < 1000 && hd[2] >= 0 && hd[2] < 1000 && 12 + hd[1] * (int)sizeof(portrait) + hd[2] * (int)sizeof(parleur) <= n) {
            P = (portrait *)(pics + 12); Q = (parleur *)(P + hd[1]); nP = hd[1]; nQ = hd[2];
            for (i = 0; i < nP; i++) if (P[i].pos < 0 || P[i].taille < 0 || P[i].pos > n - P[i].taille) nP = 0;
        }
    }
    fclose(f);
}
/* voice name (ITSUKI_R080) -> speaker; the portrait of this race if it is one of theirs (clothes of the episode), else the usual one */
static void chercher_parleur(const char *v) {
    int i, j, v0 = visage; size_t k; qui = 0; face = 0; if (IsBadStringPtrA(v, 64)) return; k = strcspn(v, "_");
    for (i = 0; i < nQ; i++) if (strlen(Q[i].voix) == k && !strncmp(Q[i].voix, v, k)) {
        qui = &Q[i]; face = qui->num[0]; for (j = 0; j < 8 && qui->num[j]; j++) if (qui->num[j] == v0) face = v0; return;
    }
}

/* ---- settings (id8sub.ini) */
static struct { int fen; float f_pos, f_ech, f_texte, f_op, f_coul[3];} F;
static struct { int on, lignes; float taille, pos, larg, larg_h, inter, contour, ombre; float coul[3], coul_c[3]; DWORD t0, t_lettre, t_max; } R;
static FILETIME ini_t; static DWORD ini_vu;
static float lire_f(const char *ini, const char *cle, float def) { char b[32]; GetPrivateProfileStringA("subtitles", cle, "", b, sizeof b, ini); return b[0] ? (float)atof(b) : def; }
static void lire_c(const char *ini, const char *cle, unsigned def, float *c) {
    char b[32]; unsigned v = def; GetPrivateProfileStringA("subtitles", cle, "", b, sizeof b, ini); if (b[0]) v = strtoul(b[0] == '#' ? b + 1 : b, 0, 16);
    c[0] = ((v >> 16) & 255) / 255.f; c[1] = ((v >> 8) & 255) / 255.f; c[2] = (v & 255) / 255.f;
}
static void reglages(void) {
    char ini[MAX_PATH]; WIN32_FILE_ATTRIBUTE_DATA a; snprintf(ini, sizeof ini, "%sid8sub.ini", dossier);
    if (GetFileAttributesExA(ini, GetFileExInfoStandard, &a)) { if (!CompareFileTime(&a.ftLastWriteTime, &ini_t) && R.taille > 0) return; ini_t = a.ftLastWriteTime; }
    else if (R.taille > 0) return;
    R.on = (int)lire_f(ini, "enabled", 1); R.taille = lire_f(ini, "size", 3.4f) / 100; R.pos = lire_f(ini, "position", 73) / 100; R.larg = lire_f(ini, "width", 48) / 100;
    R.larg_h = lire_f(ini, "width_max_heights", 0.95f); R.inter = lire_f(ini, "line_spacing", 1.25f); R.lignes = (int)lire_f(ini, "max_lines", 3);
    R.contour = lire_f(ini, "outline", 5) / 100; R.ombre = lire_f(ini, "shadow", 55) / 100;
    R.t0 = (DWORD)lire_f(ini, "time_base", 2200); R.t_lettre = (DWORD)lire_f(ini, "time_per_letter", 55); R.t_max = (DWORD)lire_f(ini, "time_max", 7500);
    lire_c(ini, "color", 0xFFFFFF, R.coul); lire_c(ini, "outline_color", 0x05050D, R.coul_c);
    F.fen = (int)lire_f(ini, "window", 1); F.f_pos = lire_f(ini, "window_position", 65) / 100; F.f_ech = lire_f(ini, "window_size", 100) / 100;
    F.f_texte = lire_f(ini, "window_text", 100) / 100; F.f_op = lire_f(ini, "window_opacity", 25) / 100; lire_c(ini, "window_color", 0xF2EED4, F.f_coul);
    if (F.f_ech < 0.3f) F.f_ech = 0.3f; if (F.f_ech > 3) F.f_ech = 3; if (F.f_texte < 0.3f) F.f_texte = 0.3f; if (F.f_texte > 2) F.f_texte = 2;
    if (R.taille < 0.005f) R.taille = 0.005f; if (R.taille > 0.2f) R.taille = 0.2f; if (R.lignes < 1) R.lignes = 1; if (R.lignes > 7) R.lignes = 7;
    if (R.larg < 0.1f) R.larg = 0.1f; if (R.larg > 1) R.larg = 1; if (R.inter < 0.8f) R.inter = 0.8f;
}

/* ---- the line being shown */
#define FENETRE (F.fen && qui)
static DWORD temps(int n) { DWORD t = R.t0 + R.t_lettre * n; return t > R.t_max && !(FENETRE && n > 150) ? R.t_max : t; }      /* window: long texts go on page by page */
static volatile LONG neuf; static char texte[600]; static DWORD debut, duree;

void __stdcall nouvelle_ligne(const unsigned char *bloc) {
    const unsigned char *t; int i, n = 0; char tmp[600];
    if (!bloc || IsBadReadPtr(bloc, 0x10)) return;
    t = bloc + *(const unsigned int *)(bloc + 0xc) + 0x4c;
    if (IsBadReadPtr(t, 1)) return;
    for (i = 0; i < 599 && t[i]; i++) {
        if (t[i] >= 0x80) return;                 /* not translated (Japanese): no subtitle */
        tmp[n++] = (t[i] == '\r') ? ' ' : (char)t[i];
    }
    if (!n) return;
    chercher_parleur((const char *)t - 0x4c);
    tmp[n] = 0; memcpy(texte, tmp, n + 1);
    duree = temps(n);
    debut = GetTickCount(); InterlockedExchange(&neuf, 1);
}

/* called instead of the two moves at 0x779d93: does them, then tells us (eax = the line) */
__attribute__((naked)) static void crochet(void) {
    __asm__ volatile(
        "movl %eax, 0x58c(%esi)\n\t"
        "movl $0x12c, 0x590(%esi)\n\t"
        "pushal\n\t" "pushfl\n\t"
        "pushl %eax\n\t"
        "call _nouvelle_ligne@4\n\t"
        "popfl\n\t" "popal\n\t"
        "ret\n\t");
}

/* ---- passenger voices: id8sub.txt, looked up by voice name */
static char *voix;
static void charger_voix(void) {
    char p[MAX_PATH]; FILE *f; long n; snprintf(p, sizeof p, "%sid8sub.txt", dossier); f = fopen(p, "rb"); if (!f) return;
    fseek(f, 0, SEEK_END); n = ftell(f); fseek(f, 0, SEEK_SET);
    if (n > 0 && n < 1000000 && (voix = (char *)malloc(n + 1))) { n = (long)fread(voix, 1, n, f); voix[n] = 0; }
    fclose(f);
}
void __stdcall nouvelle_voix(const char *nom) {
    const char *l; size_t k; int n = 0; DWORD ms; char tmp[600];
    if (!voix || !nom || IsBadStringPtrA(nom, 64)) return;
    k = strlen(nom); if (!k) return;
    for (l = voix; l && *l; l = strchr(l, '\n'), l = l ? l + 1 : 0) {
        if (strncmp(l, nom, k) || l[k] != '\t') continue;
        l += k + 1; ms = strtoul(l, 0, 10); while (*l && *l != '\t' && *l != '\n') l++;
        if (*l != '\t') return;
        for (l++; *l && *l != '\n' && *l != '\r' && n < 599; l++) { if ((unsigned char)*l >= 0x80) return; tmp[n++] = *l; }
        if (!n) return;
        chercher_parleur(nom);
        tmp[n] = 0; memcpy(texte, tmp, n + 1);
        duree = temps(n); if (duree < ms + 300) duree = ms + 300;      /* at least as long as the voice */
        debut = GetTickCount(); return;
    }
}
/* called instead of the call at 0x6dc939: does it, then tells us (eax = the voice name) */
__attribute__((naked)) static void crochet_voix(void) {
    __asm__ volatile(
        "call *0xf292c8\n\t"
        "pushal\n\t" "pushfl\n\t"
        "pushl %eax\n\t"
        "call _nouvelle_voix@4\n\t"
        "popfl\n\t" "popal\n\t"
        "ret\n\t");
}

/* in place of the move at 0x50f879: does it and keeps the number (moves only, flags untouched) */
__attribute__((naked)) static void crochet_face(void) { __asm__ volatile("movl 0x730(%ebx), %edx\n\t" "movl %edx, _visage\n\t" "ret\n\t"); }

/* ---- drawing */
typedef void (APIENTRY *pf_uint)(GLuint); typedef void (APIENTRY *pf_enum_uint)(GLenum, GLuint); typedef void (APIENTRY *pf_enum)(GLenum);
static pf_uint useProgram; static pf_enum_uint bindFb, bindBuf; static pf_enum activeTex, blendEq;
typedef void (APIENTRY *pf_comp)(GLenum, GLint, GLenum, GLsizei, GLsizei, GLint, GLsizei, const void *); static pf_comp compTex;

static void quad(const glyphe *g, float x, float y, float k) {
    float u0 = (float)g->x / fw, v0 = (float)g->y / fh, u1 = (float)(g->x + g->w) / fw, v1 = (float)(g->y + g->h) / fh;
    float X0 = x + g->left * k, Y0 = y - g->top * k, X1 = X0 + g->w * k, Y1 = Y0 + g->h * k;
    glTexCoord2f(u0, v0); glVertex2f(X0, Y0); glTexCoord2f(u1, v0); glVertex2f(X1, Y0);
    glTexCoord2f(u1, v1); glVertex2f(X1, Y1); glTexCoord2f(u0, v1); glVertex2f(X0, Y1);
}
static float largeur(const char *s, int n, float k) { float w = 0; int i; for (i = 0; i < n; i++) w += G[(unsigned char)s[i]].adv * k; return w; }

/* lines: break at '\n', then at spaces, at most larg wide */
static int couper(float k, float larg, int *deb, int *fin) {
    int i, nl = 0, d = 0, o = -1;
    for (i = 0; ; i++) {
        char c = texte[i];
        if (c == ' ' || c == 0 || c == '\n') { if (largeur(texte + d, i - d, k) > larg && o > d) { deb[nl] = d; fin[nl++] = o; d = o + 1; if (nl == 63) break; } o = i; }
        if (c == 0 || c == '\n') { deb[nl] = d; fin[nl++] = i; d = i + 1; o = -1; if (c == 0 || nl == 63) break; }
    }
    return nl;
}
/* one line of text with its outline (e wide), a little bolder than the font itself, x = left, y = base line; the font texture is bound */
static void ecrire_ligne(const char *s, int n, float x, float y, float k, float e, const float *c, float a) {
    static const float ox[12] = {1, .87f, .5f, 0, -.5f, -.87f, -1, -.87f, -.5f, 0, .5f, .87f}, oy[12] = {0, .5f, .87f, 1, .87f, .5f, 0, -.5f, -.87f, -1, -.87f, -.5f};
    int pass, i, q; float x0 = x;
    glBegin(GL_QUADS);
    for (pass = 0; pass < 2; pass++) for (i = 0, x = x0, pass ? glColor4f(c[0], c[1], c[2], a) : glColor4f(R.coul_c[0], R.coul_c[1], R.coul_c[2], a); i < n; i++) {
        const glyphe *g = &G[(unsigned char)s[i]];
        if (g->w > 0) { if (pass) { quad(g, x - e * .16f, y, k); quad(g, x + e * .16f, y, k); } else for (q = 0; q < 12; q++) quad(g, x + ox[q] * e, y + oy[q] * e, k); }
        x += g->adv * k;
    }
    glEnd();
}
/* The talk window. Measures in pixels of a 1920x1080 picture from the middle of the bar, scaled with the height of the picture. */
static void fenetre(float W, float H, DWORD age) {
    static const float bx[6] = {-534, -318, 330, 466, 510, 534}, ba[6] = {.2f, 1, 1, .5f, .2f, 0}, creme[3] = {1, 1, .85f};
    float s = H / 1080 * F.f_ech, cx = W / 2, cy = H * F.f_pos, a = 1, k, kn, e, w, droite, gauche = -500, larg, m, pas, b, d;
    int i, j, nl, deb[64], fin[64], p0[64], np, pg, n, c0; DWORD t, fait; const portrait *im = 0;
    if (W < 1100 * s) s = W / 1100;                                   /* 4:3 and narrower */
    if (age < 150) a = age / 150.f; else if (age + 150 > duree) a = duree > age ? (duree - age) / 150.f : 0;
    cy += 100 * s * (1 - a);                                          /* comes up and goes down again */
    for (i = 0; i < nP; i++) if (P[i].num == face) im = &P[i];
    if (im && !compTex && im->taille != im->w * im->h * 4) im = 0;
    droite = im ? 325 : 480;
    /* bar, with fine dots */
    if (!tex_points) {
        unsigned char z[64]; memset(z, 255, 64); z[0 * 8 + 5] = z[0 * 8 + 6] = z[4 * 8 + 1] = z[4 * 8 + 2] = 200; glGenTextures(1, &tex_points); glBindTexture(GL_TEXTURE_2D, tex_points);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
        glTexImage2D(GL_TEXTURE_2D, 0, GL_LUMINANCE, 8, 8, 0, GL_LUMINANCE, GL_UNSIGNED_BYTE, z);
    } else glBindTexture(GL_TEXTURE_2D, tex_points);
    glBegin(GL_QUAD_STRIP);
    for (i = 0; i < 6; i++) for (j = 0; j < 2; j++) {
        b = bx[i] - (j && i > 2 && i < 5 ? 30 : 0); d = j ? 67 : -57; glColor4f(F.f_coul[0], F.f_coul[1], F.f_coul[2], ba[i] * F.f_op * a);
        glTexCoord2f(b / 8, d / 8); glVertex2f(cx + b * s, cy + d * s);
    }
    glEnd();
    /* portrait: stands on the lower edge of the bar, its sides (cut-off shoulders) fade out */
    if (im) {
        if (!tex_face || face_tex != im->num) {
            if (!tex_face) glGenTextures(1, &tex_face); glBindTexture(GL_TEXTURE_2D, tex_face); face_tex = im->num;
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, 0x812F); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, 0x812F);
            if (im->taille == im->w * im->h * 4) glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, im->w, im->h, 0, 0x80E1, GL_UNSIGNED_BYTE, pics + im->pos);
            else compTex(GL_TEXTURE_2D, 0, 0x83F3, im->w, im->h, 0, im->taille, pics + im->pos);
        } else glBindTexture(GL_TEXTURE_2D, tex_face);
        for (i = 0; i < 4; i++) {
            static const float u[5] = {0, .06f, .5f, .86f, 1}, f[5] = {0, 1, 1, 1, 0};
            glBegin(GL_QUADS);
            glColor4f(1, 1, 1, f[i] * a); glTexCoord2f(u[i], 0); glVertex2f(cx + (322 + 204 * u[i]) * s, cy - 137 * s); glTexCoord2f(u[i], 1); glVertex2f(cx + (322 + 204 * u[i]) * s, cy + 67 * s);
            glColor4f(1, 1, 1, f[i + 1] * a); glTexCoord2f(u[i + 1], 1); glVertex2f(cx + (322 + 204 * u[i + 1]) * s, cy + 67 * s); glTexCoord2f(u[i + 1], 0); glVertex2f(cx + (322 + 204 * u[i + 1]) * s, cy - 137 * s);
            glEnd();
        }
    }
    /* name */
    glBindTexture(GL_TEXTURE_2D, tex); m = G['T'].h > 0 ? G['T'].h : ligne_h * .7f;
    kn = 19 * s / m; n = (int)strlen(qui->nom); w = largeur(qui->nom, n, kn); b = -290 * s - w / 2; if (b < gauche * s) b = gauche * s;
    e = 2.6f * s; if (e < 1) e = 1;
    ecrire_ligne(qui->nom, n, cx + b, cy - 61 * s, kn, e, creme, a);
    /* text: at most three lines, a longer one is shown page by page, each as long as its share of the letters */
    k = 24 * s * F.f_texte / m; larg = (droite - gauche) * s; pas = 36 * s * F.f_texte; nl = couper(k, larg, deb, fin);
    for (i = 0, np = 0; i < nl; i++) if (!i || i - p0[np - 1] == 3 || (nl > 3 && texte[deb[i] - 1] == '\n')) p0[np++] = i;
    p0[np] = nl; n = (int)strlen(texte); if (n < 1) n = 1;
    for (pg = 0, fait = 0; pg < np - 1; pg++) { t = (DWORD)((float)duree * (deb[p0[pg + 1]] - deb[p0[pg]]) / n); if (age < fait + t) break; fait += t; }
    c0 = p0[pg]; n = p0[pg + 1] - c0; for (i = c0, w = 0; i < c0 + n; i++) if (largeur(texte + deb[i], fin[i] - deb[i], k) > w) w = largeur(texte + deb[i], fin[i] - deb[i], k);
    b = w / 2 > droite * s ? droite * s - w / 2 : 0;                  /* in the middle, or further left when it would touch the portrait */
    e = 3 * s; if (e < 1) e = 1;
    for (i = 0; i < n; i++)
        ecrire_ligne(texte + deb[c0 + i], fin[c0 + i] - deb[c0 + i], cx + b - largeur(texte + deb[c0 + i], fin[c0 + i] - deb[c0 + i], k) / 2, cy + 5 * s + 12 * s * F.f_texte + (i - (n - 1) / 2.f) * pas, k, e, R.coul, a);
}

static void dessiner(HDC dc) {
    RECT r; HWND w = WindowFromDC(dc); float W, H, k, x, y, pas, larg; int i, nl, deb[64], fin[64], prog = 0, fb = 0, at = 0, j0;
    DWORD age = GetTickCount() - debut; float a;
    if (!w || !GetClientRect(w, &r)) return; W = (float)(r.right - r.left); H = (float)(r.bottom - r.top); if (W < 64 || H < 64) return;
    if (wglGetCurrentContext() != tex_ctx) tex = tex_face = tex_points = 0;      /* new context: the texture has to be made again */
    if (!useProgram) { useProgram = (pf_uint)wglGetProcAddress("glUseProgram"); bindFb = (pf_enum_uint)wglGetProcAddress("glBindFramebufferEXT");
                       bindBuf = (pf_enum_uint)wglGetProcAddress("glBindBufferARB"); activeTex = (pf_enum)wglGetProcAddress("glActiveTextureARB"); blendEq = (pf_enum)wglGetProcAddress("glBlendEquationEXT");
                       compTex = (pf_comp)wglGetProcAddress("glCompressedTexImage2DARB"); if (!compTex) compTex = (pf_comp)wglGetProcAddress("glCompressedTexImage2D"); }
    k = H * R.taille / ligne_h; pas = ligne_h * k * R.inter; larg = W * R.larg; if (R.larg_h > 0 && larg > H * R.larg_h) larg = H * R.larg_h;      /* ultra-wide: lines no wider than on 16:9 */
    nl = couper(k, larg, deb, fin);
    a = age < 200 ? age / 200.f : (age > duree - 300 ? (duree - age) / 300.f : 1.f); if (a < 0) a = 0;

    glGetIntegerv(0x8B8D, &prog); glGetIntegerv(0x8CA6, &fb); glGetIntegerv(0x84E0, &at);
    glPushAttrib(GL_ALL_ATTRIB_BITS); glPushClientAttrib(GL_CLIENT_ALL_ATTRIB_BITS);
    if (useProgram) useProgram(0); if (bindFb) bindFb(0x8D40, 0); if (bindBuf) { bindBuf(0x8892, 0); bindBuf(0x88EC, 0); }
    if (activeTex) { for (i = 7; i >= 0; i--) { activeTex(0x84C0 + i); glDisable(GL_TEXTURE_2D); glDisable(GL_TEXTURE_1D); glDisable(0x8513); glDisable(0x806F); } }
    glDisable(0x8620); glDisable(0x8804);             /* ARB vertex / fragment programs (Cg) */
    glMatrixMode(GL_PROJECTION); glPushMatrix(); glLoadIdentity(); glOrtho(0, W, H, 0, -1, 1);
    glMatrixMode(GL_MODELVIEW); glPushMatrix(); glLoadIdentity();
    glMatrixMode(GL_TEXTURE); glPushMatrix(); glLoadIdentity();
    glViewport(0, 0, (GLsizei)W, (GLsizei)H); glDrawBuffer(GL_BACK);
    glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glDisable(GL_LIGHTING); glDisable(GL_FOG); glDisable(GL_ALPHA_TEST); glDisable(GL_STENCIL_TEST);
    glDisable(GL_SCISSOR_TEST); glDisable(GL_COLOR_LOGIC_OP); glDisable(GL_TEXTURE_GEN_S); glDisable(GL_TEXTURE_GEN_T); glColorMask(1, 1, 1, 1);
    glPolygonMode(GL_FRONT_AND_BACK, GL_FILL); glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA); if (blendEq) blendEq(0x8006);
    glEnable(GL_TEXTURE_2D);
    if (!tex) {
        glGenTextures(1, &tex); glBindTexture(GL_TEXTURE_2D, tex); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glPixelStorei(GL_UNPACK_ROW_LENGTH, 0); glPixelStorei(GL_UNPACK_SKIP_ROWS, 0); glPixelStorei(GL_UNPACK_SKIP_PIXELS, 0);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP);
        glTexImage2D(GL_TEXTURE_2D, 0, GL_ALPHA, fw, fh, 0, GL_ALPHA, GL_UNSIGNED_BYTE, pix); tex_ctx = wglGetCurrentContext();
    } else glBindTexture(GL_TEXTURE_2D, tex);
    glTexEnvi(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_MODULATE);
    if (FENETRE) fenetre(W, H, age);
    else {
    j0 = nl > R.lignes ? nl - R.lignes : 0;      /* too long: the end of the text is what is being said now */
    glBegin(GL_QUADS);
    {   static const float ox[8] = {-1, 1, 0, 0, -.7f, .7f, -.7f, .7f}, oy[8] = {0, 0, -1, 1, -.7f, -.7f, .7f, .7f}; int pass, j;
        float e = H * R.taille * R.contour; if (R.contour > 0 && e < 1) e = 1;      /* outline: 5 % of the letter height by default */
        for (pass = 0; pass < 3; pass++) {
            if (pass == 0) { if (R.ombre <= 0) continue; glColor4f(0, 0, 0, R.ombre * a); }
            else if (pass == 1) { if (e <= 0) continue; glColor4f(R.coul_c[0], R.coul_c[1], R.coul_c[2], a); }
            else glColor4f(R.coul[0], R.coul[1], R.coul[2], a);
            for (j = j0; j < nl; j++) {
                y = H * R.pos - (nl - 1 - j) * pas; x = (W - largeur(texte + deb[j], fin[j] - deb[j], k)) / 2;
                for (i = deb[j]; i < fin[j]; i++) {
                    const glyphe *g = &G[(unsigned char)texte[i]];
                    if (g->w > 0) {
                        if (pass == 0) quad(g, x + H * R.taille * 0.06f, y + H * R.taille * 0.06f, k);
                        else if (pass == 1) { int q; for (q = 0; q < 8; q++) quad(g, x + ox[q] * e, y + oy[q] * e, k); }
                        else quad(g, x, y, k);
                    }
                    x += g->adv * k;
                }
            }
        }
    }
    glEnd();
    }
    glMatrixMode(GL_TEXTURE); glPopMatrix(); glMatrixMode(GL_MODELVIEW); glPopMatrix(); glMatrixMode(GL_PROJECTION); glPopMatrix();
    glPopClientAttrib(); glPopAttrib();
    if (activeTex) activeTex(at ? at : 0x84C0); if (bindFb) bindFb(0x8D40, fb); if (useProgram) useProgram(prog);
}

static BOOL WINAPI swap(HDC dc) {
    DWORD t = GetTickCount(); if (t - ini_vu > 1000) { ini_vu = t; reglages(); }
    if (R.on && pix && texte[0] && t - debut < duree && wglGetCurrentContext()) dessiner(dc);
    return swap_orig(dc);
}

static int ecrire(void *ou, const void *quoi, size_t n) {
    DWORD v; if (!VirtualProtect(ou, n, PAGE_EXECUTE_READWRITE, &v)) return 0;
    memcpy(ou, quoi, n); VirtualProtect(ou, n, v, &v); FlushInstructionCache(GetCurrentProcess(), ou, n); return 1;
}

BOOL WINAPI DllMain(HINSTANCE h, DWORD raison, LPVOID r) {
    if (raison == DLL_PROCESS_ATTACH) {
        unsigned char c[16]; void *s; char *b; int i;
        DisableThreadLibraryCalls(h);
        GetModuleFileNameA(h, dossier, MAX_PATH); b = strrchr(dossier, '\\'); if (b) b[1] = 0; else dossier[0] = 0;
        if (GetModuleHandleA(0) != (HMODULE)0x400000) return TRUE;
        if (IsBadReadPtr((void *)HOOK_LINE, 16) || IsBadReadPtr((void *)IAT_SWAP, 4) || memcmp((void *)HOOK_LINE, ORIG_LINE, 16) || !charger_police()) return TRUE;     /* other exe or no font: do nothing */
        c[0] = 0xE8; *(int *)(c + 1) = (int)((unsigned char *)crochet - (unsigned char *)(HOOK_LINE + 5)); for (i = 5; i < 16; i++) c[i] = 0x90;
        reglages(); swap_orig = *(swap_t *)IAT_SWAP; s = (void *)swap;
        if (!swap_orig) return TRUE;
        ecrire((void *)IAT_SWAP, &s, 4); ecrire((void *)HOOK_LINE, c, 16);
        if (!IsBadReadPtr((void *)HOOK_VOIX, 6) && !memcmp((void *)HOOK_VOIX, ORIG_VOIX, 6)) {
            charger_voix(); *(int *)(c + 1) = (int)((unsigned char *)crochet_voix - (unsigned char *)(HOOK_VOIX + 5));
            if (voix) ecrire((void *)HOOK_VOIX, c, 6);
        }
        charger_portraits();
        if (nP && !IsBadReadPtr((void *)HOOK_FACE, 6) && !memcmp((void *)HOOK_FACE, ORIG_FACE, 6)) {
            *(int *)(c + 1) = (int)((unsigned char *)crochet_face - (unsigned char *)(HOOK_FACE + 5)); ecrire((void *)HOOK_FACE, c, 6);
        }
    }
    return TRUE;
}
