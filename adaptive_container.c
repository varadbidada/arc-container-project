#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <string.h>
#include <sys/stat.h>

#define CGROUP_PATH "/sys/fs/cgroup/arc_adaptive"
#define MEMORY_MAX "/sys/fs/cgroup/arc_adaptive/memory.max"
#define MEMORY_CURRENT "/sys/fs/cgroup/arc_adaptive/memory.current"

long current_limit = 256 * 1024 * 1024;

void setup_cgroup() {
    mkdir(CGROUP_PATH, 0755);

    FILE *f = fopen(MEMORY_MAX, "w");
    fprintf(f, "%ld", current_limit);
    fclose(f);

    printf("[ARC] Initial memory limit: %ld MB\n",
           current_limit / (1024 * 1024));
}

long read_memory_usage() {
    FILE *f = fopen(MEMORY_CURRENT, "r");
    long usage;
    fscanf(f, "%ld", &usage);
    fclose(f);
    return usage;
}

int main() {
    printf("[ARC] Starting adaptive container runtime\n");

    setup_cgroup();

    FILE *f = fopen("/sys/fs/cgroup/arc_adaptive/cgroup.procs", "w");
    fprintf(f, "%d", getpid());
    fclose(f);

    while (1) {
        long used = read_memory_usage();
        double percent = (double)used / current_limit * 100;

        printf("[ARC] Memory usage: %.2f%%\n", percent);

        if (percent > 80.0) {
            current_limit += 128 * 1024 * 1024;

            FILE *mf = fopen(MEMORY_MAX, "w");
            fprintf(mf, "%ld", current_limit);
            fclose(mf);

            printf("[ARC] Increased memory limit → %ld MB\n",
                   current_limit / (1024 * 1024));
        }
        sleep(1);
    }
    return 0;
}
