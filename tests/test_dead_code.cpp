int main() {
    int a = 10;
    int b = 20;
    
    // 条件永远为假的if语句 - 应该被完全移除
    if (a > b + 100) {
        int c = 30;
        a = c;
    }
    
    // 条件永远为真的if语句 - 应该只保留then分支
    if (a < b) {
        int d = 40;
        b = d;
    } else {
        int e = 50;
        b = e;
    }
    
    // return语句之后的代码 - 应该被移除
    return a + b;
    
    int f = 60;
    b = f;
}
