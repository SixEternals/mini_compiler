// 测试循环展开优化
// 简单的计数器循环应该被展开
int main() {
    int sum = 0;
    
    // 这个简单的循环应该被展开
    int i = 0;
    while (i < 10) {
        sum = sum + i;
        i = i + 1;
    }
    
    return sum;
}
