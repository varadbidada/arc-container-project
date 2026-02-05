#define _GNU_SOURCE
#include <sched.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/wait.h>
#include <sys/mount.h>
#include <signal.h>

#define STACK_SIZE (1024 * 1024)

char container_stack[STACK_SIZE];

int container_main(void *arg) {
    printf("[CONTAINER] PID inside container: %d\n", getpid());

    sethostname("arc_container", 13);

    mount("proc", "/proc", "proc", 0, NULL);

    execlp("/bin/bash", "/bin/bash", NULL);
    perror("execlp");
    return 1;
}

int main() {
    printf("[ARC] Starting container...\n");

    pid_t pid = clone(
        container_main,
        container_stack + STACK_SIZE,
        CLONE_NEWUTS | CLONE_NEWPID | CLONE_NEWNS | SIGCHLD,
        NULL
    );

    if (pid < 0) {
        perror("clone");
        exit(1);
    }

    waitpid(pid, NULL, 0);
    printf("[ARC] Container exited\n");
    return 0;
}
