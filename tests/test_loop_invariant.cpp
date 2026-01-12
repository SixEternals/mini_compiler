// 测试循环外提优化
// 循环体中的不变表达式应该被提到循环外面
int main() {
    int a = 10;
    int b = 20;
    int sum = 0;
    int n = 50;
    int x = 5;
    int y = 7;
    
    // 循环体中的 (a + b) * (x + y) 是不变的，应该被外提到循环外面
    int i = 0;
    while (i < n) {
        sum = sum + i * ((a + b) * (x + y));
        i = i + 1;
    }
    
    return sum;
}
