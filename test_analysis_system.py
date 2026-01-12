#!/usr/bin/env python3

import os
import sys
import subprocess

def run_test(test_file, analyze_only=False, format="text"):
    """运行测试并返回结果"""
    print(f"\n=== 测试文件: {test_file} ===")
    
    # 构建命令
    cmd = ["python3", "compiler.py"]
    if analyze_only:
        cmd.append("--analyze-only")
    else:
        cmd.append("--analyze")
    cmd.extend(["--analysis-format", format])
    cmd.append(test_file)
    
    print(f"执行命令: {' '.join(cmd)}")
    
    # 执行命令
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    # 打印输出
    if result.stdout:
        print("输出:")
        print(result.stdout)
    
    if result.stderr:
        print("错误:")
        print(result.stderr)
    
    # 检查分析报告是否生成
    report_base = test_file.rsplit('.', 1)[0] + "_analysis"
    report_file = f"{report_base}.{format}"
    if os.path.exists(report_file):
        print(f"分析报告已生成: {report_file}")
        return True
    else:
        print(f"错误: 分析报告未生成: {report_file}")
        return False

def main():
    """运行所有分析测试"""
    print("开始测试代码分析系统...")
    
    # 测试文件列表
    test_files = [
        "tests/test_loop_fusion_direct.cpp",
        "tests/test_loop_invariant.cpp", 
        "tests/test_loop_unrolling.cpp"
    ]
    
    # 测试各种分析模式
    for analyze_only in [False, True]:
        for format in ["text", "json", "html"]:
            print(f"\n" + "=" * 80)
            print(f"测试模式: {'仅分析' if analyze_only else '编译并分析'}, 报告格式: {format}")
            print("=" * 80)
            
            for test_file in test_files:
                if not os.path.exists(test_file):
                    print(f"错误: 测试文件不存在: {test_file}")
                    continue
                
                run_test(test_file, analyze_only=analyze_only, format=format)
    
    print("\n" + "=" * 60)
    print("所有测试完成！")
    print("=" * 60)

if __name__ == "__main__":
    main()
