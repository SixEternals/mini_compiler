int main() {
    int a = 10;  // 未使用的变量
    int b = 20;  // 未使用的变量
    int c = 30;  // 使用的变量
    
    // 无用的赋值
    a = b + c;  // a未使用
    
    // return之后的代码
    return c;
    
    // 以下代码都是死代码
    int d = 40;
    printf("Dead code!");
    
    return 0;
}

int test_if_constant() {
    // 条件为真的if语句
    if (1) {
        int x = 10;
        return x;
    } else {
        // 这个分支永远不会执行
        int y = 20;
        return y;
    }
}

int test_if_false() {
    // 条件为假的if语句
    if (0) {
        // 这个分支永远不会执行
        int z = 30;
        return z;
    }
    
    return 40;
}
