#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <string.h>

int main(int argc, char *argv[]) {
    int mb = atoi(argv[1]);
    printf("VICTIM (%d): Allocating %d MB of RAM...\n", getpid(), mb);
    
    // Allocate RAM to trigger the AI Warden
    char *ptr = malloc(mb * 1024 * 1024);
    if (ptr) {
        memset(ptr, 0, mb * 1024 * 1024); // Touch memory to ensure RSS count rises
    }
    
    // Stay alive to be scanned
    while(1) {
        sleep(1);
    }
    return 0;
}
