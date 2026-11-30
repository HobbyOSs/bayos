#!/usr/bin/env python3
"""Build SHGOTH12.UF5, the font file BayOS loads at boot, from the
Shinonome Gothic 12 dot font (Public Domain, /efont Project).

The UF5 format is defined by the loader in system/sheet.cpp:
  bytes 0-1: glyph count (uint16 LE), bytes 2-3: unused, records from 4.
  record:    code (uint16 LE, UCS2), 2 unused bytes, width, height,
             then (width * height + 7) / 8 bytes of bitmap,
             bits in LSB-first order, x fastest.
SheetCtl::drawString looks glyphs up by UCS2 code, so one file holds
both the half-width (6x12) and full-width (12x12) glyphs.

Sources: the Shinonome Gothic 12 files from the Debian package
xfonts-shinonome. The font data itself is not stored in this
repository; it comes from the installed package (see tools/FONT.md):
  shnmk12    Shinonome Gothic 12, JIS X 0208 (full-width, 12x12)
  shnm6x12a  Shinonome Gothic 12, ISO 8859-1 (half-width, 6x12)
  shnm6x12r  Shinonome Gothic 12, JIS X 0201 (only the half-width
             katakana are used; the rest duplicates shnm6x12a)

Usage: makefont.py [font dir] [output path]
  font dir defaults to /usr/share/fonts/X11/misc, where the
  xfonts-shinonome package installs the PCF files. Files may be
  .bdf, .pcf or .pcf.gz; PCF is converted with pcf2bdf (Debian
  package pcf2bdf). Output defaults to assets/SHGOTH12.UF5.
  Meson runs this script during the build.
  See tools/FONT.md for the full procedure.
"""
import gzip
import os
import shutil
import struct
import subprocess
import sys

CELL_H = 12
DEFAULT_FONT_DIR = "/usr/share/fonts/X11/misc"


def read_bdf(font_dir, name):
    for ext in (".bdf", ".pcf", ".pcf.gz"):
        path = os.path.join(font_dir, name + ext)
        if not os.path.exists(path):
            continue
        if ext == ".bdf":
            with open(path, encoding="ascii", errors="replace") as f:
                return f.read()
        pcf2bdf = shutil.which("pcf2bdf")
        if pcf2bdf is None:
            sys.exit("pcf2bdf not found; install the pcf2bdf package "
                     "or pass a directory with .bdf files")
        if ext.endswith(".gz"):
            import tempfile
            with gzip.open(path, "rb") as f:
                raw = f.read()
            with tempfile.NamedTemporaryFile(
                    suffix=".pcf", delete=False) as tmp:
                tmp.write(raw)
                path = tmp.name
        proc = subprocess.run([pcf2bdf, path], capture_output=True)
        if proc.returncode != 0:
            sys.exit(f"pcf2bdf failed for {path}")
        return proc.stdout.decode("ascii", errors="replace")
    sys.exit(f"{name} (.bdf/.pcf/.pcf.gz) not found in {font_dir}")


def parse_bdf(text):
    """Return (ascent, {encoding: (width, rows)}) with rows as int lists."""
    ascent = 10
    glyphs = {}
    enc = bbx = None
    rows = []
    in_bitmap = False
    for line in text.splitlines():
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "FONT_ASCENT":
            ascent = int(parts[1])
        elif parts[0] == "ENCODING":
            enc = int(parts[1])
        elif parts[0] == "BBX":
            bbx = tuple(int(p) for p in parts[1:5])  # w, h, xoff, yoff
        elif parts[0] == "BITMAP":
            in_bitmap = True
            rows = []
        elif parts[0] == "ENDCHAR":
            if enc is not None and bbx is not None:
                w, h, xoff, yoff = bbx
                glyphs[enc] = (w, h, xoff, yoff, rows, ascent)
            enc = bbx = None
            in_bitmap = False
        elif in_bitmap:
            rows.append(int(parts[0], 16))
    return glyphs


def place(glyph, cell_w):
    """Render one BDF glyph into a cell_w x CELL_H bitmap (0/1 rows)."""
    w, h, xoff, yoff, rows, ascent = glyph
    cell = [[0] * cell_w for _ in range(CELL_H)]
    top = ascent - yoff - h
    nbytes = (w + 7) // 8
    for r, val in enumerate(rows[:h]):
        y = top + r
        if not 0 <= y < CELL_H:
            continue
        for x in range(w):
            byte = val >> (8 * (nbytes - 1 - x // 8))
            if (byte >> (7 - x % 8)) & 1 and 0 <= xoff + x < cell_w:
                cell[y][xoff + x] = 1
    return cell


def pack(cell, cell_w):
    out = bytearray((cell_w * CELL_H + 7) // 8)
    for y in range(CELL_H):
        for x in range(cell_w):
            if cell[y][x]:
                idx = y * cell_w + x
                out[idx // 8] |= 1 << (idx % 8)
    return bytes(out)


def jisx0208_to_unicode(enc):
    try:
        return ord(bytes(((enc >> 8) + 0x80, (enc & 0xFF) + 0x80))
                   .decode("euc_jp"))
    except (UnicodeDecodeError, ValueError):
        return None


def main():
    font_dir = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_FONT_DIR
    out_path = sys.argv[2] if len(sys.argv) > 2 else "assets/SHGOTH12.UF5"

    records = {}  # UCS2 code -> (width, packed bitmap)

    def add(cp, glyph, cell_w):
        if cp is not None and cp not in records:
            records[cp] = (cell_w, pack(place(glyph, cell_w), cell_w))

    for enc, glyph in parse_bdf(read_bdf(font_dir, "shnm6x12a")).items():
        if enc <= 0xFF:
            add(enc, glyph, 6)
    for enc, glyph in parse_bdf(read_bdf(font_dir, "shnm6x12r")).items():
        if 0xA1 <= enc <= 0xDF:  # half-width katakana in JIS X 0201
            add(ord(bytes([enc]).decode("shift_jis")), glyph, 6)
    for enc, glyph in parse_bdf(read_bdf(font_dir, "shnmk12")).items():
        add(jisx0208_to_unicode(enc), glyph, 12)

    for probe in (0x41, 0x3042, 0x8A9E):  # 'A', 'あ', '語'
        assert probe in records, f"glyph U+{probe:04X} missing"
    assert len(records) > 6900, f"too few glyphs: {len(records)}"

    with open(out_path, "wb") as f:
        f.write(struct.pack("<HH", len(records), 0))
        for cp in sorted(records):
            w, bitmap = records[cp]
            f.write(struct.pack("<HHBB", cp, 0, w, CELL_H) + bitmap)
    print(f"wrote {out_path}: {len(records)} glyphs")


if __name__ == "__main__":
    main()
