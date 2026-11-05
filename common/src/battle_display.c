/* Authored SH-2 result overlay. Native combat data is read-only here.
 * Experimental: state-injection validation precedes any media release. */
typedef unsigned int U;
typedef unsigned short H;
typedef unsigned char B;
#define M(a,t) (*(volatile t *)(a))
#ifndef DISPLAY_CONFIG
#define DISPLAY_CONFIG "../../ff/src/battle_display_config.h"
#endif
#include DISPLAY_CONFIG
struct Side { U hp, maximum, damage, miss, actor; };
struct Display { U seen, ticks, side, count, capacity_faults; struct Side sides[2]; };
#define D ((volatile struct Display *)0x06003f00)
#define INPUT ((volatile U *)0x06003700)
static void rect(int x,int y,int w,int h,H col){
 H q[16];U i;for(i=0;i<16;i++)q[i]=0;
 q[0]=4;q[2]=0xc0;q[3]=col;
 q[6]=x;q[7]=y;q[8]=x+w;q[9]=y;
 q[10]=x+w;q[11]=y+h;q[12]=x;q[13]=y+h;
 ((int(*)(H*,int))NATIVE_DRAW)(q,(col==0x7010?130:col==0x7002?128:col==0x7048?126:124)<<16);
}
/* Original 3x5 glyphs: 0..9, M,I,S,H,P. */
static const H font[]={0x7b6f,0x2c97,0x73e7,0x73cf,0x5bc9,0x79cf,0x79ef,0x7249,0x7bef,0x7bcf,0x5fed,0x7497,0x79cf,0x5bed,0x7be4};
static void glyph(int x,int y,U n){
 H bits=font[n],mask=0x4000;int r,c;
 for(r=0;r<5;r++)for(c=0;c<3;c++){
  if(bits&mask)rect(x+2*c,y+2*r,2,2,0x7001);
  mask>>=1;
 }
}
static void number(int x,int y,U v){
 U d=10000,n;int shown=0;
 while(d){n=0;while(v>=d){v-=d;n++;}
  if(n||shown||d==1){glyph(x,y,n);shown=1;}
  x+=8;d=d==10000?1000:d==1000?100:d==100?10:d==10?1:0;
 }
}
static int owner(void){
 U i,n=INPUT[5];
 if((n!=1&&n!=6)||M(VM,U)!=COMMIT_PC||M(DEPTH,B)!=n+1)return 0;
 for(i=0;i<n;i++)if(M(STACK+4*i,U)!=INPUT[6+i])return 0;
 return M(STACK+4*n,U)==COMMIT_RETURN;
}
static int prepare(void){
 U i,a,raw,r,flags,act=M(ACTIONS+1,B),table=M(ACTORS,U),units=M(UNITS,U);
 if(table<0x20200000||table>0x202ffb60||units<0x20200000||units>0x202ff100)return 0;
 D->count=0;D->side=0;D->ticks=0;
 for(i=0;i<2;i++){
  volatile struct Side *s=&D->sides[i];
  if(i && (act>=251 || (M(RESULT0,B)&0x10)))break;
  a=M(ACTOR_IDS+1-i,B);if(a>=74)return 0;
  /* Match the native recipient redirect before reading its current HP. */
  r=((U(*)(U))SUBSTITUTE)(a);
  if((r&255)!=255)a=r&255;
  else if(M(table+16*a+4,B)&0x20)a=M(table+16*a+6,B);
  if(a>=74)return 0;
  raw=M(table+16*a+2,B);if(raw>=128)return 0;
  s->actor=a;s->hp=M(units+30*raw+22,H);
  s->maximum=M(STATS+32*(1-i)+16,H);
  if(s->maximum<s->hp)s->maximum=s->hp;
  if(!s->maximum)s->maximum=1;
  r=i?RESULT1:RESULT0;flags=M(r,B);
  s->damage=M(r+2,H);s->miss=!(flags&0x40);
  if(s->miss && s->damage)return 0;
  D->count++;
 }
 return 1;
}
static void draw_side(void){
 volatile struct Side *s=&D->sides[D->side];
 U p=M(VERTICES,U)+12*(M(ACTOR_SLOT,H)+1+s->actor);
 int x=(M(p,int)>>16)-44,y=(M(p+4,int)>>16)-45;
 U tick=D->ticks,hp=s->hp,loss=s->damage,width=0,total,step;
 if(x< -154)x=-154;if(x>66)x=66;if(y< -106)y=-106;if(y>62)y=62;
 if(loss>hp)loss=hp;
 step=tick<16?0:tick<80?tick-16:64;
 hp-=((loss*step)>>6);total=hp*80;
 while(total>=s->maximum && width<80){total-=s->maximum;width++;}
 rect(x,y,88,40,0x7010);
 if(s->miss){glyph(x+28,y+2,10);glyph(x+36,y+2,11);glyph(x+44,y+2,12);glyph(x+52,y+2,12);}
 else number(x+24,y+2,s->damage);
 rect(x+4,y+15,80,7,0x7002);
 if(width)rect(x+4,y+15,width,7,0x7048);
 glyph(x+4,y+26,13);glyph(x+12,y+26,14);number(x+40,y+26,hp);
}
U display_commit(void){
 U count=INPUT[3];
 if(count!=D->seen && owner()){
  if(!D->ticks && !D->side && !prepare())goto done;
  if(D->side<D->count){
   U gbr;
   __asm__("stc gbr,%0":"=r"(gbr));
   /* At most 178 polygons; reserve margin in the native per-frame pool.
    * If exhausted, yield without writing past it, and retain bounded timing. */
   if((U)M(gbr+116,H)+208<=M(gbr+136,H))draw_side();
   else D->capacity_faults++;
   if(++D->ticks>=104){D->ticks=0;D->side++;}
   return 0;
  }
 }
done:
 D->seen=count;D->ticks=0;D->side=0;
 return ((U(*)(void))NATIVE_COMMIT)();
}
