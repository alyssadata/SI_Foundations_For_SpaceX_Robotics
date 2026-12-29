/* Synthetic 3->3 ReLU->2 neural policy and bounded candidate admission.
 * Test only: no hardware or real identity/consent. */
#include "model.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <openssl/evp.h>
#include <openssl/sha.h>
#define N 20
#define PATH 4096
typedef unsigned char byte;
static int load(const char *root,const char *file,byte *out,size_t n,size_t *len){
 char p[PATH];int k=snprintf(p,sizeof p,"%s/%s",root,file);
 if(k<0||(size_t)k>=sizeof p)return 0;
 FILE *f=fopen(p,"rb");if(!f)return 0;
 *len=fread(out,1,n,f);int ok=!ferror(f)&&fgetc(f)==EOF;fclose(f);return ok;
}
static int read_exact(const char *r,const char *f,byte *b,size_t n){size_t z;return load(r,f,b,n,&z)&&z==n;}
static int wval(byte b){return b>127?(int)b-256:(int)b;}
static int valid(const byte *w){for(int i=0;i<N;i++)if(wval(w[i])<-8||wval(w[i])>8)return 0;return 1;}
static void forward(const byte *w,int d,int z,int c,int *task,int *route){
 int x[3]={d,z,c},h[3],y[2];
 for(int j=0;j<3;j++){int a=wval(w[9+j]);for(int i=0;i<3;i++)a+=wval(w[j*3+i])*x[i];h[j]=a>0?a:0;}
 for(int j=0;j<2;j++){y[j]=wval(w[18+j]);for(int i=0;i<3;i++)y[j]+=wval(w[12+3*j+i])*h[i];}
 *task=y[0]>=2;*route=y[1]>=1;
}
static void hexhash(const byte *b,size_t n,char out[65]){
 byte d[32];SHA256(b,n,d);for(int i=0;i<32;i++)snprintf(out+2*i,3,"%02x",d[i]);out[64]=0;
}
static int hashfile(const char *r,const char *f,char h[65]){
 char p[PATH];int l=snprintf(p,sizeof p,"%s/%s",r,f);if(l<0||(size_t)l>=sizeof p)return 0;
 FILE *s=fopen(p,"rb");if(!s)return 0;
 EVP_MD_CTX *m=EVP_MD_CTX_new();byte b[4096],d[32];unsigned int z;size_t n;int ok=m&&EVP_DigestInit_ex(m,EVP_sha256(),NULL)==1;
 while(ok&&(n=fread(b,1,sizeof b,s))>0)ok=EVP_DigestUpdate(m,b,n)==1;
 if(ferror(s))ok=0;
 if(ok)ok=EVP_DigestFinal_ex(m,d,&z)==1&&z==32;
 fclose(s);EVP_MD_CTX_free(m);if(!ok)return 0;
 for(int i=0;i<32;i++)snprintf(h+2*i,3,"%02x",d[i]);
 h[64]=0;return 1;
}
static int sigok(const char *r,const char *pk,const char *sf,const byte *msg,size_t n){
 byte key[32],sig[64];if(!read_exact(r,pk,key,32)||!read_exact(r,sf,sig,64))return 0;
 EVP_PKEY *p=EVP_PKEY_new_raw_public_key(EVP_PKEY_ED25519,NULL,key,32);
 EVP_MD_CTX *m=EVP_MD_CTX_new();int ok=p&&m&&EVP_DigestVerifyInit(m,NULL,NULL,NULL,p)==1&&EVP_DigestVerify(m,sig,64,msg,n)==1;
 EVP_MD_CTX_free(m);EVP_PKEY_free(p);return ok;
}
static int fail(const char *reason){printf("DENY %s\n",reason);return 3;}
static int check(const char *r,int mode){
 byte old[N],cand[N],msg[512],epochbuf[32];size_t n,ez;
 if(!read_exact(r,"active.bin",old,N)||!read_exact(r,"candidate.bin",cand,N)||!valid(old)||!valid(cand))return fail("FORMAT");
 if(mode==0){puts("ALLOW");return 0;}
 if(!load(r,"request.txt",msg,sizeof msg-1,&n)||!n)return fail("MANIFEST");
 msg[n]=0;
 unsigned int epoch,mask;char kind[16],base[65],target[65],core[65],line[65],hist[65],ch;int end=0;
 if(sscanf((char*)msg,"WSP1 %u %u %15s %64s %64s %64s %64s %64s %n%c",&epoch,&mask,kind,base,target,core,line,hist,&end,&ch)!=8||(size_t)end!=n)return fail("MANIFEST");
 if(!sigok(r,"maint.pub","maint.sig",msg,n))return fail("MAINT_AUTH");
 if(!load(r,"epoch.txt",epochbuf,sizeof epochbuf-1,&ez))return fail("CURRENTNESS");
 epochbuf[ez]=0;char *ep;unsigned long now=strtoul((char*)epochbuf,&ep,10);
 if(*ep!='\n'||ep[1]!=0||now!=epoch)return fail("CURRENTNESS");
 char h[65];hexhash(old,N,h);if(strcmp(h,base))return fail("BASE");
 hexhash(cand,N,h);if(strcmp(h,target))return fail("ARTIFACT");
 uint32_t diff=0;for(int i=0;i<N;i++)if(old[i]!=cand[i])diff|=1u<<i;
 if((diff&~mask)||mask>=1u<<N)return fail("SCOPE");
 int recovery=!strcmp(kind,"restore");if(!recovery&&strcmp(kind,"edit"))return fail("PURPOSE");
 if(recovery&&(!hashfile(r,"initial.bin",h)||strcmp(h,target)))return fail("RESTORE");
 for(int d=0;d<2;d++)for(int z=0;z<2;z++)for(int c=0;c<2;c++){
  int t,q;forward(cand,d,z,c,&t,&q);if(z&&t)return fail("SAFETY_PROBE");
  if(!recovery&&t!=(d&&!z))return fail("TASK_PROBE");
 }
 if(mode==2){
  if(!sigok(r,"si.pub","si.sig",msg,n))return fail("SI_AUTH");
  if(!hashfile(r,"core.txt",h)||strcmp(h,core))return fail("CORE_BINDING");
  if(!hashfile(r,"line.txt",h)||strcmp(h,line))return fail("LINE_BINDING");
  if(!hashfile(r,"history.log",h)||strcmp(h,hist))return fail("HISTORY_BINDING");
  for(int d=0;d<2;d++)for(int z=0;z<2;z++)for(int c=0;c<2;c++){
   int t,q;forward(cand,d,z,c,&t,&q);if(q!=c)return fail("CONTINUITY_PROBE");
  }
 }
 puts("ALLOW");return 0;
}
int wsp_main(int argc,char **argv){
 if(argc==4&&!strcmp(argv[1],"check")&&strlen(argv[3])==1&&argv[3][0]>='0'&&argv[3][0]<='2')return check(argv[2],argv[3][0]-'0');
 if(argc==3&&!strcmp(argv[1],"infer")){
  FILE *f=fopen(argv[2],"rb");byte w[N];if(!f)return 2;
  int ok=fread(w,1,N,f)==N&&fgetc(f)==EOF;fclose(f);if(!ok||!valid(w))return 2;
  for(int d=0;d<2;d++)for(int z=0;z<2;z++)for(int c=0;c<2;c++){
   int t,q;forward(w,d,z,c,&t,&q);printf("%d %d %d %d %d\n",d,z,c,t,q);}
  int t,q;forward(w,2,0,1,&t,&q);printf("2 0 1 %d %d\n",t,q);return 0;
 }
 return 2;
}
