/* SH-2 prologue adapters, linked at 06003400 (IP padding). Final diagnostic adapter. Original game bytes excluded. */
.section .text
.global scroll_adapter
scroll_adapter:
 mov.l r8,@-r15
 mov.l r9,@-r15
 sts.l pr,@-r15
 mov #1,r8
 mov.l vm_pc,r1
 mov.l @r1,r1
 mov.l scroll_pc,r2
 cmp/eq r2,r1
 bf scroll_loop
 mov.l input_held,r1
 mov.w @r1,r0
 extu.w r0,r0
 mov #-128,r1
 extu.b r1,r1
 cmp/eq r1,r0
 bf scroll_loop
 mov #6,r8
scroll_loop:
 mov.l native_scroll,r9
 jsr @r9
 nop
 dt r8
 bf scroll_loop
 lds.l @r15+,pr
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
.balign 4
vm_pc: .long 0x060c6d70
scroll_pc: .long 0x2022734a
input_held: .long 0x060c6b42
native_scroll: .long 0x0607a79c
.global input_adapter
input_adapter:
 mov.l input_vm_pc,r1
 mov.l @r1,r1
 mov.l wait_pc,r2
 cmp/eq r2,r1
 bf original_input
 mov.l input_buttons,r1
 mov.w @r1,r0
 extu.w r0,r0
 mov #-128,r1
 extu.b r1,r1
 cmp/eq r1,r0
 bf original_input
 mov.w no_input,r0
 rts
 nop
original_input:
 mov.l native_input,r0
 jmp @r0
 nop
.balign 2
no_input: .word 0x501c
.balign 4
input_vm_pc: .long 0x060c6d70
wait_pc: .long 0x20227353
input_buttons: .long 0x060c6b42
native_input: .long 0x0601ba48
