int main() {
    int a;
    int b;
    int c;
    
    // 赋值语句
    a = 5;
    b = 10;
    c = 15;
    
    // 公共子表达式
    int x = (a + b) * c;
    int y = (a + b) - c;
    int z = a + (b * c);
    int w = (b * c) - a;
    
    return x + y + z + w;
}