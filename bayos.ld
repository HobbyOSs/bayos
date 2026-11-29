/* Kernel link layout with the hrb header, following opennask's os.lds.
   asmhead copies this binary to BOTPAK (0x280000), then reads the header:
   offset 12 = stack initial value and .data destination, 16 = .data size,
   20 = .data position in this file. Execution enters at offset 27, where
   the header holds a jump to HariMain. Code addresses are offsets from
   BOTPAK (the code segment base), data addresses are linear. */
ENTRY(_HariMain)
SECTIONS {
    .head 0x0 : {
        LONG(3136 * 1024)       /*  0: stack + .data + heap size (the old obj2bim build used stack:3136k) */
        LONG(0x69726148)        /*  4: signature "Hari" */
        LONG(0)                 /*  8: mmarea size */
        LONG(0x310000)          /* 12: stack initial value and .data destination */
        LONG(SIZEOF(.data))     /* 16: .data size */
        LONG(LOADADDR(.data))   /* 20: .data position in the file */
        LONG(0xE9000000)        /* 24: entry jump opcode (0xE9 at offset 27) */
        LONG(_HariMain - 0x20)  /* 28: entry jump displacement */
        LONG(0)                 /* 32: heap start */
    }
    .text : { *(.text*) }
    .data 0x310000 : AT(ADDR(.text) + SIZEOF(.text)) {
        *(.data*)
        *(.rodata*)
        *(.bss*)
        *(COMMON)
    }
    /DISCARD/ : { *(.eh_frame*) *(.note*) *(.comment*) }
}
