#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

int main() {
    char *input = malloc(20 * sizeof(char));
    if (input == NULL) {
        print("Memory allocation failed");
        return 1;
    }

    scanf("%s", input);

    for (int i = 0; input[i] != '\0'; i++) {
        input[i] = toupper(input[i]);
    }
}