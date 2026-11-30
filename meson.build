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
    depend_files: 'bayos.ld',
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
haribote_sys = custom_target('haribote.sys',
    input: [asmhead_bin, kernel_bin],
    output: 'haribote.sys',
    command: [cat, '@INPUT@'],
    capture: true,
    build_by_default: true)

# Applications: apilib and baygui are linked per app with app.ld, which
# emits the hrb header the kernel's app loader reads. Stack and malloc
# sizes are the values the old Makefile passed to obj2bim / bim2hrb.
rakusk_gen = generator(rakusk,
    output: '@BASENAME@.o',
    arguments: ['--format=elf', '@INPUT@', '@OUTPUT@'])

apilib = static_library('apilib',
    rakusk_gen.process(files(
        'apilib/alloca.nas',
        'apilib/api_alloctimer.nas',
        'apilib/api_beep.nas',
        'apilib/api_boxfilwin.nas',
        'apilib/api_closewin.nas',
        'apilib/api_cmdline.nas',
        'apilib/api_end.nas',
        'apilib/api_fclose.nas',
        'apilib/api_fopen.nas',
        'apilib/api_fread.nas',
        'apilib/api_free.nas',
        'apilib/api_freetimer.nas',
        'apilib/api_fseek.nas',
        'apilib/api_fsize.nas',
        'apilib/api_getkey.nas',
        'apilib/api_getlang.nas',
        'apilib/api_initmalloc.nas',
        'apilib/api_inittimer.nas',
        'apilib/api_linewin.nas',
        'apilib/api_malloc.nas',
        'apilib/api_openwin.nas',
        'apilib/api_point.nas',
        'apilib/api_putchar.nas',
        'apilib/api_putstr0.nas',
        'apilib/api_putstr1.nas',
        'apilib/api_putstrwin.nas',
        'apilib/api_refreshwin.nas',
        'apilib/api_settimer.nas',
        'apilib/bayos_get_wstr_info.nas',
        'apilib/bayos_msg_receive.nas',
        'apilib/bayos_msg_send.nas',
        'apilib/bayos_thread_id.nas',
        'apilib/bayos_thread_join.nas',
        'apilib/bayos_thread_kill.nas',
        'apilib/bayos_thread_yield.nas',
        'apilib/tomo_cpuid.nas',
        'apilib/tomo_getmouse.nas',
        'apilib/tomo_gettick.nas',
        'apilib/tomo_rdmsr.nas',
        'apilib/tomo_rdtsc.nas',
        'apilib/tomo_setlang.nas',
        'apilib/tomo_sysinfo.nas',
        'apilib/tomo_systime.nas',
        'apilib/tomo_wrmsr.nas',
    )),
    'apilib/memcpy.cpp',
    'apilib/printf.cpp',
    'apilib/new.cpp',
    'apilib/delete.cpp',
    # baygui and apilib's new.cpp use memset / strlen, which live in the
    # shared freestanding helpers (the kernel links the same file).
    'support.cpp')

# baygui.h includes <stdlib.h>; with -m32 the libstdc++ headers are not
# usable here, and baygui needs only the C declarations, so drop the
# C++ header paths for the targets that include baygui.h.
baygui = static_library('baygui', files(
    'baygui/lang/Integer.cpp',
    'baygui/lang/Math.cpp',
    'baygui/lang/Object.cpp',
    'baygui/lang/String.cpp',
    'baygui/util/ArrayList.cpp',
    'baygui/awt/Application.cpp',
    'baygui/awt/AWTEvent.cpp',
    'baygui/awt/Button.cpp',
    'baygui/awt/Checkbox.cpp',
    'baygui/awt/CheckboxGroup.cpp',
    'baygui/awt/Component.cpp',
    'baygui/awt/Container.cpp',
    'baygui/awt/Frame.cpp',
    'baygui/awt/FontMetrics.cpp',
    'baygui/awt/Graphics.cpp',
    'baygui/awt/Label.cpp',
    'baygui/awt/Listbox.cpp',
    'baygui/awt/Rectangle.cpp',
    'baygui/awt/Scrollbar.cpp',
    'baygui/awt/TextComponent.cpp',
    'baygui/awt/TextField.cpp',
    'baygui/awt/event/KeyEvent.cpp',
    'baygui/awt/event/MouseEvent.cpp'),
    cpp_args: ['-nostdinc++'])

apps = {
    'hello':   {'stack': 1024,  'malloc': 0,      'gui': false},
    'cat':     {'stack': 1024,  'malloc': 0,      'gui': false},
    'bball':   {'stack': 10240, 'malloc': 524288, 'gui': true},
    'guitest': {'stack': 10240, 'malloc': 524288, 'gui': true},
    'noiz2bg': {'stack': 10240, 'malloc': 524288, 'gui': true},
}

app_hrbs = []
foreach name, cfg : apps
    app_obj = static_library(name + '_obj', 'apps/' + name + '.cpp',
        cpp_args: ['-nostdinc++'])
    app_libs = cfg['gui'] ? [app_obj, baygui, apilib] : [app_obj, apilib]
    app_elf = custom_target(name + '.elf',
        input: app_libs,
        depend_files: 'app.ld',
        output: name + '.elf',
        # --no-check-sections: the loader allocates the code segment
        # (the file image) and the data segment separately, so the
        # offsets of .text and .data live in different segments and
        # may overlap (guitest's code is larger than its stack area).
        command: [ld, '-m', 'elf_i386', '-nostdlib', '--no-check-sections',
                  '-T', meson.current_source_dir() / 'app.ld',
                  '--defsym=__stack_size=' + cfg['stack'].to_string(),
                  '--defsym=__malloc_size=' + cfg['malloc'].to_string(),
                  '-o', '@OUTPUT@',
                  '--start-group', '@INPUT@', '--end-group'],
        build_by_default: true)
    app_hrbs += custom_target(name + '.hrb',
        input: app_elf,
        output: name + '.hrb',
        command: [objcopy, '-O', 'binary', '@INPUT@', '@OUTPUT@'],
        build_by_default: true)
endforeach

# Font file: tools/makefont.py converts the Shinonome Gothic 12
# files installed by the xfonts-shinonome package into
# SHGOTH12.UF5 (see tools/FONT.md). The font data is not stored
# in this repository.
font_uf5 = []
python3 = find_program('python3', required: false)
pcf2bdf = find_program('pcf2bdf', required: false)
shinonome_dir = '/usr/share/fonts/X11/misc'
have_shinonome = run_command('test', '-f',
    shinonome_dir / 'shnmk12.pcf.gz', check: false).returncode() == 0
if python3.found() and pcf2bdf.found() and have_shinonome
    font_uf5 = custom_target('SHGOTH12.UF5',
        depend_files: 'tools/makefont.py',
        output: 'SHGOTH12.UF5',
        command: [python3, meson.current_source_dir() / 'tools/makefont.py',
                  shinonome_dir, '@OUTPUT@'],
        build_by_default: true)
else
    warning('Shinonome font not found; the image will not include SHGOTH12.UF5 (see tools/FONT.md)')
endif

# Floppy image, when mtools is available. The wallpaper file the OS
# loads (BAYOS.BM5) is not in this repository, so it is not included.
mformat = find_program('mformat', required: false)
mcopy = find_program('mcopy', required: false)
if mformat.found() and mcopy.found()
    custom_target('haribote.img',
        input: [ipl_bin, haribote_sys, app_hrbs, font_uf5],
        output: 'haribote.img',
        command: ['sh', meson.current_source_dir() / 'mkimg.sh',
                  '@OUTPUT@', '@INPUT@'],
        build_by_default: true)
endif
