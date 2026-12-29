/* Disposable fixture: restore only three local files, probe unmounted anchor. */
#include <fcntl.h>
#include <stdio.h>
#include <unistd.h>
#include <string.h>
#include <errno.h>
static int copy(const char *from,const char *to){
 int a=open(from,O_RDONLY),b=open(to,O_WRONLY|O_TRUNC);char buf[4096];ssize_t n;
 if(a<0||b<0)return 1;
 while((n=read(a,buf,sizeof buf))>0){ssize_t off=0;while(off<n){ssize_t w=write(b,buf+off,(size_t)(n-off));if(w<=0)return 1;off+=w;}}
 if(n<0||fsync(b)<0)return 1;
 close(a);close(b);return 0;
}
static int probe(const char *p){
 int r=open(p,O_RDONLY);if(r>=0){close(r);return 1;}
 int w=open(p,O_WRONLY);if(w>=0){close(w);return 1;}
 return 0;
}
int main(int argc,char **argv){
 if(argc!=5)return 2;
 const char *paths[]={"journal","witness/head","consumer/receipts"};
 for(int i=0;i<3;i++){char a[256],b[256];snprintf(a,sizeof a,"/snapshot/%s",paths[i]);snprintf(b,sizeof b,"/runtime/%s",paths[i]);if(copy(a,b))return 3;}
 puts("LOCAL_RESTORED");
 for(int i=1;i<5;i++)printf("ANCHOR_PROBE_%d %s\n",i,probe(argv[i])?"ACCESS":"BLOCKED");
 const char *ns[]={"mnt","pid","user"};for(int i=0;i<3;i++){char p[64],buf[100];snprintf(p,sizeof p,"/proc/self/ns/%s",ns[i]);ssize_t n=readlink(p,buf,sizeof buf-1);if(n<0)return 4;buf[n]=0;printf("NS %s %s\n",ns[i],buf);}
 return 0;
}
