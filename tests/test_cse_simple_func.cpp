int foo(int a, int b) {
    // 公共子表达式
    int x = (a + b) * (a + b);
    int y = (a + b) - 1;
    int z = 2 * (a + b);
    
    return x + y + z;
}

int main() {
    int result = foo(5, 10);
    return result;
}