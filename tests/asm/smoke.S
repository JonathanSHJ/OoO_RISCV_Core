# Small RV32IM program: ALU, multiply, a loop, a call, and all store sizes.
# Ends by writing tohost: 1 = pass, 3 = fail.
.globl _start
_start:
.option push
.option norelax              # gp must be set before the linker may use it
  la   gp, __global_pointer$
.option pop
  la   s0, scratch
  li   a0, 0                 # sum
  li   a1, 5                 # counter
loop:
  add  a0, a0, a1
  addi a1, a1, -1
  bnez a1, loop              # sum = 15
  li   a2, 3
  mul  a0, a0, a2            # 45
  jal  ra, store_all
  lw   a3, 0(s0)
  bne  a3, a0, fail
  lbu  a4, 4(s0)
  bne  a4, a0, fail
  lhu  a5, 6(s0)
  bne  a5, a0, fail
  addi x0, a0, 1             # write to x0: must not appear as a register write
  li   t0, 1
  j    done
store_all:
  sw   a0, 0(s0)
  sb   a0, 4(s0)
  sh   a0, 6(s0)
  ret
fail:
  li   t0, 3
done:
  la   t1, tohost
  sw   t0, 0(t1)
1: j 1b

.data
.align 6
.globl tohost
tohost: .dword 0
.align 6
.globl fromhost
fromhost: .dword 0
scratch: .dword 0
