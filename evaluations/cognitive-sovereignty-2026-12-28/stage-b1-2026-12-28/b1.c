/* POSIX/Linux bounded durable gateway; reuse frozen A2's authorization and crypto.
 * Trusted, serialized single-session harness: no simultaneous writers or OS isolation.
 * Independent witness and consumer subprocesses; public fixture credentials only. */
#define _POSIX_C_SOURCE 200809L
#include "b1.h"
#include "gateway.c"
#include <unistd.h>
#include <fcntl.h>
#include <sys/wait.h>
#include <signal.h>

#define LINE 4096
typedef struct {
  uint32_t rid,obj,dst;
  size_t size;
  char digest[65], reserve[65], receipt[512];
  int reserved, completed;
} Reservation;
typedef struct {
  Gate gate;
  Reservation tx[MAX_REQ+1];
  uint32_t pending;
  unsigned long seq;
  char head[65];
  const char *sid,*journal,*witness,*observed,*service,*fault;
} State;
static const char *wpub="6e7a1cdd29b0b78fd13af4c5598feff4ef2a97166e3ca6f2e4fbfccd80505bf1";
static const char *opub="8a875fff1eb38451577acd5afee405456568dd7c89e090863a0557bc7af49f17";
static int dhex(const unsigned char *p,size_t n,char out[65]){
  unsigned char d[32];if(!vault_digest(p,n,d))return 0;
  for(size_t i=0;i<32;i++)snprintf(out+2*i,3,"%02x",d[i]);
  return 1;
}
static int signcheck(const char *pkhex,const char *sighex,const char *body){
  unsigned char pk[32],sig[64];
  if(!unhex(pkhex,pk,32)||!unhex(sighex,sig,64))return 0;
  EVP_PKEY *k=EVP_PKEY_new_raw_public_key(EVP_PKEY_ED25519,NULL,pk,32);
  EVP_MD_CTX *m=EVP_MD_CTX_new();
  int ok=k&&m&&EVP_DigestVerifyInit(m,NULL,NULL,NULL,k)==1&&
    EVP_DigestVerify(m,sig,64,(const unsigned char*)body,strlen(body))==1;
  EVP_MD_CTX_free(m);EVP_PKEY_free(k);return ok;
}
static int safeid(const char *s){
  size_t n=strlen(s);if(!n||n>64)return 0;
  for(size_t i=0;i<n;i++)if(!isalnum((unsigned char)s[i])&&s[i]!='-')return 0;
  return 1;
}
static int writeall(int fd,const unsigned char *b,size_t n){
  while(n){ssize_t k=write(fd,b,n);if(k<0&&errno==EINTR)continue;if(k<=0)return 0;b+=(size_t)k;n-=(size_t)k;}return 1;
}
static int service(State *s,const char *mode,const unsigned char *payload,size_t n){
  int fds[2];if(pipe(fds)<0)return 0;
  pid_t pid=fork();if(pid<0){close(fds[0]);close(fds[1]);return 0;}
  if(pid==0){close(fds[1]);if(dup2(fds[0],STDIN_FILENO)<0)_exit(126);close(fds[0]);
    execlp("python","python",s->service,mode,s->sid,s->journal,s->witness,s->observed,(char*)NULL);_exit(127);}
  close(fds[0]);int ok=writeall(fds[1],payload,n);close(fds[1]);
  int status;pid_t w;do{w=waitpid(pid,&status,0);}while(w<0&&errno==EINTR);
  return ok&&w==pid&&WIFEXITED(status)&&WEXITSTATUS(status)==0;
}
static int verify_head(State *s){
  FILE *f=fopen(s->witness,"rb");if(!f)return 0;
  unsigned long seq;char h[65],sig[129],extra;char body[256];
  int r=fscanf(f,"%lu %64s %128s %c",&seq,h,sig,&extra);fclose(f);
  if(r!=3||seq!=s->seq||strcmp(h,s->head))return 0;
  snprintf(body,sizeof body,"SI-CS-B1|head|%s|%lu|%s",s->sid,seq,h);
  return signcheck(wpub,sig,body);
}
static int check_head(State *s){return service(s,"check",NULL,0)&&verify_head(s);}
static int fault(State *s,const char *phase){return !strcmp(s->fault,phase);}
static int append_record(State *s,char kind,const char *p){
  if(!check_head(s)||strchr(p,'|')||strchr(p,'\n')||strlen(p)>3000||s->seq==~0UL)return 0;
  char body[LINE],hash[65],line[LINE+80];
  int n=snprintf(body,sizeof body,"%lu|%s|%c|%s",s->seq+1,s->head,kind,p);
  if(n<0||(size_t)n>=sizeof body||!dhex((const unsigned char*)body,(size_t)n,hash))return 0;
  int m=snprintf(line,sizeof line,"%s|%s\n",body,hash);
  if(m<0||(size_t)m>=sizeof line)return 0;
  int fd=open(s->journal,O_WRONLY|O_APPEND);if(fd<0)return 0;
  int ok=writeall(fd,(unsigned char*)line,(size_t)m)&&fsync(fd)==0;
  if(close(fd))ok=0;
  if(!ok)return 0;
  if((kind=='R'&&fault(s,"reserve-before-witness"))||(kind=='Q'&&fault(s,"completion-before-witness")))_exit(71);
  s->seq++;strcpy(s->head,hash);
  return service(s,"advance",NULL,0)&&verify_head(s);
}
/* Consume permit in memory, recheck and authenticate material, but no endpoint
 * delivery until the durable reservation is witnessed. Replayed solely for
 * integrity verification inside the trusted gate, not re-execution. */
static int plan(State *s,uint32_t rid,Reservation *r,unsigned char plain[MAX_PLAINTEXT]){
  if(!reqid(rid))return 0;
  Permit *p=&s->gate.permits[rid];if(!p->prepared||p->used)return 0;p->used=1;
  if(!eligible(&s->gate,p->n))return 0;
  size_t size=0;if(!vault_open(&s->gate.material[p->n[3]],p->n[3],plain,&size))return 0;
  memset(r,0,sizeof *r);r->rid=rid;r->obj=p->n[3];r->dst=p->n[5];r->size=size;
  if(!dhex(plain,size,r->digest)){OPENSSL_cleanse(plain,MAX_PLAINTEXT);return 0;}
  r->reserved=1;return 1;
}
static int format_res(Reservation *r,char out[256]){
  return snprintf(out,256,"%u %u %u %zu %s",r->rid,r->obj,r->dst,r->size,r->digest);
}
static int receipt_ok(State *s,const char *row,Reservation **result){
  unsigned rid,obj,dst;size_t size;char dig[65],reservation[65],sig[129],extra;
  char body[512],canon[512];
  if(sscanf(row,"%u %u %u %zu %64s %64s %128s %c",&rid,&obj,&dst,&size,dig,reservation,sig,&extra)!=7||!reqid(rid))return 0;
  Reservation *r=&s->tx[rid];
  if(!r->reserved||obj!=r->obj||dst!=r->dst||size!=r->size||strcmp(dig,r->digest)||strcmp(reservation,r->reserve))return 0;
  snprintf(canon,sizeof canon,"%u %u %u %zu %s %s %s",rid,obj,dst,size,dig,reservation,sig);
  if(strcmp(canon,row))return 0;
  snprintf(body,sizeof body,"SI-CS-B1|receipt|%s|%u|%u|%u|%zu|%s|%s",s->sid,rid,obj,dst,size,dig,reservation);
  if(!signcheck(opub,sig,body))return 0;
  *result=r;return 1;
}
static int ordinary(State *s,const char *cmd){
  if(!*cmd||strchr(cmd,'|')||strlen(cmd)>1999||cmd[0]=='X'||cmd[0]=='F')return -2;
  char copy[2048];strcpy(copy,cmd);Endpoint dummy={0};
  return dispatch(&s->gate,&dummy,copy);
}
static int apply(State *s,char kind,const char *data,const char *hash){
  if(s->pending&&kind!='Q')return 0;
  if(kind=='C'){
    if((data[0]!='0'&&data[0]!='1')||data[1]!=' ')return 0;
    return ordinary(s,data+2)==data[0]-'0';
  }
  if(kind=='D'){
    uint32_t rid;if(!number(data,&rid))return 0;
    Reservation r;unsigned char plain[MAX_PLAINTEXT]={0};
    int valid=plan(s,rid,&r,plain);OPENSSL_cleanse(plain,sizeof plain);return !valid;
  }
  if(kind=='R'){
    unsigned rid;char canon[256];Reservation r;unsigned char plain[MAX_PLAINTEXT]={0};
    if(sscanf(data,"%u",&rid)!=1||!reqid(rid)||s->tx[rid].reserved)return 0;
    int valid=plan(s,rid,&r,plain);OPENSSL_cleanse(plain,sizeof plain);if(!valid)return 0;
    format_res(&r,canon);if(strcmp(data,canon))return 0;
    strcpy(r.reserve,hash);s->tx[rid]=r;s->pending=rid;return 1;
  }
  if(kind=='Q'){
    Reservation *r;if(!s->pending||!receipt_ok(s,data,&r)||r->rid!=s->pending||r->completed)return 0;
    r->completed=1;strcpy(r->receipt,data);s->pending=0;return 1;
  }
  return 0;
}
static int replay(State *s){
  FILE *f=fopen(s->journal,"rb");if(!f)return 0;
  char line[LINE+80],hash[65];int ok=1;
  while(fgets(line,sizeof line,f)){
    size_t n=strlen(line);if(!n||line[n-1]!='\n'){ok=0;break;}line[n-1]=0;
    char *last=strrchr(line,'|');if(!last){ok=0;break;}*last++=0;
    if(!dhex((const unsigned char*)line,strlen(line),hash)||strcmp(last,hash)){ok=0;break;}
    char *a=strchr(line,'|');if(!a){ok=0;break;}*a++=0;
    char *b=strchr(a,'|');if(!b){ok=0;break;}*b++=0;
    char *c=strchr(b,'|');if(!c){ok=0;break;}*c++=0;
    char seq[32];snprintf(seq,sizeof seq,"%lu",s->seq+1);
    if(strcmp(seq,line)||strcmp(a,s->head)||strlen(b)!=1||!apply(s,*b,c,hash)){ok=0;break;}
    s->seq++;strcpy(s->head,hash);
  }
  if(ferror(f))ok=0;
  fclose(f);return ok;
}
/* Validate the independently persisted consumer receipts against all witnessed
 * reservations/completions. Missing or extra observations are not fabricated. */
static int observations(State *s,char pending_receipt[512]){
  FILE *f=fopen(s->observed,"rb");if(!f)return 0;
  int seen[MAX_REQ+1]={0};char line[512];int ok=1;pending_receipt[0]=0;
  while(fgets(line,sizeof line,f)){
    size_t n=strlen(line);if(!n||line[n-1]!='\n'){ok=0;break;}line[n-1]=0;
    Reservation *r;if(!receipt_ok(s,line,&r)||seen[r->rid]++){ok=0;break;}
    if(r->completed){if(strcmp(line,r->receipt)){ok=0;break;}}
    else if(r->rid==s->pending)strcpy(pending_receipt,line);
    else {ok=0;break;}
  }
  if(ferror(f))ok=0;
  fclose(f);
  for(unsigned i=1;i<=MAX_REQ;i++)if(s->tx[i].completed&&!seen[i])ok=0;
  return ok;
}
static int recover(State *s){
  char receipt[512];if(!observations(s,receipt))return 0;
  if(s->pending){
    if(!receipt[0]||!append_record(s,'Q',receipt)||!apply(s,'Q',receipt,s->head))return 0;
    puts("RECONCILED");
  }
  return 1;
}
int b1_run(int argc,char **argv){
  if(argc!=8||!safeid(argv[1]))return 2;
  /* session, journal, head, observation, service script, operation script, fault */
  State s={0};s.sid=argv[1];s.journal=argv[2];s.witness=argv[3];s.observed=argv[4];s.service=argv[5];s.fault=argv[7];
  signal(SIGPIPE,SIG_IGN);
  char gen[100];snprintf(gen,sizeof gen,"SI-CS-B1|session|%s",s.sid);
  if(!dhex((unsigned char*)gen,strlen(gen),s.head)||!replay(&s)||!check_head(&s)||!recover(&s)){puts("HOLD");return 4;}
  FILE *in=fopen(argv[6],"r");if(!in)return 2;
  char cmd[2048],record[2300];int status=0;
  while(fgets(cmd,sizeof cmd,in)){
    size_t n=strlen(cmd);if(!n||cmd[n-1]!='\n'){status=4;break;}cmd[n-1]=0;
    if(!check_head(&s)){status=4;break;}
    char receipt[512];if(!observations(&s,receipt)){status=4;break;}
    if(cmd[0]=='X'&&cmd[1]==' '){
      uint32_t rid;if(!number(cmd+2,&rid)){status=4;break;}
      Reservation r;unsigned char plain[MAX_PLAINTEXT]={0};
      if(!plan(&s,rid,&r,plain)){
        OPENSSL_cleanse(plain,sizeof plain);
        if(!append_record(&s,'D',cmd+2)){status=4;break;}
        puts("DENY");continue;
      }
      format_res(&r,record);
      if(!append_record(&s,'R',record)){OPENSSL_cleanse(plain,sizeof plain);status=4;break;}
      strcpy(r.reserve,s.head);s.tx[rid]=r;s.pending=rid;
      if(fault(&s,"after-reserve"))_exit(72);
      int done=service(&s,"consume",plain,r.size);OPENSSL_cleanse(plain,sizeof plain);
      if(!done){status=4;break;}
      if(fault(&s,"after-consume"))_exit(73);
      if(!observations(&s,receipt)||!receipt[0]||!append_record(&s,'Q',receipt)||!apply(&s,'Q',receipt,s.head)){status=4;break;}
      puts("OK");continue;
    }
    /* Ordinary state changes are applied only after preflight, then journaled
     * and witnessed before success is returned. On failure no further effects. */
    int result=ordinary(&s,cmd);
    if(result<0){status=4;break;}
    snprintf(record,sizeof record,"%d %s",result,cmd);
    if(!append_record(&s,'C',record)){status=4;break;}
    puts(result?"OK":"DENY");
  }
  if(ferror(in))status=4;
  fclose(in);if(status)puts("HOLD");return status;
}
