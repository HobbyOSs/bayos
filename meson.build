# Linux build for ipl / asmhead / kernel with Meson + Ninja.
# Requires: rakusk on PATH, a 32-bit capable g++, and binutils (ld, objcopy).
# Usage: meson setup build && ninja -C build
project('bayos', 'cpp',
    version: '0.1',
    meson_version: '>=1.3',
    default_options: ['buildtype=plain', 'b_staticpic=false'])

rakusk = find_program('rakusk', required: true)
ld = find_program('ld', required: true)
objcopy = find_program('objcopy', required: true)
cat = find_program('cat', required: true)

add_project_arguments([
    '-m32', '-Os',
    '-fno-builtin', '-fno-exceptions', '-fno-rtti',
    '-fleading-underscore',
    '-fno-pic', '-fno-pie', '-fno-sized-deallocation', '-fno-stack-protector',
    '-U_FORTIFY_SOURCE',
    '-include', 'stdarg.h',   # console.cpp uses va_start without including it
], language: 'cpp')

# Boot sector and asmhead: raw binaries straight from rakusk.
ipl_bin = custom_target('ipl.bin',
    input: 'ipl.nas',
    output: 'ipl.bin',
    command: [rakusk, '@INPUT@', '@OUTPUT@'],
    build_by_default: true)

asmhead_bin = custom_target('asmhead.bin',
    input: 'asmhead.nas',
    output: 'asmhead.bin',
    command: [rakusk, '@INPUT@', '@OUTPUT@'],
    build_by_default: true)

# naskfunc: ask rakusk for ELF directly. Converting its WCOFF output with
# objcopy instead would carry the in-place addend over unchanged, and calls
# to external symbols would land 4 bytes past their targets (COFF REL32 is
# relative to the end of the field, ELF R_386_PC32 to the field itself).
naskfunc_o = custom_target('naskfunc.o',
    input: 'naskfunc.nas',
    output: 'naskfunc.o',
    command: [rakusk, '--format=elf', '@INPUT@', '@OUTPUT@'])

kernel_srcs = files(
    'bayos.cpp',
    'system/descriptor.cpp',
    'system/console.cpp',
    'system/ihandler.cpp',
    'system/jpegls.cpp',
    'system/memory.cpp',
    'system/message.cpp',
    'system/scheduler.cpp',
    'system/sheet.cpp',
    'driver/beep.cpp',
    'driver/clock.cpp',
    'driver/dtk5s.cpp',
    'driver/fat12.cpp',
    'driver/file.cpp',
    'driver/ide.cpp',
    'driver/iso9660.cpp',
    'driver/keyboard.cpp',
    'driver/mouse.cpp',
    'driver/pci.cpp',
    'driver/pic.cpp',
    'driver/timer.cpp',
    'support.cpp',
)
# system/alloca.nas is not linked: g++ output does not reference _alloca.
kernel_lib = static_library('bayos_kernel', kernel_srcs)

kernel_elf = custom_target('bayos.elf',
    input: kernel_lib,
    output: 'bayos.elf',
    depends: naskfunc_o,
    command: [ld, '-m', 'elf_i386', '-nostdlib',
              '-T', meson.current_source_dir() / 'bayos.ld',
              '-o', '@OUTPUT@',
              meson.current_build_dir() / 'naskfunc.o',
              '@INPUT@'],
    build_by_default: true)

kernel_bin = custom_target('bayos.bin',
    input: kernel_elf,
    output: 'bayos.bin',
    command: [objcopy, '-O', 'binary', '@INPUT@', '@OUTPUT@'],
    build_by_default: true)

# haribote.sys is asmhead.bin followed by the kernel binary.
custom_target('haribote.sys',
    input: [asmhead_bin, kernel_bin],
    output: 'haribote.sys',
    command: [cat, '@INPUT@'],
    capture: true,
    build_by_default: true)
