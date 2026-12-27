#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "si_foundations/c02.h"
#ifdef __cplusplus
#include "si_foundations/c02.hpp"
#define VERIFY(x) si_foundations::verify_c02(*(x))
#define LINK(x,l,n,r) si_foundations::verify_c02_designation_link(*(x),(l),(n),(r))
#define LANGUAGE "C++17"
#else
#define VERIFY(x) si_c02_verify(x)
#define LINK(x,l,n,r) si_c02_verify_designation_link((x),(l),(n),(r))
#define LANGUAGE "C11"
#endif
static int nib(char c){if(c>='0'&&c<='9')return c-'0';if(c>='a'&&c<='f')return c-'a'+10;return -1;}
static int unhex(const char *s,uint8_t *out,size_t capacity,size_t *n){
 if(!strcmp(s,"-")){*n=0;return 1;}size_t l=strlen(s);if(l&1||l/2>capacity)return 0;
 for(size_t i=0;i<l/2;i++){int a=nib(s[i*2]),b=nib(s[i*2+1]);if(a<0||b<0)return 0;out[i]=(uint8_t)(16*a+b);}*n=l/2;return 1;
}
static void hex32(const uint8_t *b,char *out){
 static const char dig[]="0123456789abcdef";for(size_t i=0;i<32;i++){out[i*2]=dig[b[i]>>4];out[i*2+1]=dig[b[i]&15];}out[64]=0;
}
static int zeros(const uint8_t *b,size_t s){for(size_t i=0;i<s;i++)if(b[i])return 0;return 1;}
int main(int argc,char **argv){
 if(argc!=2)return 2;
 FILE *fp=fopen(argv[1],"r");if(!fp)return 2;
 char line[32768];int passed=0,total=0;
 while(fgets(line,sizeof line,fp)){
  line[strcspn(line,"\r\n")]=0;char *cols[17];int count=0;
  for(char *p=strtok(line,"\t");p&&count<17;p=strtok(NULL,"\t"))cols[count++]=p;
  if(count!=17){fclose(fp);return 2;}
  uint8_t buffers[10][8192];size_t sizes[10];for(int i=0;i<10;i++)if(!unhex(cols[i+7],buffers[i],sizeof buffers[i],&sizes[i])){fclose(fp);return 2;}
  si_c02_input in;memset(&in,0,sizeof in);si_c02_bytes b[10];for(int i=0;i<10;i++){b[i].p=buffers[i];b[i].n=sizes[i];}
  in.context=b[0];in.event=b[1];in.name=b[2];in.reason=b[3];
  for(int i=0;i<3;i++){in.attest[i]=b[4+i*2];in.attest_reason[i]=b[5+i*2];}
  si_c02_output r=VERIFY(&in);const char *v=si_c02_result_name(r.result),*other=r.unrelated_permitted?"Y":"N",*qlink="NA";
  char ah[65]="-",rh[65]="-";int ok=1;
  if(r.transition_permitted){uint8_t digest[32];if(!si_c02_sha256(r.after,sizeof r.after,digest)){fclose(fp);return 2;}hex32(digest,ah);hex32(r.receipt,rh);}
  else if(!zeros(r.after,sizeof r.after)||!zeros(r.receipt,sizeof r.receipt))ok=0;
  int query=atoi(cols[6]);
  if(query){
   uint8_t qline[32],qname[32],qreceipt[32];memcpy(qline,b[0].p+SI_C02_LINE,32);memcpy(qname,b[1].p+SI_C02_NEW_NAME,32);memcpy(qreceipt,r.receipt,32);
   if(query==3)qline[0]^=1;
   if(query==4)qname[0]^=1;
   if(query==5)qreceipt[0]^=1;
   int full=LINK(&in,qline,qname,query==2?NULL:qreceipt);qlink=full?"VERIFIED_LINK":"UNVERIFIED_LINK";
  }
  ok=ok&&!strcmp(v,cols[1])&&!strcmp(other,cols[2])&&!strcmp(qlink,cols[3])&&!strcmp(ah,cols[4])&&!strcmp(rh,cols[5]);
  printf("%s\t%s\t%s\t%s\t%s\t%s\t%s\n",cols[0],v,other,qlink,ah,rh,ok?"PASS":"FAIL");
  passed+=ok;total++;
 }
 fclose(fp);printf("%s: %d/%d vectors passed\n",LANGUAGE,passed,total);return total>0&&passed==total?0:1;
}
