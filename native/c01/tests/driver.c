#include "si_foundations/c01.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
/* Test harness parser only: fixed-column hex TSV. The verifier is separate. */
static int nibble(char c) {
    return c>='0'&&c<='9'?c-'0':c>='a'&&c<='f'?c-'a'+10:-1;
}
static size_t decode(const char *s,uint8_t *out,size_t cap) {
    size_t len=strlen(s);
    if (len%2 || len/2>cap) return SIZE_MAX;
    for (size_t i=0;i<len/2;++i) {
        int a=nibble(s[i*2]),b=nibble(s[i*2+1]);
        if(a<0||b<0)return SIZE_MAX;
        out[i]=(uint8_t)(a*16+b);
    }
    return len/2;
}
int main(int argc,char **argv) {
    if(argc!=2)return 2;
    FILE *f=fopen(argv[1],"r");
    if(!f)return 2;
    char row[8192];size_t n=0,pass=0;
    while(fgets(row,sizeof row,f)) {
        row[strcspn(row,"\r\n")]=0;
        char *fields[9];size_t nf=0;
        for(char *s=strtok(row,"\t");s && nf<9;s=strtok(NULL,"\t"))fields[nf++]=s;
        if(nf!=9 || strtok(NULL,"\t")){fclose(f);return 2;}
        uint8_t approved[32],frame[SI_C01_FRAME_BYTES],sig[64];
        si_c01_anchor a[2];
        if(decode(fields[2],approved,sizeof approved)!=32 ||
           decode(fields[3],a[0].frame,sizeof a[0].frame)!=SI_C01_FRAME_BYTES ||
           decode(fields[4],a[0].public_key,32)!=32 ||
           decode(fields[5],a[1].frame,sizeof a[1].frame)!=SI_C01_FRAME_BYTES ||
           decode(fields[6],a[1].public_key,32)!=32){fclose(f);return 2;}
        size_t fl=decode(fields[7],frame,sizeof frame),sl=decode(fields[8],sig,sizeof sig);
        if(fl==SIZE_MAX||sl==SIZE_MAX){fclose(f);return 2;}
        const char *result=si_c01_result_name(si_c01_verify(frame,fl,sig,sl,a,2,approved));
        int ok=strcmp(result,fields[1])==0;
        printf("%s\t%s\t%s\t%s\n",fields[0],fields[1],result,ok?"PASS":"FAIL");
        ++n;pass+=(size_t)ok;
    }
    fclose(f);
    printf("C11: %zu/%zu vectors passed\n",pass,n);
    return n&&pass==n?0:1;
}
