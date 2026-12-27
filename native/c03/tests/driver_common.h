#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <inttypes.h>
#include <string.h>
#include "si_foundations/c03.h"
#ifdef __cplusplus
#include "si_foundations/c03.hpp"
#define VERIFY(x) si_foundations::evaluate_c03(*(x))
#define LANGUAGE "C++17"
#else
#define VERIFY(x) si_c03_evaluate(x)
#define LANGUAGE "C11"
#endif
static int nib(char c){if(c>='0'&&c<='9')return c-'0';if(c>='a'&&c<='f')return c-'a'+10;return -1;}
static int unhex(const char *s,uint8_t *b,size_t cap,size_t *n){
 if(!strcmp(s,"-")){*n=0;return 1;}size_t l=strlen(s);if(l&1||l/2>cap)return 0;
 for(size_t i=0;i<l/2;i++){int a=nib(s[i*2]),c=nib(s[i*2+1]);if(a<0||c<0)return 0;b[i]=(uint8_t)(a*16+c);}*n=l/2;return 1;
}
static void hex32(const uint8_t *b,char *out){static const char dig[]="0123456789abcdef";for(size_t i=0;i<32;i++){out[i*2]=dig[b[i]>>4];out[i*2+1]=dig[b[i]&15];}out[64]=0;}
static uint64_t version(const uint8_t *p){uint64_t x=0;for(int i=0;i<8;i++)x=(x<<8)|p[i];return x;}
static int zeros(const uint8_t *p,size_t n){for(size_t i=0;i<n;i++)if(p[i])return 0;return 1;}
int main(int argc,char **argv){
 if(argc!=2)return 2;
 FILE *fp=fopen(argv[1],"r");if(!fp)return 2;
 char line[32768];int passed=0,total=0;
 while(fgets(line,sizeof line,fp)){
  line[strcspn(line,"\r\n")]=0;char *cols[11];int count=0;
  for(char *p=strtok(line,"\t");p&&count<11;p=strtok(NULL,"\t"))cols[count++]=p;
  if(count!=11){fclose(fp);return 2;}
  uint8_t b[5][8192];size_t sizes[5];
  for(int i=0;i<5;i++){if(!unhex(cols[i+6],b[i],sizeof b[i],&sizes[i])){fclose(fp);return 2;}}
  si_c03_bytes x[5];for(int i=0;i<5;i++){x[i].p=b[i];x[i].n=sizes[i];}
  si_c03_input in;in.context=x[0];in.active_proof=x[1];in.head=x[2];in.chain=x[3];in.latest_payload=x[4];
  si_c03_output out=VERIFY(&in);const char *result=si_c03_result_name(out.result),*effective=out.effective_verified?"Y":"N",*updated=out.updated?"Y":"N";
  char ver[32]="-",hash[65]="-";int ok=1;
  if(out.effective_verified){
   uint8_t d[32];if(!si_c03_sha256(out.effective,sizeof out.effective,d)){fclose(fp);return 2;}
   hex32(d,hash);snprintf(ver,sizeof ver,"%" PRIu64,version(out.effective));
   if(!out.updated&&memcmp(out.effective,b[0],SI_C03_STATE_BYTES)!=0)ok=0;
   if(out.updated&&(memcmp(out.effective+SI_C03_INDIVIDUAL,b[0]+SI_C03_INDIVIDUAL,288)!=0||out.effective[SI_C03_LOCK]!=1))ok=0;
  }else if(out.updated||!zeros(out.effective,sizeof out.effective))ok=0;
  ok=ok&&!strcmp(result,cols[1])&&!strcmp(effective,cols[2])&&!strcmp(updated,cols[3])&&!strcmp(ver,cols[4])&&!strcmp(hash,cols[5]);
  printf("%s\t%s\t%s\t%s\t%s\t%s\t%s\n",cols[0],result,effective,updated,ver,hash,ok?"PASS":"FAIL");
  passed+=ok;total++;
 }
 fclose(fp);printf("%s: %d/%d vectors passed\n",LANGUAGE,passed,total);return total>0&&passed==total?0:1;
}
