// C library routines the kernel uses but nothing else in this tree
// defines (memset, strlen, strcat, strncmp, vsprintf). The old Windows
// build took them from the toolchain side (obj2bim and haribote.rul).
#include <stddef.h>
#include <stdarg.h>

extern "C" {

void *memset(void *d, int c, size_t sz) {
    unsigned char *p = (unsigned char *) d;
    for (size_t i = 0; i < sz; i++) p[i] = (unsigned char) c;
    return d;
}

size_t strlen(const char *s) {
    size_t n = 0;
    while (s[n]) n++;
    return n;
}

char *strcat(char *d, const char *s) {
    char *p = d + strlen(d);
    while (*s) *p++ = *s++;
    *p = 0;
    return d;
}

int strncmp(const char *a, const char *b, size_t n) {
    for (size_t i = 0; i < n; i++) {
        if (a[i] != b[i] || a[i] == 0) return (unsigned char) a[i] - (unsigned char) b[i];
    }
    return 0;
}

static char *put_uint(char *out, unsigned int v, int base, int width, char pad) {
    char tmp[32];
    int len = 0;
    if (v == 0) tmp[len++] = '0';
    while (v) {
        int digit = v % base;
        tmp[len++] = digit < 10 ? '0' + digit : 'a' + digit - 10;
        v /= base;
    }
    for (int i = len; i < width; i++) *out++ = pad;
    while (len) *out++ = tmp[--len];
    return out;
}

int vsprintf(char *str, const char *format, va_list args) {
    char *out = str;
    for (const char *f = format; *f; f++) {
        if (*f != '%') { *out++ = *f; continue; }
        f++;
        char pad = ' ';
        if (*f == '0') { pad = '0'; f++; }
        int width = 0;
        while (*f >= '0' && *f <= '9') { width = width * 10 + (*f - '0'); f++; }
        if (*f == 'l') f++;
        switch (*f) {
        case 'd': case 'i': {
            int v = va_arg(args, int);
            if (v < 0) { *out++ = '-'; out = put_uint(out, (unsigned int) -v, 10, width - 1, pad); }
            else out = put_uint(out, (unsigned int) v, 10, width, pad);
            break;
        }
        case 'u': out = put_uint(out, va_arg(args, unsigned int), 10, width, pad); break;
        case 'x': out = put_uint(out, va_arg(args, unsigned int), 16, width, pad); break;
        case 's': {
            const char *s = va_arg(args, const char *);
            if (!s) s = "(null)";
            while (*s) *out++ = *s++;
            break;
        }
        case 'c': *out++ = (char) va_arg(args, int); break;
        case '%': *out++ = '%'; break;
        default: *out++ = '%'; *out++ = *f; break;
        }
    }
    *out = 0;
    return (int) (out - str);
}

} // extern "C"
