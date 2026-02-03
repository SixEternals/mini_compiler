int main() {
    int x = 0;
    int y = 20;
    int result;
    
    // 使用一个可以变化的条件（虽然这里x是0，但编译器不会折叠这个条件，因为x是变量）
    if (x > 5) {
        result = x + y;
    } else {
        result = x * y;
    }
    
    return result;
}