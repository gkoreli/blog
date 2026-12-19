// Linux per-process measurements. Fork from a small C program so the Python
// driver's memory high-water mark doesn't leak into the child's peak RSS.
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static long long ns(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) abort();
    return 1000000000LL * t.tv_sec + t.tv_nsec;
}

int main(int argc, char **argv) {
    if (argc < 2) return 2;
    long long start = ns();
    pid_t pid = fork();
    if (pid < 0) return 3;
    if (!pid) {
        execvp(argv[1], argv + 1);
        perror("exec");
        _exit(127);
    }
    int status;
    struct rusage r;
    if (wait4(pid, &status, 0, &r) != pid) return 4;
    long long elapsed = ns() - start;
    if (!WIFEXITED(status) || WEXITSTATUS(status)) return 5;
    long long cpu = (r.ru_utime.tv_sec + r.ru_stime.tv_sec) * 1000000LL +
                     r.ru_utime.tv_usec + r.ru_stime.tv_usec;
    fprintf(stderr, "METER %lld %lld %ld\n", elapsed, cpu, r.ru_maxrss);
    return 0;
}
