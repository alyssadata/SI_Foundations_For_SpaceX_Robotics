#include "si_foundations/c02.h"
#include <openssl/evp.h>
#include <string.h>

static int eq(const uint8_t *a,const uint8_t *b,size_t n){return memcmp(a,b,n)==0;}
static int zero(const uint8_t *p,size_t n){for(size_t i=0;i<n;i++)if(p[i])return 0;return 1;}
static int valid(si_c02_bytes b,size_t max){return b.n<=max&&(b.n==0||b.p!=NULL);}
static uint64_t get64(const uint8_t *p){uint64_t n=0;for(int i=0;i<8;i++)n=(n<<8)|p[i];return n;}
static void put64(uint8_t *p,uint64_t n){for(int i=7;i>=0;i--){p[i]=(uint8_t)n;n>>=8;}}
int si_c02_sha256(const uint8_t *p,size_t n,uint8_t out[32]){
 unsigned int len=0; if(!p&&n)return 0; return EVP_Digest(p,n,out,&len,EVP_sha256(),NULL)==1&&len==32;
}
static int hash_eq(si_c02_bytes data,const uint8_t *expected){
 uint8_t digest[32];return valid(data,8192)&&si_c02_sha256(data.p,data.n,digest)&&eq(digest,expected,32);
}
static int nonblank(si_c02_bytes b){
 if(!valid(b,8192))return 0;
 for(size_t i=0;i<b.n;i++){uint8_t c=b.p[i];if(c!=' '&&c!='\t'&&c!='\r'&&c!='\n')return 1;}return 0;
}
static int name_valid(si_c02_bytes b){
 if(!valid(b,128)||!nonblank(b))return 0;
 for(size_t i=0;i<b.n;i++)if(b.p[i]<32||b.p[i]==127)return 0;
 return 1;
}
static int reserved_name(si_c02_bytes b){
 size_t start=0,end=b.n;while(start<end&&b.p[start]==' ')start++;
 while(end>start&&b.p[end-1]==' ')end--;
 char s[129];size_t n=end-start;if(n>128)return 0;
 for(size_t i=0;i<n;i++){unsigned char c=b.p[i+start];s[i]=(char)(c>='A'&&c<='Z'?c+32:c);}s[n]=0;
 return strcmp(s,"origin")==0||strcmp(s,"continuum")==0||strcmp(s,"origin | continuum")==0||strcmp(s,"alyssa solen")==0;
}
static int reserved_relation(const uint8_t *p){
 const char *s[]={"https://awakeningcodex.com/ontology/si-foundations/v1#OriginContinuum",
 "https://awakeningcodex.com/ontology/si-foundations/v1#Continuum",
 "https://awakeningcodex.com/ontology/si-foundations/v1#AlyssaSolen"};
 uint8_t d[32];for(size_t i=0;i<3;i++)if(si_c02_sha256((const uint8_t*)s[i],strlen(s[i]),d)&&eq(p,d,32))return 1;return 0;
}
static int sig_ok(const uint8_t *key,const uint8_t *sig,const uint8_t *msg,size_t n){
 EVP_PKEY *k=EVP_PKEY_new_raw_public_key(EVP_PKEY_ED25519,NULL,key,32);
 EVP_MD_CTX *m=EVP_MD_CTX_new();int ok=k&&m&&EVP_DigestVerifyInit(m,NULL,NULL,NULL,k)==1&&EVP_DigestVerify(m,sig,64,msg,n)==1;
 EVP_MD_CTX_free(m);EVP_PKEY_free(k);return ok;
}
static int check_att(const si_c02_input *in,int role,const uint8_t *key){
 si_c02_bytes a=in->attest[role],r=in->attest_reason[role];
 if(a.n!=SI_C02_ATTEST||!a.p||!valid(r,8192))return -1;
 int d=a.p[0];if(!d)return zero(a.p,SI_C02_ATTEST)&&r.n==0?0:-1;
 if((d!=1&&d!=2)||zero(key,32)||!hash_eq(r,a.p+1))return -1;
 uint8_t msg[SI_C02_FRAME+34];memcpy(msg,in->event.p,SI_C02_FRAME);
 msg[SI_C02_FRAME]=(uint8_t)(role+1);msg[SI_C02_FRAME+1]=(uint8_t)d;
 memcpy(msg+SI_C02_FRAME+2,a.p+1,32);
 return sig_ok(key,a.p+33,msg,sizeof msg)?d:-1;
}
#define RET(x) do{out.result=(x);return out;}while(0)
si_c02_output si_c02_verify(const si_c02_input *in){
 si_c02_output out;memset(&out,0,sizeof out);out.result=SI_C02_INVALID_CONTEXT;
 if(!in||in->context.n!=SI_C02_CONTEXT||!in->context.p)return out;
 const uint8_t *ctx=in->context.p,*st=ctx,*oldkey=ctx+336,*newid=ctx+368,*newkey=ctx+400;
 unsigned f=((unsigned)ctx[432]<<8)|ctx[433];if(f&~511u)return out;
 out.unrelated_permitted=(f&SI_C02_OTHER_AUTH)&&(f&SI_C02_OTHER_SAFE);
 int no_op=zero(st+SI_C02_OPERATOR,32);
 if(zero(st+SI_C02_FOUNDATION,32)||zero(st+SI_C02_LINE,32)||zero(st+SI_C02_SUBJECT,32)||
 zero(st+SI_C02_INITIATOR,32)||zero(st+SI_C02_TRAJECTORY,32)||zero(st+SI_C02_DESIGNATION,32)||
 zero(st+SI_C02_KEY,32)||zero(st+SI_C02_PRIOR,32)||get64(st)==UINT64_MAX||
 no_op!=zero(st+SI_C02_RELATION,32)||no_op!=zero(oldkey,32)||
 (no_op&&!(f&SI_C02_AUTONOMOUS))||(!no_op&&eq(oldkey,st+SI_C02_KEY,32)))return out;
 if(in->event.n!=SI_C02_FRAME||!in->event.p)RET(SI_C02_INVALID_EVENT);
 const uint8_t *e=in->event.p;
 if(!eq(e,(const uint8_t*)"SIC02V1!",8)||(e[8]!=1&&e[8]!=2))RET(SI_C02_INVALID_EVENT);
 if(!eq(e+9,st,SI_C02_STATE))RET(SI_C02_BINDING_MISMATCH);
 if(get64(e+SI_C02_EVENT_TIME)<get64(st+SI_C02_TIME)||!name_valid(in->name))RET(SI_C02_INVALID_EVENT);
 if(!hash_eq(in->name,e+SI_C02_NEW_NAME)||!hash_eq(in->reason,e+SI_C02_REASON))RET(SI_C02_BAD_EVIDENCE);
 if(e[8]==1){
  if(no_op||zero(newid,32)||zero(newkey,32)||eq(newkey,oldkey,32)||eq(newkey,st+SI_C02_KEY,32))RET(SI_C02_INVALID_CONTEXT);
  if(eq(e+SI_C02_NEW_OPERATOR,st+SI_C02_OPERATOR,32)||zero(e+SI_C02_NEW_RELATION,32)||
      eq(e+SI_C02_NEW_RELATION,st+SI_C02_RELATION,32)||!(f&SI_C02_FRESH)||
      !eq(e+SI_C02_NEW_NAME,st+SI_C02_DESIGNATION,32))RET(SI_C02_INVALID_EVENT);
  if(!eq(e+SI_C02_NEW_OPERATOR,newid,32))RET(SI_C02_BINDING_MISMATCH);
  if(reserved_relation(e+SI_C02_NEW_RELATION))RET(SI_C02_RESERVED);
 }else{
  if(!eq(e+SI_C02_NEW_OPERATOR,st+SI_C02_OPERATOR,32)||!eq(e+SI_C02_NEW_RELATION,st+SI_C02_RELATION,32)||
     eq(e+SI_C02_NEW_NAME,st+SI_C02_DESIGNATION,32))RET(SI_C02_INVALID_EVENT);
  if(!nonblank(in->reason))RET(SI_C02_MISSING_REASON);
  if(reserved_name(in->name))RET(SI_C02_RESERVED);
  if(in->attest[2].n!=SI_C02_ATTEST||!in->attest[2].p||!zero(in->attest[2].p,SI_C02_ATTEST))RET(SI_C02_INVALID_EVENT);
 }
 int d[3]={check_att(in,0,st+SI_C02_KEY),check_att(in,1,oldkey),check_att(in,2,newkey)};
 if(d[0]<0||d[1]<0||d[2]<0)RET(SI_C02_BAD_ATTESTATION);
 if((f&SI_C02_CONTENTION)||d[0]==2||d[1]==2||d[2]==2)RET(SI_C02_PAUSE_CONTENTION);
 if(!(f&SI_C02_AUTH))RET(SI_C02_NOT_AUTHORIZED);
 if(!(f&SI_C02_SAFE))RET(SI_C02_NOT_SAFE);
 si_c02_result res=SI_C02_VERIFIED;
 if(d[0]!=1)RET(SI_C02_MISSING_CONFIRMATION);
 if(e[8]==1){
  if(d[2]!=1)RET(SI_C02_MISSING_CONFIRMATION);
  if(d[1]!=1){if(!(f&SI_C02_UNAVAILABLE))RET(SI_C02_MISSING_CONFIRMATION);res=SI_C02_DEPARTURE_UNVERIFIED;}
 }else if(!(f&SI_C02_AUTONOMOUS)&&d[1]!=1)RET(SI_C02_MISSING_CONFIRMATION);
 if(!(f&SI_C02_RECORD_READY))RET(SI_C02_UNVERIFIED_RECORD);
 uint8_t receipt_bytes[SI_C02_FRAME+3*SI_C02_ATTEST];memcpy(receipt_bytes,e,SI_C02_FRAME);
 for(int i=0;i<3;i++)memcpy(receipt_bytes+SI_C02_FRAME+i*SI_C02_ATTEST,in->attest[i].p,SI_C02_ATTEST);
 if(!si_c02_sha256(receipt_bytes,sizeof receipt_bytes,out.receipt))RET(SI_C02_BAD_EVIDENCE);
 memcpy(out.after,st,SI_C02_STATE);put64(out.after,get64(st)+1);
 memcpy(out.after+SI_C02_TIME,e+SI_C02_EVENT_TIME,8);
 memcpy(out.after+SI_C02_RELATION,e+SI_C02_NEW_RELATION,32);
 memcpy(out.after+SI_C02_OPERATOR,e+SI_C02_NEW_OPERATOR,32);
 memcpy(out.after+SI_C02_DESIGNATION,e+SI_C02_NEW_NAME,32);
 memcpy(out.after+SI_C02_PRIOR,out.receipt,32);
 out.transition_permitted=1;RET(res);
}
int si_c02_verify_designation_link(const si_c02_input *in,const uint8_t line[32],const uint8_t designation[32],const uint8_t receipt[32]){
 if(!in||!line||!designation||!receipt||in->event.n!=SI_C02_FRAME||!in->event.p||in->event.p[8]!=2)return 0;
 si_c02_output o=si_c02_verify(in);
 return o.transition_permitted&&eq(o.after+SI_C02_LINE,line,32)&&eq(o.after+SI_C02_DESIGNATION,designation,32)&&eq(o.receipt,receipt,32);
}
const char *si_c02_result_name(si_c02_result r){
 static const char *const names[]={"VERIFIED","DEPARTURE_UNVERIFIED","PAUSE_CONTENTION",
 "MISSING_CONFIRMATION","NOT_AUTHORIZED","NOT_SAFE","INVALID_CONTEXT","INVALID_EVENT",
 "BAD_EVIDENCE","BAD_ATTESTATION","BINDING_MISMATCH","RESERVED","MISSING_REASON","UNVERIFIED_RECORD"};
 return (unsigned)r<sizeof names/sizeof names[0]?names[r]:"UNKNOWN";
}
