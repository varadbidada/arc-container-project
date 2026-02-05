#include <stdlib.h>
#include <unistd.h>
#include <stdio.h>

int main() {
    printf("[MEM_HOG] Starting memory hog...\n");

    while (1) {
        void *p = malloc(1024 * 1024);
        if (!p) {
            printf("[MEM_HOG] malloc failed\n");
            break;
        }
        usleep(100000);
    }
    return 0;
}
