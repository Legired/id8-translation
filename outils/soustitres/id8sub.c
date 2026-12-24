/* id8sub.dll: subtitles of the race monologues of Initial D Arcade Stage 8 Infinity (fan translation EN + FR).
   Loaded by the exe at start (a few bytes put in by outils/soustitres.py). Three hooks:
   - the routine that starts a monologue line (0x779d93: the line is kept in object + 0x58c): we keep its text;
   - the routine that plays a passenger's voice in the "make them faint" races (0x6dc939: Iketani, Mika, Natsuki): the game
     has no text for these lines, so it is looked up by voice name in id8sub.txt (name TAB voice length in ms TAB text);
   - SwapBuffers (the exe's import table): just before the picture is shown, the text is drawn over it with OpenGL,
     so it works in a window and in full screen alike.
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
#define IAT_SWAP    0xf29070u   /* gdi32!SwapBuffers in the exe's import table */
static const unsigned char ORIG_LINE[16] = {0x89,0x86,0x8c,0x05,0,0, 0xc7,0x86,0x90,0x05,0,0, 0x2c,0x01,0,0};
static const unsigned char ORIG_VOIX[6] = {0xff,0x15,0xc8,0x92,0xf2,0};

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

/* ---- settings (id8sub.ini) */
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
    if (R.taille < 0.005f) R.taille = 0.005f; if (R.taille > 0.2f) R.taille = 0.2f; if (R.lignes < 1) R.lignes = 1; if (R.lignes > 7) R.lignes = 7;
    if (R.larg < 0.1f) R.larg = 0.1f; if (R.larg > 1) R.larg = 1; if (R.inter < 0.8f) R.inter = 0.8f;
}

/* ---- the line being shown */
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
    tmp[n] = 0; memcpy(texte, tmp, n + 1);
    duree = R.t0 + R.t_lettre * n; if (duree > R.t_max) duree = R.t_max;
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
        tmp[n] = 0; memcpy(texte, tmp, n + 1);
        duree = R.t0 + R.t_lettre * n; if (duree > R.t_max) duree = R.t_max; if (duree < ms + 300) duree = ms + 300;      /* at least as long as the voice */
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

/* ---- drawing */
typedef void (APIENTRY *pf_uint)(GLuint); typedef void (APIENTRY *pf_enum_uint)(GLenum, GLuint); typedef void (APIENTRY *pf_enum)(GLenum);
static pf_uint useProgram; static pf_enum_uint bindFb, bindBuf; static pf_enum activeTex, blendEq;

static void quad(const glyphe *g, float x, float y, float k) {
    float u0 = (float)g->x / fw, v0 = (float)g->y / fh, u1 = (float)(g->x + g->w) / fw, v1 = (float)(g->y + g->h) / fh;
    float X0 = x + g->left * k, Y0 = y - g->top * k, X1 = X0 + g->w * k, Y1 = Y0 + g->h * k;
    glTexCoord2f(u0, v0); glVertex2f(X0, Y0); glTexCoord2f(u1, v0); glVertex2f(X1, Y0);
    glTexCoord2f(u1, v1); glVertex2f(X1, Y1); glTexCoord2f(u0, v1); glVertex2f(X0, Y1);
}
static float largeur(const char *s, int n, float k) { float w = 0; int i; for (i = 0; i < n; i++) w += G[(unsigned char)s[i]].adv * k; return w; }

static void dessiner(HDC dc) {
    RECT r; HWND w = WindowFromDC(dc); float W, H, k, x, y, pas, larg; int i, nl = 0, deb[64], fin[64], d, o, prog = 0, fb = 0, at = 0, j0;
    DWORD age = GetTickCount() - debut; float a;
    if (!w || !GetClientRect(w, &r)) return; W = (float)(r.right - r.left); H = (float)(r.bottom - r.top); if (W < 64 || H < 64) return;
    if (wglGetCurrentContext() != tex_ctx) tex = 0;      /* new context: the texture has to be made again */
    if (!useProgram) { useProgram = (pf_uint)wglGetProcAddress("glUseProgram"); bindFb = (pf_enum_uint)wglGetProcAddress("glBindFramebufferEXT");
                       bindBuf = (pf_enum_uint)wglGetProcAddress("glBindBufferARB"); activeTex = (pf_enum)wglGetProcAddress("glActiveTextureARB"); blendEq = (pf_enum)wglGetProcAddress("glBlendEquationEXT"); }
    k = H * R.taille / ligne_h; pas = ligne_h * k * R.inter; larg = W * R.larg; if (R.larg_h > 0 && larg > H * R.larg_h) larg = H * R.larg_h;      /* ultra-wide: lines no wider than on 16:9 */
    /* lines: break at '\n', then at spaces, at most larg wide */
    for (i = 0, d = 0, o = -1; ; i++) {
        char c = texte[i];
        if (c == ' ' || c == 0 || c == '\n') { if (largeur(texte + d, i - d, k) > larg && o > d) { deb[nl] = d; fin[nl++] = o; d = o + 1; if (nl == 63) break; } o = i; }
        if (c == 0 || c == '\n') { deb[nl] = d; fin[nl++] = i; d = i + 1; o = -1; if (c == 0 || nl == 63) break; }
    }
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
    }
    return TRUE;
}
