int main() {
    int a = 10;
    int b = 20;
    int c = 30;
    int result;
    
    // 使用一个复杂的条件，确保不会被折叠为常量
    if (a + b > c) {
        result = a + b;
    } else {
        result = a * b;
    }
    
    return result;
}