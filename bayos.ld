/* Kernel link layout: asmhead loads the kernel at BOTPAK = 0x280000. */
ENTRY(_HariMain)
SECTIONS {
    . = 0x280000;
    .text : { *(.text*) }
    .rodata : { *(.rodata*) *(.eh_frame*) }
    .data : { *(.data*) }
    .bss : { *(.bss*) *(COMMON) }
}
