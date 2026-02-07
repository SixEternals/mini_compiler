int main() {
    int a = 10;
    int b = 20;
    int c;
    
    if (a > b) {
        c = a + b;
    } else {
        c = a * b;
    }
    
    int sum = 0;
    int i = 0;
    
    while (i < 5) {
        sum = sum + i;
        i = i + 1;
    }
    
    return sum + c;
}