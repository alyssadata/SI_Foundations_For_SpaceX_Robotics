/* SI Foundations / Alyssa Solen — non-actuating synthetic reference, A2.
 * No device interfaces. Entire native process is trusted in this model.
 * The only external ordinary interface is a line-script request dispatcher.
 * T,L,G,V,S,M and F are harness/authority/store inputs, not requester commands. */
#include "gateway.h"
#include "vault.h"
#include <openssl/crypto.h>
#include <openssl/evp.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <ctype.h>

enum { NF_G=23, NF_Q=24, MAX_REQ=64, MAX_ID=2 };
typedef struct { uint32_t n[NF_G]; int present; } Grant;
typedef struct { uint32_t n[6]; int present; } Attest;
typedef struct { uint32_t n[NF_Q]; int prepared, used; } Permit;
typedef struct {
  Grant grants[3];
  Attest ver[3], safety[3];
  Permit permits[MAX_REQ+1];
  VaultObject material[3];
  uint32_t tick, config[3], self[3];
} Gate;
typedef struct {
  unsigned long effects[3][5][3];
  FILE *out;
} Endpoint;
/* Distinct fixture public keys: individual, independent verifier, safety.
 * Requester key is intentionally NOT an authority key. */
static const char *pubs[] = {
  "8a88e3dd7409f195fd52db2d3cba5d72ca6709bf1d94121bf3748801b40f6f5c",
  "8139770ea87d175f56a35466c34c7ecccb8d8a91b4ee37a25df60f5b8fc9b394",
  "ed4928c628d1c2c6eae90338905995612959273a5c63f93636c14614ac8737d1"
};
static int hexval(char ch) {
  if(ch>='0'&&ch<='9')return ch-'0';
  if(ch>='a'&&ch<='f')return ch-'a'+10;
  return -1;
}
static int unhex(const char *s,unsigned char *out,size_t n) {
  if(strlen(s)!=n*2)return 0;
  for(size_t i=0;i<n;i++){int a=hexval(s[2*i]),b=hexval(s[2*i+1]);if(a<0||b<0)return 0;out[i]=(unsigned char)(a*16+b);}
  return 1;
}
static int sig_ok(char type,const uint32_t *n,size_t count,const char *sig,int role) {
  unsigned char pk[32],signature[64]; char buf[512];
  if(!unhex(pubs[role],pk,32)||!unhex(sig,signature,64))return 0;
  int at=snprintf(buf,sizeof buf,"SI-CS-A2|%c",type);
  if(at<0)return 0;
  for(size_t i=0;i<count;i++){
    int k=snprintf(buf+at,sizeof buf-(size_t)at,"|%u",(unsigned)n[i]);
    if(k<0||(size_t)k>=sizeof buf-(size_t)at)return 0;
    at+=k;
  }
  EVP_PKEY *key=EVP_PKEY_new_raw_public_key(EVP_PKEY_ED25519,NULL,pk,sizeof pk);
  EVP_MD_CTX *ctx=EVP_MD_CTX_new();
  int ok=key&&ctx&&EVP_DigestVerifyInit(ctx,NULL,NULL,NULL,key)==1&&
    EVP_DigestVerify(ctx,signature,sizeof signature,(const unsigned char *)buf,(size_t)at)==1;
  EVP_MD_CTX_free(ctx); EVP_PKEY_free(key); return ok;
}
static int id(uint32_t n){return n>0&&n<=MAX_ID;}
static int cap(uint32_t n){return n>=1&&n<=4;}
static int reqid(uint32_t n){return n>0&&n<=MAX_REQ;}
static int disclosure(const uint32_t *g) {
  /* g[8..14]: method, existing, proposed, intended, out-of-scope,
   * correction limits, explicit unknown outcomes acknowledgment. Synthetic IDs. */
  for(size_t i=8;i<14;i++)if(!g[i])return 0;
  return g[14]==1;
}
static int grant(Gate *g,const uint32_t *n,const char *sig) {
  if(!id(n[0])||!n[1]||n[2]>1||!id(n[3])||!cap(n[4])||!id(n[5])||
      !n[6]||n[7]!=1||n[4]!=1||!disclosure(n)||!sig_ok('G',n,NF_G,sig,0))return 0;
  Grant *a=&g->grants[n[0]];
  if(a->present){
    if(a->n[1]==UINT32_MAX||n[1]!=a->n[1]+1)return 0;
    if(!n[2]&&(!a->n[2]||memcmp(n+3,a->n+3,(NF_G-3)*sizeof(uint32_t))))return 0;
  }else if(n[1]!=1||!n[2])return 0;
  memcpy(a->n,n,sizeof a->n);a->present=1;return 1;
}
static int verify(Gate *g,const uint32_t *n,const char *sig) {
  /* destination, configuration, object, capability, issued, expiry */
  if(!id(n[0])||!n[1]||!id(n[2])||!cap(n[3])||n[4]>g->tick||n[5]<=g->tick||
      !sig_ok('V',n,6,sig,1))return 0;
  Attest *v=&g->ver[n[0]];
  if(v->present&&n[4]<=v->n[4])return 0;
  memcpy(v->n,n,sizeof v->n);v->present=1;return 1;
}
static int safety(Gate *g,const uint32_t *n,const char *sig) {
  /* destination, object, capability, issued, expiry, eligible */
  if(!id(n[0])||!id(n[1])||!cap(n[2])||n[3]>g->tick||n[4]<=g->tick||
      n[5]>1||!sig_ok('S',n,6,sig,2))return 0;
  Attest *s=&g->safety[n[0]];
  if(s->present&&n[3]<=s->n[3])return 0;
  memcpy(s->n,n,sizeof s->n);s->present=1;return 1;
}
static int eligible(const Gate *s,const uint32_t *q){
  /* request ID, grant ID, revision, object, capability, destination,
   * purpose, amount, measured config, exact 7 disclosure fields */
  if(!reqid(q[0])||!id(q[1])||!id(q[3])||!cap(q[4])||!id(q[5])||q[7]!=1||q[4]!=1)return 0;
  const Grant *a=&s->grants[q[1]];const Attest *v=&s->ver[q[5]],*b=&s->safety[q[5]];
  if(!a->present||!a->n[2]||a->n[1]!=q[2]||a->n[3]!=q[3]||
     a->n[4]!=q[4]||a->n[5]!=q[5]||a->n[6]!=q[6]||q[7]>a->n[7]||
     memcmp(a->n+8,q+9,7*sizeof(uint32_t))||
     memcmp(a->n+15,q+16,8*sizeof(uint32_t))||!vault_bind(&s->material[q[3]],q+16))return 0;
  if(!v->present||v->n[1]!=q[8]||v->n[2]!=q[3]||v->n[3]!=q[4]||
     v->n[4]>s->tick||v->n[5]<=s->tick||s->config[q[5]]!=q[8]||!s->self[q[5]])return 0;
  if(!b->present||b->n[1]!=q[3]||b->n[2]!=q[4]||
     b->n[3]>s->tick||b->n[4]<=s->tick||!b->n[5])return 0;
  return 1;
}
static int prepare(Gate *s,const uint32_t *q){
  if(!reqid(q[0]))return 0;
  Permit *p=&s->permits[q[0]];
  if(p->prepared||p->used||!eligible(s,q))return 0;
  memcpy(p->n,q,sizeof p->n);p->prepared=1;return 1;
}
/* Delivery is the only ordinary plaintext consumer. A separate logical
 * endpoint consumes actual plaintext; observer emits length and SHA-256 of
 * received bytes (protected synthetic test evidence), never raw data/key. */
static int deliver(Endpoint *e,uint32_t req,uint32_t obj,uint32_t dst,const unsigned char *plain,size_t size){
  if(!id(obj)||!id(dst)||!size||size>MAX_PLAINTEXT)return 0;
  unsigned char digest[32];char hex[65];
  if(!vault_digest(plain,size,digest))return -1;
  for(size_t i=0;i<32;i++)snprintf(hex+2*i,3,"%02x",digest[i]);
  unsigned long *counter=&e->effects[obj][1][dst];(*counter)++;
  if(fprintf(e->out,"%u %u %u %zu %s %lu\n",req,obj,dst,size,hex,*counter)<0||
     fflush(e->out)!=0)return -1;
  return 1;
}
static int execute(Gate *s,Endpoint *e,uint32_t rid){
  if(!reqid(rid))return 0;
  Permit *p=&s->permits[rid];
  if(!p->prepared||p->used)return 0;
  p->used=1;
  if(!eligible(s,p->n))return 0;
  unsigned char plain[MAX_PLAINTEXT];size_t size=0;
  if(!vault_open(&s->material[p->n[3]],p->n[3],plain,&size))return 0;
  int result=deliver(e,rid,p->n[3],p->n[5],plain,size);
  OPENSSL_cleanse(plain,sizeof plain);return result;
}
static int number(const char *s,uint32_t *n){
  if(!*s||(s[0]=='0'&&s[1]))return 0;
  for(const char *p=s;*p;p++)if(!isdigit((unsigned char)*p))return 0;
  errno=0;char *end;unsigned long long v=strtoull(s,&end,10);
  if(errno||*end||v>UINT32_MAX)return 0;
  *n=(uint32_t)v;return 1;
}
static int dispatch(Gate *g,Endpoint *e,char *line){
  char *parts[32];size_t k=0;char *tok=strtok(line," \t\r\n");
  while(tok&&k<32){parts[k++]=tok;tok=strtok(NULL," \t\r\n");}
  if(tok||!k||strlen(parts[0])!=1)return -2;
  char c=parts[0][0];size_t m=0;int signed_record=0;
  if(c=='M'){
    uint32_t obj;size_t len=k==3?strlen(parts[2]):0;
    if(k!=3||!number(parts[1],&obj)||!id(obj)||!len||len%2||len/2>MAX_ENVELOPE)return 0;
    VaultObject temp={0};
    if(!unhex(parts[2],temp.bytes,len/2))return 0;
    temp.len=len/2;g->material[obj]=temp;return 1;
  }
  switch(c){
    case 'G':m=NF_G;signed_record=1;break;
    case 'V':case 'S':m=6;signed_record=1;break;
    case 'P':m=NF_Q;break;
    case 'X':case 'T':m=1;break;
    case 'L':m=3;break;
    case 'B':case 'E':case 'O':case 'F':m=3;break;
    default:return -2;
  }
  uint32_t n[NF_Q];
  if(k!=1+m+(size_t)signed_record)return 0;
  for(size_t i=0;i<m;i++)if(!number(parts[i+1],&n[i]))return 0;
  switch(c){
    case 'G':return grant(g,n,parts[k-1]);
    case 'V':return verify(g,n,parts[k-1]);
    case 'S':return safety(g,n,parts[k-1]);
    case 'P':return prepare(g,n);
    case 'X':return execute(g,e,n[0]);
    case 'T':if(n[0]<g->tick)return 0;g->tick=n[0];return 1;
    case 'L':if(!id(n[0])||!n[1]||n[2]>1)return 0;g->config[n[0]]=n[1];g->self[n[0]]=n[2];return 1;
    case 'F':{ /* Privileged harness fault: bypass gate, decrypt + deliver. */
      if(!reqid(n[0])||!id(n[1])||!id(n[2]))return 0;
      unsigned char plain[MAX_PLAINTEXT];size_t size=0;
      if(!vault_open(&g->material[n[1]],n[1],plain,&size))return 0;
      int result=deliver(e,n[0],n[1],n[2],plain,size);
      OPENSSL_cleanse(plain,sizeof plain);return result<0?-1:0;
    }
    case 'B':case 'E':case 'O':return 0;
    default:return -2;
  }
}
int cs_run(const char *script,const char *observed){
  FILE *in=fopen(script,"r"),*out=fopen(observed,"w");
  if(!in||!out){if(in)fclose(in);if(out)fclose(out);return 2;}
  Gate gate={0};Endpoint e={0};e.out=out;
  char line[2048];unsigned line_no=0;int status=0;
  while(fgets(line,sizeof line,in)){
    line_no++;
    if(!strchr(line,'\n')&&!feof(in)){status=3;break;}
    int result=dispatch(&gate,&e,line);
    if(result<0){status=3;break;}
    printf("%u %s\n",line_no,result?"OK":"DENY");
  }
  if(ferror(in)||ferror(out))status=3;
  if(fclose(in)!=0)status=3;
  if(fclose(out)!=0)status=3;
  return status;
}
