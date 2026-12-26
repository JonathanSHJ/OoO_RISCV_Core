/* Code at 0x80000000, where Spike's memory starts and the core will reset to. */
OUTPUT_ARCH(riscv)
ENTRY(_start)
SECTIONS {
  . = 0x80000000;
  .text : { *(.text.init) *(.text*) }
  . = ALIGN(0x1000);
  .data : { __global_pointer$ = . + 0x800; *(.data*) *(.sdata*) }
  .bss  : { *(.bss*) *(.sbss*) }
}
