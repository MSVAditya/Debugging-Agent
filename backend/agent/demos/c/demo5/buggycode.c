#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int binary_search(int arr[], int size, int target) {
    int left = 0;
    int right = size - 1;
    
    while (left <= right) {
        int mid = (left + right) / 2;
        
        if (arr[mid] == target) {
            return mid;
        } else if (arr[mid] < target) {
            left = mid + 1;
        } else {
            right = mid + 1;  // BUG: Should be mid - 1
        }
    }
    
    return -1;
}

int main(int argc, char *argv[]) {
    if (argc != 3) {
        printf("Usage: %s <comma_separated_array> <target>\n", argv[0]);
        printf("Example: %s \"1,3,5,7,9\" 5\n", argv[0]);
        return 1;
    }
    
    // Parse the array from command line argument
    char *array_str = argv[1];
    int target = atoi(argv[2]);
    
    // Simple parser for comma-separated integers
    int arr[100];  // Assume max 100 elements
    int size = 0;
    char *token = strtok(array_str, ",");
    
    while (token != NULL && size < 100) {
        arr[size] = atoi(token);
        size++;
        token = strtok(NULL, ",");
    }
    
    int result = binary_search(arr, size, target);
    printf("%d\n", result);
    
    return 0;
}