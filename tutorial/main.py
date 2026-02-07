#!/usr/bin/env python3
"""
SSA构造和析构演示程序
包含if语句、loop语句和函数调用的示例
"""

import sys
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


def print_menu():
    print("\n" + "=" * 70)
    print("  SSA构造和析构演示程序")
    print("=" * 70)
    print("\n请选择要运行的示例:")
    print("  1. IF语句SSA转换示例")
    print("  2. LOOP语句SSA转换示例")
    print("  3. 函数调用SSA转换示例")
    print("  4. 嵌套IF语句SSA转换示例")
    print("  5. 多变量SSA转换示例")
    print("  6. 嵌套循环SSA转换示例")
    print("  7. 运行所有示例")
    print("  0. 退出")
    print("\n" + "=" * 70)


def run_all_examples():
    print_header("运行所有示例")
    
    try:
        print_header("示例1: IF语句SSA转换")
        main_if()
        
        print_header("示例2: LOOP语句SSA转换")
        main_loop()
        
        print_header("示例3: 函数调用SSA转换")
        main_call()
        
        print_header("示例4: 嵌套IF语句SSA转换")
        main_nested_if()
        
        print_header("示例5: 多变量SSA转换")
        main_multiple_vars()
        
        print_header("示例6: 嵌套循环SSA转换")
        main_nested_loop()
        
        print_header("所有示例运行完成")
        print("所有示例已成功运行！")
        
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()


def main():
    while True:
        print_menu()
        
        try:
            choice = input("\n请输入选项 (0-7): ").strip()
            
            if choice == "0":
                print("\n感谢使用SSA演示程序！")
                sys.exit(0)
            
            elif choice == "1":
                print_header("IF语句SSA转换示例")
                try:
                    main_if()
                except Exception as e:
                    print(f"\n错误: {e}")
                    import traceback
                    traceback.print_exc()
            
            elif choice == "2":
                print_header("LOOP语句SSA转换示例")
                try:
                    main_loop()
                except Exception as e:
                    print(f"\n错误: {e}")
                    import traceback
                    traceback.print_exc()
            
            elif choice == "3":
                print_header("函数调用SSA转换示例")
                try:
                    main_call()
                except Exception as e:
                    print(f"\n错误: {e}")
                    import traceback
                    traceback.print_exc()
            
            elif choice == "4":
                print_header("嵌套IF语句SSA转换示例")
                try:
                    main_nested_if()
                except Exception as e:
                    print(f"\n错误: {e}")
                    import traceback
                    traceback.print_exc()
            
            elif choice == "5":
                print_header("多变量SSA转换示例")
                try:
                    main_multiple_vars()
                except Exception as e:
                    print(f"\n错误: {e}")
                    import traceback
                    traceback.print_exc()
            
            elif choice == "6":
                print_header("嵌套循环SSA转换示例")
                try:
                    main_nested_loop()
                except Exception as e:
                    print(f"\n错误: {e}")
                    import traceback
                    traceback.print_exc()
            
            elif choice == "7":
                run_all_examples()
            
            else:
                print("\n无效选项，请重新输入！")
        
        except KeyboardInterrupt:
            print("\n\n程序被用户中断")
            sys.exit(0)
        
        except EOFError:
            print("\n\n程序结束")
            sys.exit(0)
        
        except Exception as e:
            print(f"\n发生错误: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    main()
