/* Private-state diagnostics only: count native calculation/commit calls. */
.ifndef TRACE_BASE
.set TRACE_BASE, 0x06003700
.endif
.section .text
.global trace_calc
trace_calc:
 sts.l pr,@-r15
 mov.l counters,r1
 mov.l @r1,r2
 add #1,r2
 mov.l r2,@r1
 mov.l native_calc,r1
 jsr @r1
 nop
 mov.l result_src,r1
 mov.l calc_dest,r2
 mov #40,r3
copy_calc:
 mov.l @r1+,r4
 mov.l r4,@r2
 add #4,r2
 dt r3
 bf copy_calc
 lds.l @r15+,pr
 rts
 nop
.balign 4
counters: .long TRACE_BASE
native_calc: .long 0x06062ec0
result_src: .long 0x060c0600
calc_dest: .long TRACE_BASE+0x40
.global trace_commit
trace_commit:
 sts.l pr,@-r15
 mov.l commit_counter,r1
 mov.l @r1,r2
 add #1,r2
 mov.l r2,@r1
 mov.l result_src2,r1
 mov.l commit_dest,r2
 mov #40,r3
copy_commit:
 mov.l @r1+,r4
 mov.l r4,@r2
 add #4,r2
 dt r3
 bf copy_commit
 mov.l native_commit,r1
 jsr @r1
 nop
 lds.l @r15+,pr
 rts
 nop
.balign 4
commit_counter: .long TRACE_BASE+4
result_src2: .long 0x060c0600
commit_dest: .long TRACE_BASE+0xe0
native_commit: .long 0x06064220
