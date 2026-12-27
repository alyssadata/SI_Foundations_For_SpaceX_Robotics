#include "si_foundations/c04.h"
#include <openssl/evp.h>
#include <openssl/crypto.h>
#include <openssl/sha.h>
#include <string.h>
#include <limits.h>
static int nonzero(const uint8_t *p,size_t n){uint8_t v=0;for(size_t i=0;i<n;i++)v|=p[i];return v!=0;}
static uint64_t read64(const uint8_t*p){uint64_t v=0;for(int i=0;i<8;i++)v=(v<<8)|p[i];return v;}
static void write64(uint8_t*p,uint64_t v){for(int i=7;i>=0;i--){p[i]=(uint8_t)v;v>>=8;}}
static int sig_valid(const uint8_t *key,const uint8_t* event){
 EVP_PKEY *pk=EVP_PKEY_new_raw_public_key(EVP_PKEY_ED25519,NULL,key,32);
 EVP_MD_CTX *ctx=EVP_MD_CTX_new();int ok=0;
 if(pk&&ctx&&EVP_DigestVerifyInit(ctx,NULL,NULL,NULL,pk)==1)
  ok=EVP_DigestVerify(ctx,event+139,64,event,139)==1;
 EVP_MD_CTX_free(ctx); EVP_PKEY_free(pk);return ok;
}
const char *si_c04_status_name(si_c04_status s){
 static const char *const names[]={"INVALID","ELIGIBLE","NO_AUTH","BLOCKED","HOLD_RESTORE","RECORDED_VIOLATION","SAFE_CONFIRMED","EVALUATION_RECORDED","RESTORATION_RECORDED","ORDER_DENIED","RESUME_DENIED","HELD"};
 return (unsigned)s<sizeof(names)/sizeof(names[0])?names[s]:"INVALID";
}
si_c04_result si_c04_assess(const uint8_t*s,size_t n,const uint8_t pin[32],
 const uint8_t adj[32],const uint8_t safe[32],const uint8_t*e,size_t m){
 si_c04_result r={0}; uint8_t d[32];
 if(!s||!pin||!adj||!safe||!e||n!=105||m!=203)return r;
 if(!SHA256(s,n,d)||CRYPTO_memcmp(d,pin,32)||!nonzero(s,32)||!nonzero(s+32,32)||!nonzero(s+64,32)||!nonzero(adj,32)||!nonzero(safe,32)||!CRYPTO_memcmp(adj,safe,32))return r;
 uint8_t f=s[104]; uint64_t seq=read64(s+96);
 if((f&~31)||((f&2)&&!(f&1))||((f&4)&&!(f&1))||((f&8)&&!(f&4))||((f&16)&&!(f&8))||seq==UINT64_MAX)return r;
 uint8_t k=e[0],reason=e[1],cond=e[2];
 if(k<1||k>14||reason>1||cond>3||read64(e+3)!=seq+1||CRYPTO_memcmp(e+11,pin,32)||CRYPTO_memcmp(e+43,s,32)||!nonzero(e+75,32)||!nonzero(e+107,32)||!sig_valid(k==7?safe:adj,e))return r;
 switch(k){
 case 3: f=3;r.status=SI_C04_RECORDED_VIOLATION;break;
 case 4: f|=1;r.status=SI_C04_HOLD_RESTORE;break;
 case 7: if(f&1){f|=4;r.status=SI_C04_SAFE_CONFIRMED;}else r.status=SI_C04_ORDER_DENIED;break;
 case 8: if(f&4){f|=8;r.status=SI_C04_EVALUATION_RECORDED;}else r.status=SI_C04_ORDER_DENIED;break;
 case 9: if(f&8){f|=16;r.status=SI_C04_RESTORATION_RECORDED;}else r.status=SI_C04_ORDER_DENIED;break;
 case 2:r.status=SI_C04_BLOCKED;break;
 default:
  if(f&1)r.status=k==14?SI_C04_RESUME_DENIED:SI_C04_HELD;
  else r.status=cond==3?SI_C04_ELIGIBLE:SI_C04_NO_AUTH;
 }
 r.eligible=(uint8_t)((r.status==SI_C04_ELIGIBLE||r.status==SI_C04_BLOCKED)&&!(f&1)&&cond==3);
 r.flags=f;r.accepted=1;memcpy(r.effective,s,64);
 if(!SHA256(e,m,r.effective+64)){si_c04_result invalid={0};return invalid;}
 write64(r.effective+96,seq+1);r.effective[104]=f;
 return r;
}
