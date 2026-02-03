int main() {
    int a = 5;
    int b = 10;
    int c = 15;
    
    // 公共子表达式 a + b
    int x = (a + b) * c;
    int y = (a + b) - c;
    
    // 公共子表达式 b * c
    int z = a + (b * c);
    int w = (b * c) - a;
    
    return x + y + z + w;
}