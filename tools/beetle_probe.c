/* Minimal libretro investigation host. Private outputs only; no game patches. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <stdbool.h>
#include <string.h>
#include <stdarg.h>
#include <dlfcn.h>
#include "libretro.h"
static const char *system_dir,*out;
static char *keys[256], *values[256]; static unsigned options;
static unsigned fmt=RETRO_PIXEL_FORMAT_0RGB1555,mask,frames;
static uint64_t samples; static FILE *audio_file;
static void *pixels;static unsigned width,height;static size_t stride;
static void logger(enum retro_log_level l,const char *s,...){va_list a;va_start(a,s);vfprintf(stderr,s,a);va_end(a);}
static bool env(unsigned c,void *p){switch(c){
case RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY:*(const char**)p=system_dir;return true;
case RETRO_ENVIRONMENT_GET_SAVE_DIRECTORY:*(const char**)p=out;return true;
case RETRO_ENVIRONMENT_GET_LOG_INTERFACE:((struct retro_log_callback*)p)->log=logger;return true;
case RETRO_ENVIRONMENT_SET_PIXEL_FORMAT:fmt=*(unsigned*)p;return fmt<=2;
case RETRO_ENVIRONMENT_GET_VARIABLE:{struct retro_variable*v=p;v->value=NULL;if(!strcmp(v->key,"beetle_saturn_cpucache_emumode")&&getenv("SATURN_CACHE")){v->value=getenv("SATURN_CACHE");return true;}for(unsigned j=0;j<options;j++)if(!strcmp(keys[j],v->key)){v->value=values[j];return true;}return false;}
case RETRO_ENVIRONMENT_SET_VARIABLES:{const struct retro_variable*v=p;for(;v->key&&options<256;v++){const char*s=strstr(v->value,"; ");if(!s)continue;keys[options]=strdup(v->key);values[options]=strdup(s+2);char*q=strchr(values[options],'|');if(q)*q=0;options++;}return true;}
case RETRO_ENVIRONMENT_GET_VARIABLE_UPDATE:*(bool*)p=false;return true;
case RETRO_ENVIRONMENT_GET_CORE_OPTIONS_VERSION:*(unsigned*)p=0;return true;
case RETRO_ENVIRONMENT_GET_INPUT_BITMASKS:return true;
case RETRO_ENVIRONMENT_SET_INPUT_DESCRIPTORS:case RETRO_ENVIRONMENT_SET_CONTROLLER_INFO:case RETRO_ENVIRONMENT_SET_SUPPORT_NO_GAME:case RETRO_ENVIRONMENT_SET_GEOMETRY:return true;
default:return false;}}
static void video(const void *p,unsigned w,unsigned h,size_t pitch){if(!p||p==RETRO_HW_FRAME_BUFFER_VALID)return;void *n=realloc(pixels,pitch*h);if(!n)exit(5);pixels=n;memcpy(pixels,p,pitch*h);width=w;height=h;stride=pitch;}
static void audio(int16_t l,int16_t r){samples++;if(audio_file){fwrite(&l,2,1,audio_file);fwrite(&r,2,1,audio_file);}}
static size_t batch(const int16_t *p,size_t n){samples+=n;if(audio_file)fwrite(p,4,n,audio_file);return n;}
static void poll(void){}
static int16_t input(unsigned p,unsigned d,unsigned i,unsigned id){if(p||d!=RETRO_DEVICE_JOYPAD)return 0;return id==RETRO_DEVICE_ID_JOYPAD_MASK?mask:id<16?!!(mask&(1u<<id)):0;}
static void shot(const char *path){FILE*f=fopen(path,"wb");if(!f||!pixels)exit(6);fprintf(f,"P6\n%u %u\n255\n",width,height);for(unsigned y=0;y<height;y++)for(unsigned x=0;x<width;x++){uint32_t v;unsigned char rgb[3];if(fmt==RETRO_PIXEL_FORMAT_XRGB8888){memcpy(&v,(char*)pixels+y*stride+x*4,4);rgb[0]=v>>16;rgb[1]=v>>8;rgb[2]=v;}else{uint16_t s;memcpy(&s,(char*)pixels+y*stride+x*2,2);v=s;unsigned shift=fmt==RETRO_PIXEL_FORMAT_RGB565?6:5;rgb[0]=((v>>(shift+5))&31)*255/31;rgb[1]=((v>>5)&((1u<<shift)-1))*255/((1u<<shift)-1);rgb[2]=(v&31)*255/31;}fwrite(rgb,1,3,f);}fclose(f);}
#define FN(ret,name,args) ret(*name)args=dlsym(lib,#name);if(!name){fprintf(stderr,"missing %s\n",#name);return 3;}
int main(int argc,char**argv){if(argc!=5)return 2;system_dir=argv[3];out=argv[4];void*lib=dlopen(argv[1],RTLD_NOW);if(!lib){fprintf(stderr,"%s\n",dlerror());return 3;}
FN(void,retro_set_environment,(retro_environment_t));FN(void,retro_set_video_refresh,(retro_video_refresh_t));FN(void,retro_set_audio_sample,(retro_audio_sample_t));FN(void,retro_set_audio_sample_batch,(retro_audio_sample_batch_t));FN(void,retro_set_input_poll,(retro_input_poll_t));FN(void,retro_set_input_state,(retro_input_state_t));FN(void,retro_init,(void));FN(bool,retro_load_game,(const struct retro_game_info*));FN(void,retro_run,(void));FN(void*,retro_get_memory_data,(unsigned));FN(size_t,retro_get_memory_size,(unsigned));FN(size_t,retro_serialize_size,(void));FN(bool,retro_serialize,(void*,size_t));FN(bool,retro_unserialize,(const void*,size_t));FN(void,retro_get_system_info,(struct retro_system_info*));FN(void,retro_get_system_av_info,(struct retro_system_av_info*));FN(void,retro_unload_game,(void));FN(void,retro_deinit,(void));
retro_set_environment(env);retro_set_video_refresh(video);retro_set_audio_sample(audio);retro_set_audio_sample_batch(batch);retro_set_input_poll(poll);retro_set_input_state(input);retro_init();struct retro_game_info g={.path=argv[2]};if(!retro_load_game(&g))return 4;struct retro_system_info info;retro_get_system_info(&info);struct retro_system_av_info av;retro_get_system_av_info(&av);printf("CORE %s %s FPS %.9f AUDIO %.0f\n",info.library_name,info.library_version,av.timing.fps,av.timing.sample_rate);fflush(stdout);
char line[2048],op[32],path[1800];unsigned n,m;while(fgets(line,sizeof(line),stdin)){if(sscanf(line,"%31s",op)!=1)continue;if(!strcmp(op,"quit"))break;if(!strcmp(op,"run")&&sscanf(line,"run %u %u",&n,&m)==2&&n<=36000){mask=m;for(unsigned j=0;j<n;j++)retro_run();frames+=n;printf("RUN frames=%u samples=%llu\n",frames,(unsigned long long)samples);}else if(sscanf(line,"%31s %1799s",op,path)==2){if(!strcmp(op,"sram_load")||!strcmp(op,"sram_save")){size_t z=retro_get_memory_size(RETRO_MEMORY_SAVE_RAM);void*b=retro_get_memory_data(RETRO_MEMORY_SAVE_RAM);bool load=!strcmp(op,"sram_load");if(!b||!z)return 12;FILE*f=fopen(path,load?"rb":"wb");if(!f)return 13;if(load){fseek(f,0,SEEK_END);long n=ftell(f);rewind(f);if(n!=(long)z||fread(b,1,z,f)!=z)return 14;}else if(fwrite(b,1,z,f)!=z)return 15;fclose(f);}else if(!strcmp(op,"audio")){if(audio_file)fclose(audio_file);audio_file=fopen(path,"wb");if(!audio_file)return 11;}else if(!strcmp(op,"shot"))shot(path);else if(!strcmp(op,"save")){size_t z=retro_serialize_size();void*b=malloc(z);if(!b||!retro_serialize(b,z))return 7;FILE*f=fopen(path,"wb");if(!f||fwrite(b,1,z,f)!=z)return 8;fclose(f);free(b);}else if(!strcmp(op,"load")){FILE*f=fopen(path,"rb");if(!f)return 9;fseek(f,0,SEEK_END);long z=ftell(f);rewind(f);void*b=malloc(z);if(!b||fread(b,1,z,f)!=(size_t)z||!retro_unserialize(b,z))return 10;fclose(f);free(b);}printf("OK %s\n",op);}fflush(stdout);}if(audio_file)fclose(audio_file);retro_unload_game();retro_deinit();free(pixels);return 0;}
