// 测试Mem2Reg Pass的复杂情况
int main() {
    int sum = 0;
    int i = 0;
    
    while (i < 10) {
        sum = sum + i;
        i = i + 1;
    }
    
    int result = sum;
    if (sum > 50) {
        result = 100;
    }
    
    return result;
}