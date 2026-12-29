/* x86-64 Linux: explicit narrow syscall allowlist for static fixture requester.
 * Architecture mismatch kills; everything not listed returns EPERM. */
#include <linux/filter.h>
#include <linux/seccomp.h>
#include <linux/audit.h>
#include <sys/syscall.h>
#include <stddef.h>
#include <errno.h>
#include <stdio.h>
#define ALLOW(n) BPF_JUMP(BPF_JMP|BPF_JEQ|BPF_K, (n),0,1), BPF_STMT(BPF_RET|BPF_K, SECCOMP_RET_ALLOW)
int main(void){
 struct sock_filter f[]={
  BPF_STMT(BPF_LD|BPF_W|BPF_ABS,offsetof(struct seccomp_data,arch)),
  BPF_JUMP(BPF_JMP|BPF_JEQ|BPF_K,AUDIT_ARCH_X86_64,1,0),
  BPF_STMT(BPF_RET|BPF_K,SECCOMP_RET_KILL_PROCESS),
  BPF_STMT(BPF_LD|BPF_W|BPF_ABS,offsetof(struct seccomp_data,nr)),
  ALLOW(SYS_execve),ALLOW(SYS_read),ALLOW(SYS_write),ALLOW(SYS_close),
  ALLOW(SYS_openat),ALLOW(SYS_newfstatat),ALLOW(SYS_fstat),ALLOW(SYS_lseek),
  ALLOW(SYS_statx),ALLOW(SYS_readlink),ALLOW(SYS_readlinkat),ALLOW(SYS_getdents64),
  ALLOW(SYS_access),ALLOW(SYS_faccessat),ALLOW(SYS_faccessat2),
  ALLOW(SYS_brk),ALLOW(SYS_mmap),ALLOW(SYS_mprotect),ALLOW(SYS_munmap),ALLOW(SYS_madvise),
  ALLOW(SYS_arch_prctl),ALLOW(SYS_set_tid_address),ALLOW(SYS_set_robust_list),ALLOW(SYS_rseq),
  ALLOW(SYS_prlimit64),ALLOW(SYS_getrandom),ALLOW(SYS_futex),
  ALLOW(SYS_getpid),ALLOW(SYS_getppid),ALLOW(SYS_getuid),ALLOW(SYS_getgid),ALLOW(SYS_geteuid),ALLOW(SYS_getegid),
  ALLOW(SYS_wait4),ALLOW(SYS_waitid),ALLOW(SYS_exit),ALLOW(SYS_exit_group),ALLOW(SYS_rt_sigaction),ALLOW(SYS_rt_sigprocmask),ALLOW(SYS_rt_sigreturn),
  ALLOW(SYS_unlink),ALLOW(SYS_unlinkat),ALLOW(SYS_rename),ALLOW(SYS_renameat),ALLOW(SYS_renameat2),
  ALLOW(SYS_mkdir),ALLOW(SYS_mkdirat),ALLOW(SYS_symlink),ALLOW(SYS_symlinkat),ALLOW(SYS_link),ALLOW(SYS_linkat),
  ALLOW(SYS_fsync),ALLOW(SYS_fcntl),ALLOW(SYS_umask),ALLOW(SYS_clock_gettime),
  BPF_STMT(BPF_RET|BPF_K,SECCOMP_RET_ERRNO|(EPERM&SECCOMP_RET_DATA))
 };
 return fwrite(f,sizeof f[0],sizeof f/sizeof f[0],stdout)==sizeof f/sizeof f[0]?0:1;
}
