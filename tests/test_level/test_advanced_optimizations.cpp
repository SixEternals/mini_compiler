// 测试高级优化效果
// 包括常量折叠和常量传播

// 测试常量折叠和常量传播
int test_constants(int x) {
    // 常量折叠
    int a = 1 + 2 * 3;
    int b = (5 - 1) / 2;
    
    // 常量传播
    int c = a + b;
    int d = c * 2;
    
    // 混合使用常量和变量
    int e = x + a;
    int f = e * b;
    
    return f;
}

// 主函数
int main() {
    int constants_result = test_constants(5);
    return constants_result;
}
