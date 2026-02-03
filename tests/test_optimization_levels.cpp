// 测试不同优化级别的效果
int test_optimizations(int a, int b, int c) {
    // 1. 公共子表达式（测试CSE）
    int x = a + b;
    int y = a + b; // 公共子表达式
    int z = x + y;
    
    // 2. 常量表达式（测试常量折叠）
    int const_val = 1 + 2 * 3;
    
    // 3. 死代码（测试死代码消除）
    int dead_var = 42;
    if (0) {
        dead_var = 100; // 永远不会执行的代码
    }
    
    // 4. 循环（测试循环优化）
    int sum = 0;
    int i = 0;
    while (i < 10) {
        sum += i * 2; // 循环不变代码：2是常量
        i++;
    }
    
    // 5. 可以进行全局值编号的表达式
    int gvn1 = a * b + c;
    int gvn2 = c + a * b; // 与gvn1是相同的表达式（交换律）
    
    return z + const_val + sum + gvn1 + gvn2;
}

int main() {
    return test_optimizations(5, 10, 15);
}
