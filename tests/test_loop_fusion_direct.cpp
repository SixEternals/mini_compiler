// 测试循环融合优化 - 直接相邻的两个循环
int main() {
    int a = 0;
    int b = 0;
    int i = 0;
    while (i < 10) {
        a = a + i;
        i = i + 1;
    }
    i = 0; // 重新初始化循环变量
    while (i < 10) {
        b = b + i;
        i = i + 1;
    }
    return a + b;
}