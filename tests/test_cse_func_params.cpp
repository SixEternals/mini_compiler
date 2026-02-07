int add(int a, int b) {
    // 公共子表达式
    int x = a + b;
    int y = a + b;
    int z = x + y;
    return z;
}

int main() {
    return add(5, 10);
}