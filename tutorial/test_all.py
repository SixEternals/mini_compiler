#!/usr/bin/env python3
"""
测试所有SSA示例
"""

from example_if import main as main_if
from example_loop import main as main_loop
from example_call import main as main_call
from example_nested_if import main as main_nested_if
from example_multiple_vars import main as main_multiple_vars
from example_nested_loop import main as main_nested_loop


def print_header(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


def test_all_examples():
    print_header("测试所有SSA示例")
    
    try:
        print_header("测试1: IF语句SSA转换")
        main_if()
        print("✓ IF语句示例测试通过")
        
        print_header("测试2: LOOP语句SSA转换")
        main_loop()
        print("✓ LOOP语句示例测试通过")
        
        print_header("测试3: 函数调用SSA转换")
        main_call()
        print("✓ 函数调用示例测试通过")
        
        print_header("测试4: 嵌套IF语句SSA转换")
        main_nested_if()
        print("✓ 嵌套IF语句示例测试通过")
        
        print_header("测试5: 多变量SSA转换")
        main_multiple_vars()
        print("✓ 多变量示例测试通过")
        
        print_header("测试6: 嵌套循环SSA转换")
        main_nested_loop()
        print("✓ 嵌套循环示例测试通过")
        
        print_header("所有测试完成")
        print("✓ 所有示例测试通过！")
        
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


if __name__ == "__main__":
    success = test_all_examples()
    exit(0 if success else 1)
