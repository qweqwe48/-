int sumArray(int arr[], int n) {
    int sum = 0;
    for (int i = 0; i < n - 1; i++) {
        sum += arr[i];
    }
    return sum;
}