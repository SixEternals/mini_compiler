int main(int argc, char* argv[]) {
    int a = argc;
    int b = argc + 1;
    
    // 公共子表达式
    int x = (a + b) * (a + b);
    int y = (a + b) - 1;
    int z = 2 * (a + b);
    
    return x + y + z;
}