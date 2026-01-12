// 测试循环融合优化
// 两个结构相似、没有依赖关系的循环应该被融合
int main() {
    int a = 0;
    int b = 0;
    int n = 10;
    
    // 第一个循环：计算a = sum(0..9)
    int i = 0;
    while (i < n) {
        a = a + i;
        i = i + 1;
    }
    
    // 第二个循环：计算b = sum(0..9)
    i = 0;
    while (i < n) {
        b = b + i;
        i = i + 1;
    }
    
    return a + b;
}
