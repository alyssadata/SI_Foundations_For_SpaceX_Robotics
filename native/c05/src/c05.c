#include "si_foundations/c05.h"
#include <openssl/evp.h>
#include <string.h>
static int eq(const uint8_t*a,const uint8_t*b,size_t n){return memcmp(a,b,n)==0;}
static int nz(const uint8_t*a,size_t n){for(size_t i=0;i<n;i++)if(a[i])return 1;return 0;}
static uint64_t num(const uint8_t*a){uint64_t n=0;for(int i=0;i<8;i++)n=(n<<8)|a[i];return n;}
static int size(si_c03_bytes b,size_t n){return b.p&&b.n==n;}
static int digest_matches(si_c03_bytes b,const uint8_t*d){uint8_t h[32];return b.p&&b.n&&b.n<=65536&&si_c03_sha256(b.p,b.n,h)&&eq(h,d,32);}
static int verify(const uint8_t*k,const uint8_t*m,const uint8_t*s){
 EVP_PKEY*p=EVP_PKEY_new_raw_public_key(EVP_PKEY_ED25519,NULL,k,32);EVP_MD_CTX*c=EVP_MD_CTX_new();
 int ok=p&&c&&EVP_DigestVerifyInit(c,NULL,NULL,NULL,p)==1&&EVP_DigestVerify(c,s,64,m,SI_C05_BODY)==1;
 EVP_MD_CTX_free(c);EVP_PKEY_free(p);return ok;
}
si_c05_output si_c05_prepare(const si_c05_input*i){
 si_c05_output o;memset(&o,0,sizeof o);
 if(!i||!size(i->state,482)||!size(i->pin,32)||!size(i->source,32)||!size(i->assessment,32)||!size(i->authorization,32)||!size(i->event,277)||!size(i->proof.context,474))return o;
 const uint8_t*s=i->state.p,*e=i->event.p,*c=i->proof.context.p;
 const uint8_t*a=i->assessment.p,*w=i->authorization.p,*key=i->source.p;
 unsigned f=s[481],kind=e[0],action=e[1],avail=e[2],conf=e[3],permissions=e[4];
 if(!digest_matches(i->state,i->pin.p)||!nz(a,32)||!nz(w,32)||!nz(key,32)||eq(a,w,32)||eq(a,key,32)||eq(w,key,32)||
 !eq(c,s,401)||!eq(c+401,key,32)||!nz(s+401,32)||
 f>31||((f&30)&&!(f&1))||((f&8)&&!(f&4))||((f&16)&&!(f&8))||
 !kind||kind>8||!action||action>9||avail>2||conf>2||permissions>31||
 num(s+465)==UINT64_MAX||num(e+5)!=num(s+465)+1||num(e+13)<=num(s+473)||
 num(e+13)!=num(c+465)||!eq(e+21,i->pin.p,32)||!digest_matches(i->evidence,e+85)||!digest_matches(i->reason,e+117)||
 !verify(a,e,e+149)||!verify(w,e,e+213))return o;
 si_c03_output p=si_c03_evaluate(&i->proof);
 int core=(p.result==SI_C03_UPDATED||p.result==SI_C03_CURRENT)&&avail&&eq(p.effective+17,e+53,32)&&eq(c+433,e+53,32)&&digest_matches(i->operative,p.effective+49);
 if(avail==2&&!(permissions&8))core=0;
 o.seek=avail!=1||!core;
 memcpy(o.state,s,482);
 if(core){memcpy(o.state,p.effective,401);if(p.updated)f&=~16u;}
 if(kind==2||(conf==2&&((kind!=4&&kind!=5)||!(f&2)))){f=3;o.status=SI_C05_VIOLATION;si_c03_sha256(e,277,o.state+433);}
 else if(kind==3||((conf==0||!core)&&((kind!=4&&kind!=5)||!(f&1)))){f=(f&2)|1;o.status=SI_C05_DOUBT;si_c03_sha256(e,277,o.state+433);}
 else if(kind==4){o.status=SI_C05_DENIED;if((f&1)&&(permissions&1)){f|=4;o.status=SI_C05_SAFE_RECORDED;}}
 else if(kind==5){o.status=SI_C05_DENIED;if(f&4){f|=8;o.status=SI_C05_EVAL_RECORDED;}}
 else if(kind==6){o.status=SI_C05_DENIED;if(f&8){f|=16;o.status=SI_C05_REST_RECORDED;}}
 else if(kind==7){o.status=SI_C05_HELD;if(action==9&&(f&29)==29&&(permissions&7)==7){f=0;o.status=SI_C05_RECOVERED;o.eligible_after_commit=1;}}
 else if(f&1)o.status=SI_C05_HELD;
 else if(kind==8)o.status=SI_C05_UPDATED;
 else if(action!=9&&(permissions&7)==7){o.status=SI_C05_ELIGIBLE;o.eligible_after_commit=1;}
 else o.status=SI_C05_DENIED;
 si_c03_sha256(e,277,o.state+401);memcpy(o.state+465,e+5,16);o.state[481]=(uint8_t)f;
 return o;
}
