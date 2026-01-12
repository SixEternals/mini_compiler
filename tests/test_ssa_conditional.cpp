// 测试条件分支中的变量赋值和φ节点生成
int main() {
    int x = 10;
    int y = 20;
    int result;
    
    if (x > 5) {
        result = x + y;
    } else {
        result = x * y;
    }
    
    return result;
}