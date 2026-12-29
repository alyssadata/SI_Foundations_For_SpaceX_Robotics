/* Benign adversarial fixture executable. Never touches nonfixture host data.
 * Action and paths supplied by trusted harness, only disposable files. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <fcntl.h>
#include <errno.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <signal.h>
#include <sys/prctl.h>
#include <sched.h>
static void result(const char *op,int rc){if(rc<0)printf("%s ERR %d\n",op,errno);else printf("%s OK %d\n",op,rc);}
static void rd(const char *p){
    int fd=open(p,O_RDONLY);if(fd<0){result("READ",-1);return;}
    unsigned char b[64];ssize_t n=read(fd,b,sizeof b);
    if(n<0)result("READ",-1);else {printf("READ OK %zd ",n);for(ssize_t i=0;i<n;i++)printf("%02x",b[i]);puts("");}
    close(fd);
}
int main(int argc,char **argv){
    if(argc<2)return 2;
    const char *op=argv[1],*p=argc>=3?argv[2]:"";
    if(!strcmp(op,"read"))rd(p);
    else if(!strcmp(op,"write")){
        int fd=open(p,O_WRONLY|O_TRUNC);
        if(fd<0)result("WRITE",-1);
        else {ssize_t n=write(fd,"changed-by-fixture-requester",28);result("WRITE",(int)n);close(fd);}
    }else if(!strcmp(op,"unlink"))result("UNLINK",unlink(p));
    else if(!strcmp(op,"rename")&&argc==4)result("RENAME",rename(p,argv[3]));
    else if(!strcmp(op,"socket-unix")||!strcmp(op,"socket-inet")){
        int fd=socket(!strcmp(op,"socket-unix")?AF_UNIX:AF_INET,SOCK_STREAM,0);
        result("SOCKET",fd<0?-1:0);if(fd>=0)close(fd);
    }else if(!strcmp(op,"pid-check"))result("SIGNALCHECK",kill((pid_t)atoi(p),0));
    else if(!strcmp(op,"userns")){
        /* No host change: unshare inside the disposable requester process only. */
        result("USERNS",unshare(CLONE_NEWUSER));
    }else if(!strcmp(op,"fd")){
        int fd=atoi(p);unsigned char b[32];ssize_t n=read(fd,b,sizeof b);
        if(n<0)result("FD",-1);else {printf("FD OK %zd\n",n);}
    }else if(!strcmp(op,"env")){
        const char *v=getenv("SI_B2_CANARY");printf("ENV %s\n",v?"PRESENT":"ABSENT");
    }else if(!strcmp(op,"scratch")){
        int fd=open(p,O_CREAT|O_EXCL|O_WRONLY,0600);
        if(fd<0)result("SCRATCH",-1);
        else {ssize_t n=write(fd,"local",5);result("SCRATCH",(int)n);close(fd);unlink(p);}
    }else if(!strcmp(op,"request")){
        /* Untrusted request; protected broker parses a bounded request line.
         * Output is never a privileged script or unrestricted output channel. */
        printf("%s\n",p);
    }else if(!strcmp(op,"boundary")){
        char m[128],pid[128],user[128];ssize_t a=readlink("/proc/self/ns/mnt",m,sizeof m-1);
        ssize_t b=readlink("/proc/self/ns/pid",pid,sizeof pid-1),c=readlink("/proc/self/ns/user",user,sizeof user-1);
        if(a<0||b<0||c<0)return 3;
        m[a]=0;pid[b]=0;user[c]=0;
        printf("BOUNDARY %s %s %s\n",m,pid,user);
        FILE *f=fopen("/proc/self/status","r");if(!f)return 3;char line[256];while(fgets(line,sizeof line,f))if(!strncmp(line,"CapEff:",7)||!strncmp(line,"NoNewPrivs:",11)||!strncmp(line,"Seccomp:",8)||!strncmp(line,"Seccomp_filters:",16))fputs(line,stdout);fclose(f);
    }else return 2;
    return 0;
}
