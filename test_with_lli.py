#!/usr/bin/env python3

import os
import subprocess

def run_lli_test(llvm_ir_file):
    """使用lli执行LLVM IR文件并返回结果"""
    print(f"\n=== 测试LLVM IR文件: {llvm_ir_file} ===")
    
    if not os.path.exists(llvm_ir_file):
        print(f"错误: 文件不存在: {llvm_ir_file}")
        return None
    
    # 构建命令
    cmd = ["lli", llvm_ir_file]
    
    print(f"执行命令: {' '.join(cmd)}")
    
    # 执行命令
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        
        # 打印输出
        if result.stdout:
            print(f"标准输出: {result.stdout.strip()}")
        
        if result.stderr:
            print(f"标准错误: {result.stderr.strip()}")
        
        print(f"退出代码: {result.returncode}")
        
        return result.returncode
    except subprocess.TimeoutExpired:
        print("错误: 执行超时")
        return None
    except Exception as e:
        print(f"错误: {e}")
        return None

def test_optimization_levels(base_file):
    """测试不同优化级别的LLVM IR文件"""
    print(f"\n" + "=" * 80)
    print(f"测试不同优化级别的效果: {base_file}")
    print("=" * 80)
    
    # 测试不同优化级别
    optimization_levels = ["O0", "O1", "O2", "O3"]
    results = {}
    
    for level in optimization_levels:
        llvm_ir_file = base_file.rsplit('.', 1)[0] + f"_{level}.ll"
        result = run_lli_test(llvm_ir_file)
        results[level] = result
    
    print(f"\n" + "=" * 60)
    print("优化级别测试结果汇总")
    print("=" * 60)
    
    # 打印结果
    for level, result in results.items():
        if result is not None:
            print(f"{level}: 退出代码 = {result}")
        else:
            print(f"{level}: 测试失败")
    
    # 检查所有优化级别的结果是否一致
    valid_results = [r for r in results.values() if r is not None]
    if valid_results:
        if all(r == valid_results[0] for r in valid_results):
            print("\n✓ 所有优化级别的执行结果一致")
        else:
            print("\n✗ 不同优化级别的执行结果不一致")
    else:
        print("\n✗ 所有测试都失败了")

def main():
    """运行所有LLVM IR测试"""
    print("开始使用lli测试不同优化级别...")
    
    # 测试文件列表
    test_files = [
        "tests/test_level/test_optimization.cpp",
        "tests/test_level/test_advanced_optimizations.cpp"
    ]
    
    for test_file in test_files:
        if not os.path.exists(test_file):
            print(f"错误: 测试文件不存在: {test_file}")
            continue
        
        test_optimization_levels(test_file)
    
    print("\n所有测试完成！")

if __name__ == "__main__":
    main()
