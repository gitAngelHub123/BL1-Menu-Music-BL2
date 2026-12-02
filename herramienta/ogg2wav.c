/* ogg2wav: decodes an Ogg Vorbis file to 16-bit WAV using a libvorbisfile DLL
   given on the command line. Usage: ogg2wav.exe <vorbisfile.dll> <in.ogg> <out.wav>
   MIT License (c) 2026 Angel */
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { int version; int channels; long rate; } vinfo;
typedef int (*fopen_t)(const char *, void *);
typedef vinfo *(*info_t)(void *, int);
typedef long (*read_t)(void *, char *, int, int, int, int, int *);
typedef int (*clear_t)(void *);
static void w32(FILE *f, unsigned v) { fwrite(&v, 4, 1, f); }
static void w16(FILE *f, unsigned short v) { fwrite(&v, 2, 1, f); }
int main(int argc, char **argv) {
    if (argc != 4) return 2;
    char dir[MAX_PATH]; strncpy(dir, argv[1], MAX_PATH - 1); dir[MAX_PATH - 1] = 0;
    char *s = strrchr(dir, '\\'); if (!s) s = strrchr(dir, '/');
    if (s) { *s = 0; SetDllDirectoryA(dir); }
    HMODULE h = LoadLibraryA(argv[1]);
    if (!h) { fprintf(stderr, "LoadLibrary failed %lu\n", GetLastError()); return 3; }
    fopen_t ov_fopen = (fopen_t)GetProcAddress(h, "ov_fopen");
    info_t ov_info = (info_t)GetProcAddress(h, "ov_info");
    read_t ov_read = (read_t)GetProcAddress(h, "ov_read");
    clear_t ov_clear = (clear_t)GetProcAddress(h, "ov_clear");
    if (!ov_fopen || !ov_info || !ov_read || !ov_clear) return 4;
    static char vf[16384];
    if (ov_fopen(argv[2], vf) != 0) return 5;
    vinfo *vi = ov_info(vf, -1);
    int ch = vi->channels; long rate = vi->rate;
    FILE *o = fopen(argv[3], "wb"); if (!o) return 6;
    fwrite("RIFF\0\0\0\0WAVEfmt ", 1, 16, o);
    w32(o, 16); w16(o, 1); w16(o, ch); w32(o, rate); w32(o, rate * ch * 2); w16(o, ch * 2); w16(o, 16);
    fwrite("data\0\0\0\0", 1, 8, o);
    static char buf[65536]; int sec = 0; unsigned total = 0;
    for (;;) {
        long n = ov_read(vf, buf, sizeof buf, 0, 2, 1, &sec);
        if (n == 0) break;
        if (n < 0) continue;
        fwrite(buf, 1, n, o); total += n;
    }
    ov_clear(vf);
    fseek(o, 4, SEEK_SET); w32(o, 36 + total);
    fseek(o, 40, SEEK_SET); w32(o, total);
    fclose(o);
    return total ? 0 : 7;
}
