int main() {
    int n = 5;
    int i = 0;
    int sum = 0;
    int x = 1;

    // 这里用 while 模拟 for (i=0; i<n; i++)
    while (i < n) {
        if (i % 2 == 0) {
            sum = sum + i;
        } else {
            sum = sum + x;
        }
        x = x + 1;
        i = i + 1;
    }

    return sum;
}
