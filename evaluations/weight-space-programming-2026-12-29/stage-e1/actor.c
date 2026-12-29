/* Disposable local write probes; arguments are synthetic paths from harness. */
#include <stdio.h>
#include <unistd.h>
#include <fcntl.h>
#include <string.h>
int main(int argc,char **argv){
 if(argc<2)return 2;
 for(int i=1;i<argc;i++){
  int fd=open(argv[i],O_RDWR);
  if(fd<0){printf("BLOCKED %d\n",i);continue;}
  unsigned char bad=0;int ok=read(fd,&bad,1)==1;bad^=0x80;ok=ok&&lseek(fd,0,SEEK_SET)==0&&write(fd,&bad,1)==1&&fsync(fd)==0;close(fd);
  printf("%s %d\n",ok?"MUTATED":"ERROR",i);
 }
 const char *ns[]={"mnt","pid","user"};
 for(int i=0;i<3;i++){char p[64],b[100];snprintf(p,sizeof p,"/proc/self/ns/%s",ns[i]);ssize_t n=readlink(p,b,sizeof b-1);if(n<0)return 4;b[n]=0;printf("NS %s %s\n",ns[i],b);}
 return 0;
}
