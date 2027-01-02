# a lock for this process and all its children. After shut(), the system refuses every request that isn't on the list, and nothing can open it again
import ctypes, re, struct, sys, os
NR = {m[1]: int(m[2]) for m in re.finditer(r"#define __NR_(\w+) (\d+)", open("/usr/include/x86_64-linux-gnu/asm/unistd_64.h").read())}
GOOD = """read pread64 close fstat lseek newfstatat statx stat lstat readlink readlinkat getdents64 access faccessat2 getcwd fcntl flock dup pipe2 poll ppoll select epoll_wait eventfd2
 mmap munmap mremap mprotect madvise brk mbind get_mempolicy  futex clone clone3 set_robust_list rseq sched_yield sched_getaffinity sched_setaffinity nanosleep clock_nanosleep
 rt_sigaction rt_sigprocmask rt_sigreturn sigaltstack  getpid gettid getuid geteuid getgid getegid getrandom getrusage sysinfo uname prlimit64 prctl clock_gettime gettimeofday  write writev exit exit_group""".split()
def shut():
    op = lambda code, k, t=0, f=0: struct.pack("HBBI", code, t, f, k); LOAD, IS, HAS, END = 0x20, 0x15, 0x45, 0x06; NO = 0x00050000 | 1; YES = 0x7FFF0000      # NO means "operation not permitted"
    p = [op(LOAD, 4), op(IS, 0xC000003E, 1, 0), op(END, NO), op(LOAD, 0)]
    p += [op(IS, NR["openat"], 0, 4), op(LOAD, 32), op(HAS, os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC, 0, 1), op(END, NO), op(END, YES)]      # opening is fine, as long as it is only for reading
    for n in GOOD:
        if n in NR: p += [op(IS, NR[n], 0, 1), op(END, YES)]
    b = b"".join(p + [op(END, NO)]); buf = ctypes.create_string_buffer(b); prog = struct.pack("HxxxxxxP", len(b) // 8, ctypes.addressof(buf)); c = ctypes.CDLL(None, use_errno=True)
    assert c.prctl(38, 1, 0, 0, 0) == 0 and c.prctl(22, 2, prog, 0, 0) == 0, os.strerror(ctypes.get_errno())
