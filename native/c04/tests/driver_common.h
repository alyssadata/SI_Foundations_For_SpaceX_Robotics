#ifndef C04_DRIVER_COMMON
#define C04_DRIVER_COMMON
#include "si_foundations/c04.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <openssl/sha.h>
#ifdef __cplusplus
#include "si_foundations/c04.hpp"
static si_c04_result call_guard(const uint8_t*s,size_t n,const uint8_t*p,const uint8_t*a,const uint8_t*w,const uint8_t*e,size_t m){
 std::array<uint8_t,32> pin{},adj{},safe{};
 memcpy(pin.data(),p,32);memcpy(adj.data(),a,32);memcpy(safe.data(),w,32);
 return si_foundations::assess_c04(s,n,pin,adj,safe,e,m);
}
#define LANG "C++17"
#else
#define call_guard si_c04_assess
#define LANG "C11"
#endif
static int hexval(char c){if(c>='0'&&c<='9')return c-'0';if(c>='a'&&c<='f')return c-'a'+10;return -1;}
static size_t decode(const char*t,uint8_t *o,size_t cap){
 size_t l=strlen(t);if(l%2||l/2>cap)return (size_t)-1;
 for(size_t i=0;i<l/2;i++){int a=hexval(t[2*i]),b=hexval(t[2*i+1]);if(a<0||b<0)return (size_t)-1;o[i]=(uint8_t)((a<<4)|b);}
 return l/2;
}
static void hexout(const uint8_t*b,size_t n,char *s){static const char digits[]="0123456789abcdef";for(size_t i=0;i<n;i++){s[2*i]=digits[b[i]>>4];s[2*i+1]=digits[b[i]&15];}s[2*n]=0;}
static int driver(const char*path){
 FILE*file=fopen(path,"r");if(!file)return 2;char buf[4096];unsigned passed=0,total=0;
 while(fgets(buf,sizeof(buf),file)){
  char *parts[12];size_t i=0;char*tok=strtok(buf,"\t\r\n");
  while(tok&&i<12){parts[i++]=tok;tok=strtok(NULL,"\t\r\n");}
  if(i!=12||tok){fclose(file);return 2;}
  uint8_t s[105],pin[32],a[32],w[32],e[203],ev[256],de[256],digest[32];
  size_t n=decode(parts[1],s,sizeof s),m=decode(parts[5],e,sizeof e);
  size_t ne=decode(parts[6],ev,sizeof ev),nd=decode(parts[7],de,sizeof de);
  if(n==(size_t)-1||m==(size_t)-1||ne==(size_t)-1||nd==(size_t)-1||decode(parts[2],pin,32)!=32||decode(parts[3],a,32)!=32||decode(parts[4],w,32)!=32){fclose(file);return 2;}
  si_c04_result r=call_guard(s,n,pin,a,w,e,m);char got[65]="-";int records=1;
  if(r.accepted){SHA256(r.effective,105,digest);hexout(digest,32,got);
   SHA256(ev,ne,digest);records&=memcmp(digest,e+75,32)==0;
   SHA256(de,nd,digest);records&=memcmp(digest,e+107,32)==0;
   records&=memcmp(r.effective,s,64)==0;
  }
  int ok=!strcmp(si_c04_status_name(r.status),parts[8])&&r.flags==atoi(parts[9])&&r.eligible==atoi(parts[10])&&!strcmp(got,parts[11])&&records;
  printf("%s\t%s\t%u\t%u\t%s\t%s\n",parts[0],si_c04_status_name(r.status),(unsigned)r.flags,(unsigned)r.eligible,got,ok?"PASS":"FAIL");passed+=ok;total++;
 }
 fclose(file);printf("%s: %u/%u vectors passed\n",LANG,passed,total);return passed==total?0:1;
}
#endif
