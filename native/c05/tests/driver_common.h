#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "si_foundations/c05.h"
#ifndef RUN
#define RUN(i) si_c05_prepare(&(i))
#endif
static int digit(char c){if(c>='0'&&c<='9')return c-'0';if(c>='a'&&c<='f')return c-'a'+10;return -1;}
static si_c03_bytes decode(char*s){
 si_c03_bytes b={NULL,0};if(!strcmp(s,"-"))return b;
 size_t n=strlen(s);if(n%2)return b;uint8_t*p=(uint8_t*)malloc(n/2);if(!p)return b;
 for(size_t j=0;j<n;j+=2){int a=digit(s[j]),c=digit(s[j+1]);if(a<0||c<0){free(p);return b;}p[j/2]=(uint8_t)(16*a+c);}
 b.p=p;b.n=n/2;return b;
}
int main(int argc,char**argv){
 if(argc!=2)return 2;
 FILE*f=fopen(argv[1],"r");if(!f)return 2;
 static char buf[400000];unsigned total=0,pass=0;
 while(fgets(buf,sizeof buf,f)){
  char*col[19],*p=strtok(buf,"\t\r\n");int k=0;
  while(p&&k<19){col[k++]=p;p=strtok(NULL,"\t\r\n");}
  if(k!=19||p){fclose(f);return 2;}
  si_c03_bytes b[14];for(int j=0;j<14;j++)b[j]=decode(col[j+5]);
  si_c05_input i={b[0],b[1],b[2],b[3],b[4],b[5],b[6],b[7],b[8],{b[9],b[10],b[11],b[12],b[13]}};
  si_c05_output o=RUN(i);char hex[65]="-";uint8_t d[32];
  if(o.status&&si_c03_sha256(o.state,sizeof o.state,d))for(int j=0;j<32;j++)sprintf(hex+j*2,"%02x",d[j]);
  int ok=o.status==atoi(col[1])&&o.eligible_after_commit==atoi(col[2])&&o.seek==atoi(col[3])&&!strcmp(hex,col[4]);
  printf("%s\t%d\t%d\t%d\t%s\t%s\n",col[0],o.status,o.eligible_after_commit,o.seek,hex,ok?"PASS":"FAIL");
  total++;pass+=ok;for(int j=0;j<14;j++)free((void*)b[j].p);
 }
 fclose(f);printf("%u/%u passed\n",pass,total);return !(total&&total==pass);
}
