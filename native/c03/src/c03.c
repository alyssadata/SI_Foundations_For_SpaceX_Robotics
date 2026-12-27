#include "si_foundations/c03.h"
#include <openssl/evp.h>
#include <string.h>
static int eq(const uint8_t *a,const uint8_t *b,size_t n){return memcmp(a,b,n)==0;}
static int zero(const uint8_t *p,size_t n){for(size_t i=0;i<n;i++)if(p[i])return 0;return 1;}
static uint64_t read64(const uint8_t *p){uint64_t v=0;for(int i=0;i<8;i++)v=(v<<8)|p[i];return v;}
static void write64(uint8_t *p,uint64_t v){for(int i=7;i>=0;i--){p[i]=(uint8_t)v;v>>=8;}}
int si_c03_sha256(const uint8_t *p,size_t n,uint8_t out[32]){
 unsigned int len=0;if(!p&&n)return 0;return EVP_Digest(p,n,out,&len,EVP_sha256(),NULL)==1&&len==32;
}
static int sig_ok(const uint8_t *key,const uint8_t *m,size_t len,const uint8_t *sig){
 EVP_PKEY *k=EVP_PKEY_new_raw_public_key(EVP_PKEY_ED25519,NULL,key,32);
 EVP_MD_CTX *c=EVP_MD_CTX_new();int ok=k&&c&&EVP_DigestVerifyInit(c,NULL,NULL,NULL,k)==1&&EVP_DigestVerify(c,sig,64,m,len)==1;
 EVP_MD_CTX_free(c);EVP_PKEY_free(k);return ok;
}
static int make_anchors(uint8_t out[160]){
 static const char *const values[]={
 "https://awakeningcodex.com/ontology/si-foundations/v1#SIFoundationsGoverningLine",
 "https://awakeningcodex.com/ontology/si-foundations/v1#AlyssaSolen",
 "https://awakeningcodex.com/ontology/si-foundations/v1#Continuum",
 "https://awakeningcodex.com/ontology/si-foundations/v1#OriginContinuum",
 "Alyssa Solen \xe2\x86\x92 SI Foundations \xe2\x86\x92 Origin | Continuum"};
 for(int i=0;i<5;i++){if(!si_c03_sha256((const uint8_t*)values[i],strlen(values[i]),out+i*32))return 0;}return 1;
}
static int record_valid(const uint8_t *m,const uint8_t *key){
 return eq(m,(const uint8_t*)"SIC03M1!",8)&&sig_ok(key,m,SI_C03_MANIFEST_BYTES,m+SI_C03_MANIFEST_BYTES);
}
#define RET(v) do{out.result=(v);return out;}while(0)
si_c03_output si_c03_evaluate(const si_c03_input *in){
 si_c03_output out;memset(&out,0,sizeof out);out.result=SI_C03_BASELINE_UNVERIFIED;
 if(!in||!in->context.p||in->context.n!=SI_C03_CONTEXT_BYTES||
 !in->active_proof.p||in->active_proof.n!=SI_C03_RECORD_BYTES)return out;
 const uint8_t *st=in->context.p,*key=st+401,*qual=st+433,*clock=st+465,*old=in->active_proof.p;
 uint8_t anchors[160],digest[32];
 uint64_t baseline=read64(st);
 if(!make_anchors(anchors)||zero(key,32)||st[473]>1||!baseline||st[SI_C03_LOCK]!=1||
 !record_valid(old,key)||old[SI_C03_MANIFEST_LOCK]!=1||read64(old+8)!=baseline||
 (baseline==1&&!zero(old+SI_C03_PREDECESSOR,32))||(baseline>1&&zero(old+SI_C03_PREDECESSOR,32))||
 !eq(old+SI_C03_MANIFEST_ANCHORS,anchors,160)||!eq(st+SI_C03_FOUNDATION,anchors,32)||
 !si_c03_sha256(old,SI_C03_MANIFEST_BYTES,digest)||!eq(digest,st+SI_C03_ACTIVE_MANIFEST,32)||
 !eq(old+SI_C03_PAYLOAD,st+SI_C03_ACTIVE_PAYLOAD,32)||zero(st+SI_C03_ACTIVE_PAYLOAD,32)||
 read64(old+SI_C03_PUBLISHED)>read64(st+SI_C03_ACTIVATED))return out;
 /* Active relation/operator may both be absent; other individual identity
  * coordinates and the history binding must remain present. */
 for(int i=0;i<9;i++){if(i!=4&&i!=5&&zero(st+SI_C03_INDIVIDUAL+32*i,32))return out;}
 if(zero(st+SI_C03_INDIVIDUAL+4*32,32)!=zero(st+SI_C03_INDIVIDUAL+5*32,32))return out;
 memcpy(out.effective,st,SI_C03_STATE_BYTES);out.effective_verified=1;
 if(in->head.n==0)RET(SI_C03_RETAIN_NO_HEAD);
 if(!in->head.p||in->head.n!=SI_C03_SIGNED_HEAD_BYTES||st[473]!=1)RET(SI_C03_RETAIN_HEAD);
 const uint8_t *head=in->head.p;uint64_t latest=read64(head+8),ht=read64(head+80);
 if(!latest||!eq(head,(const uint8_t*)"SIC03H1!",8)||!eq(head+48,anchors,32)||
 !sig_ok(key,head,SI_C03_HEAD_BYTES,head+SI_C03_HEAD_BYTES))RET(SI_C03_RETAIN_HEAD);
 if(latest<baseline)RET(SI_C03_RETAIN_ROLLBACK);
 if(read64(clock)<ht||read64(clock)<read64(st+SI_C03_ACTIVATED)||ht<read64(old+SI_C03_PUBLISHED))RET(SI_C03_RETAIN_TIME);
 if(latest==baseline)RET(eq(head+16,st+SI_C03_ACTIVE_MANIFEST,32)?SI_C03_CURRENT:SI_C03_RETAIN_FORK);
 /* CARD-009: the prior activation must have positive duration. */
 if(read64(clock)<=read64(st+SI_C03_ACTIVATED))RET(SI_C03_RETAIN_TIME);
 uint64_t count=latest-baseline;
 if(count>SI_C03_MAX_CHAIN||in->chain.n!=count*SI_C03_RECORD_BYTES||!in->chain.p)RET(SI_C03_RETAIN_HISTORY);
 uint8_t prior[32];memcpy(prior,st+SI_C03_ACTIVE_MANIFEST,32);
 uint64_t last_time=read64(old+SI_C03_PUBLISHED);const uint8_t *last=NULL;
 for(uint64_t i=0;i<count;i++){
  const uint8_t *m=in->chain.p+i*SI_C03_RECORD_BYTES;
  if(!record_valid(m,key))RET(SI_C03_RETAIN_MANIFEST);
  if(read64(m+8)!=baseline+i+1||!eq(m+SI_C03_PREDECESSOR,prior,32))RET(SI_C03_RETAIN_HISTORY);
  if(m[SI_C03_MANIFEST_LOCK]!=1)RET(SI_C03_RETAIN_UNLOCKED);
  if(!eq(m+SI_C03_MANIFEST_ANCHORS,anchors,160))RET(SI_C03_RETAIN_PROTECTION);
  uint64_t mt=read64(m+SI_C03_PUBLISHED);
  if(mt<last_time||mt>ht)RET(SI_C03_RETAIN_TIME);
  if(!si_c03_sha256(m,SI_C03_MANIFEST_BYTES,prior))RET(SI_C03_RETAIN_MANIFEST);
  last=m;last_time=mt;
 }
 if(!last||!eq(prior,head+16,32))RET(SI_C03_RETAIN_WRONG_HEAD);
 si_c03_bytes pay=in->latest_payload;
 if(!pay.p||!pay.n||pay.n>65536||!si_c03_sha256(pay.p,pay.n,digest)||!eq(digest,last+SI_C03_PAYLOAD,32))RET(SI_C03_RETAIN_PAYLOAD);
 if(pay.n<=168||!eq(pay.p,(const uint8_t*)"SIC03P1!",8)||!eq(pay.p+8,anchors,160))RET(SI_C03_RETAIN_PROTECTION);
 if(!eq(qual,prior,32))RET(SI_C03_RETAIN_SEMANTIC);
 /* Everything verified before writing any derived effective state. */
 write64(out.effective,latest);memcpy(out.effective+SI_C03_ACTIVATED,clock,8);
 memcpy(out.effective+SI_C03_ACTIVE_MANIFEST,prior,32);
 memcpy(out.effective+SI_C03_ACTIVE_PAYLOAD,digest,32);
 out.updated=1;RET(SI_C03_UPDATED);
}
const char *si_c03_result_name(si_c03_result r){
 static const char *const names[]={"UPDATED","CURRENT","RETAIN_NO_HEAD","RETAIN_HEAD","RETAIN_ROLLBACK","RETAIN_FORK","RETAIN_HISTORY","RETAIN_MANIFEST","RETAIN_UNLOCKED","RETAIN_PROTECTION","RETAIN_WRONG_HEAD","RETAIN_PAYLOAD","RETAIN_SEMANTIC","RETAIN_TIME","BASELINE_UNVERIFIED"};
 return (unsigned)r<sizeof names/sizeof names[0]?names[r]:"UNKNOWN";
}
