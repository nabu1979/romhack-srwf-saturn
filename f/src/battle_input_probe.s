/* Confirmation diagnostics only. No map display or boot integration yet. */
.ifndef SKIP_STATE
.set SKIP_STATE, 0x06003e00
.endif
.section .text
.global enemy_input
 enemy_input:
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov.l r10,@-r15
 sts.l pr,@-r15
 mov.l data_base,r8
 mov #-1,r10
 mov.l vm,r1
 mov.l @r1,r1
 mov.l prompt,r2
 cmp/eq r2,r1
 bt at_prompt
 mov #0,r1
 bra call_input
 mov.l r1,@(4,r8)
at_prompt:
 mov #0,r1
 mov.l r1,@r8
 mov.l held,r1
 mov.w @r1,r0
 extu.w r0,r0
 tst r0,r0
 bf has_input
 mov #1,r1
 bra call_input
 mov.l r1,@(4,r8)
has_input:
 cmp/eq #64,r0
 bf call_input
 mov.l @(4,r8),r1
 tst r1,r1
 bt call_input
 mov.l pressed,r9
 mov.w @r9,r0
 extu.w r0,r0
 cmp/eq #64,r0
 bf call_input
 mov.l menu,r1
 mov.b @r1,r0
 cmp/eq #11,r0
 bf call_input
 add #2,r1
 mov.w @r1,r0
 tst r0,r0
 bf call_input
 mov.l selection,r1
 mov.b @r1,r0
 tst r0,r0
 bf call_input
 mov.l depth,r1
 mov.b @r1,r0
 cmp/eq #6,r0
 bf call_input
 mov.l stack,r1
 mov.l @(20,r1),r2
 mov.l expected_tail,r3
 cmp/eq r3,r2
 bf call_input
 mov r8,r2
 add #24,r2
 mov #6,r3
 mov.l r3,@(20,r8)
copy_prefix:
 mov.l @r1+,r0
 mov.l r0,@r2
 add #4,r2
 dt r3
 bf copy_prefix
 mov #0,r1
 mov.l r1,@(4,r8)
 mov #1,r1
 mov.l r1,@r8
 mov.l @(8,r8),r1
 add #1,r1
 mov.l r1,@(8,r8)
 mov.w @r9,r10
 mov.w confirm,r1
 mov.w r1,@r9
call_input:
 mov.l native_input,r1
 jsr @r1
 nop
 cmp/pz r10
 bf input_done
 mov.w r10,@r9
 mov.w accepted_return,r1
 cmp/eq r1,r0
 bt input_done
 mov #0,r1
 mov.l r1,@r8
input_done:
 lds.l @r15+,pr
 mov.l @r15+,r10
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
.balign 2
confirm: .word 0x0400
accepted_return: .word 0x5001
.balign 4
data_base: .long SKIP_STATE
vm: .long 0x060c0900
prompt: .long 0x2022c16a
held: .long 0x060c06d2
pressed: .long 0x060c06d4
menu: .long 0x060c30f0
selection: .long 0x060c317b
depth: .long 0x060c0944
stack: .long 0x060c0904
expected_tail: .long 0x20230007
native_input: .long 0x0601abe0
.global battle_condition
battle_condition:
 mov.l r8,@-r15
 mov.l r9,@-r15
 sts.l pr,@-r15
 mov.l native_condition,r1
 jsr @r1
 nop
 mov r0,r8
 mov.l gate_vm,r1
 mov.l @r1,r1
 mov.l gate_pc,r2
 cmp/eq r2,r1
 bf gate_done
 mov.l gate_data,r9
 mov #0,r1
 mov.l r1,@(4,r9)
 mov.l @r9,r1
 tst r1,r1
 bt gate_done
 mov #0,r1
 mov.l r1,@r9
 mov.l gate_depth,r1
 mov.b @r1,r0
 mov.l r0,@(16,r9)
 mov.l @(20,r9),r3
 cmp/eq r3,r0
 bf gate_done
 mov.l gate_stack,r1
 mov r9,r2
 add #24,r2
compare_prefix:
 mov.l @r1+,r0
 mov.l @r2+,r4
 cmp/eq r0,r4
 bf gate_done
 dt r3
 bf compare_prefix
 mov.l condition_flag,r1
 mov.b @r1,r0
 and #127,r0
 mov.b r0,@r1
 mov.l @(12,r9),r1
 add #1,r1
 mov.l r1,@(12,r9)
gate_done:
 mov r8,r0
 lds.l @r15+,pr
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
.balign 4
native_condition: .long 0x0601faa8
gate_vm: .long 0x060c0900
gate_pc: .long 0x2022c257
gate_data: .long SKIP_STATE
gate_depth: .long 0x060c0944
gate_stack: .long 0x060c0904
condition_flag: .long 0x060c0715

.global player_input
player_input:
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov.l r10,@-r15
 sts.l pr,@-r15
 mov.l p_data,r8
 mov #-1,r10
 mov.l p_vm,r1
 mov.l @r1,r1
 mov.l p_pc,r2
 cmp/eq r2,r1
 bt p_prompt
 mov #0,r1
 bra p_native
 mov.l r1,@(4,r8)
p_prompt:
 mov #0,r1
 mov.l r1,@r8
 mov.l p_held,r9
 mov.w @r9,r0
 extu.w r0,r0
 tst r0,r0
 bf p_pressed
 mov #1,r1
 bra p_native
 mov.l r1,@(4,r8)
p_pressed:
 cmp/eq #64,r0
 bf p_native
 mov.l @(4,r8),r1
 tst r1,r1
 bt p_native
 mov.l p_new,r1
 mov.w @r1,r0
 extu.w r0,r0
 cmp/eq #64,r0
 bf p_native
 mov.l p_depth,r1
 mov.b @r1,r0
 cmp/eq #1,r0
 bf p_native
 mov.l p_stack,r1
 mov.l @r1,r2
 mov.l p_return,r3
 cmp/eq r3,r2
 bt p_owner_ok
 mov.l p_moved_return,r3
 cmp/eq r3,r2
 bf p_native
p_owner_ok:
 mov.l r2,@(24,r8)
 mov #1,r1
 mov.l r1,@(20,r8)
 mov.l r1,@r8
 mov #0,r1
 mov.l r1,@(4,r8)
 mov.l @(8,r8),r1
 add #1,r1
 mov.l r1,@(8,r8)
 mov.w @r9,r10
 mov.w p_confirm,r1
 mov.w r1,@r9
p_native:
 mov.l p_original,r1
 jsr @r1
 nop
 cmp/pz r10
 bf p_done
 mov.w r10,@r9
 mov.w p_accepted,r1
 cmp/eq r1,r0
 bt p_done
 mov #0,r1
 mov.l r1,@r8
p_done:
 lds.l @r15+,pr
 mov.l @r15+,r10
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
.balign 2
p_confirm: .word 0x0400
p_accepted: .word 0x5002
.balign 4
p_data: .long SKIP_STATE
p_vm: .long 0x060c0900
p_pc: .long 0x2022c1c9
p_held: .long 0x060c06d2
p_new: .long 0x060c06d4
p_depth: .long 0x060c0944
p_stack: .long 0x060c0904
p_return: .long 0x2022b881
p_moved_return: .long 0x2022b7a1
p_original: .long 0x06003444
