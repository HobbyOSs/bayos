/* Application link layout with the hrb header, in the same form as
   bayos.ld. The kernel's app loader (task_exec) reads offset 0 = segment
   size, 12 = stack initial value and data destination offset in the data
   segment, 16 = data size, 20 = data position in the file, 32 = malloc
   area start offset in the data segment, and enters at offset 27.
   __stack_size and __malloc_size come from the build (per app). */
ENTRY(_HariMain)
SECTIONS {
    .head 0x0 : {
        LONG((__stack_size + SIZEOF(.data) + __malloc_size + 255) / 256 * 256)
                                                            /*  0: segment size (multiple of 256: the
                                                               console checks that byte 0 is 0) */
        LONG(0x69726148)                                    /*  4: signature "Hari" */
        LONG(0)                                             /*  8: mmarea size */
        LONG(__stack_size)                                  /* 12: stack initial value and data destination */
        LONG(SIZEOF(.data))                                 /* 16: data size */
        LONG(LOADADDR(.data))                               /* 20: data position in the file */
        LONG(0xE9000000)                                    /* 24: entry jump opcode (0xE9 at offset 27) */
        LONG(_HariMain - 0x20)                              /* 28: entry jump displacement */
        LONG(__stack_size + SIZEOF(.data))                  /* 32: malloc area start */
    }
    .text : { *(.text*) }
    .data __stack_size : AT(ADDR(.text) + SIZEOF(.text)) {
        *(.data*)
        *(.rodata*)
        *(.bss*)
        *(COMMON)
    }
    /DISCARD/ : { *(.eh_frame*) *(.note*) *(.comment*) }
}
