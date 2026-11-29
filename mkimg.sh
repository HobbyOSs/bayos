#!/bin/sh
# Build a 1.44MB FAT12 floppy image: mkimg.sh OUT IPL SYS FILE...
# haribote.sys must be copied first; the boot code expects it at the
# start of the file area.
set -e
out=$1; ipl=$2; sys=$3; shift 3
rm -f "$out"
mformat -f 1440 -C -B "$ipl" -i "$out" ::
mcopy -i "$out" "$sys" ::HARIBOTE.SYS
for f in "$@"; do
    name=$(basename "$f" | tr 'a-z' 'A-Z')
    mcopy -i "$out" "$f" "::$name"
done
