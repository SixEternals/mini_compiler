# SSA构造和析构演示程序

这是一个用Python实现的SSA（Static Single Assignment）构造和析构演示程序，包含以下功能：

## 功能特性

1. **基础IR数据结构**：实现了BasicBlock、Instruction、Function等核心数据结构
2. **控制流图（CFG）构建**：支持CFG的构建和遍历
3. **支配树（Dominance Tree）计算**：实现了支配关系和支配边界的计算
4. **SSA构造算法**：实现了InsertPhi和Rename算法
5. **SSAA析构算法**：实现了包括split critical edges的SSA析构算法
6. **示例程序**：
   - IF语句SSA转换示例
   - LOOP语句SSA转换示例
   - 函数调用SSA转换示例

## 文件结构

```
tutorial/
├── ir.py                 # 基础IR数据结构
├── cfg.py                # 控制流图构建和遍历
├── dominance.py          # 支配关系和支配边界计算
├── ssa_construction.py   # SSA构造算法
├── ssa_destruction.py    # SSA析构算法
├── example_if.py         # IF语句示例
├── example_loop.py       # LOOP语句示例
├── example_call.py       # 函数调用示例
├── main.py              # 主程序
└── README.md            # 本文件
```

## 使用方法

### 运行主程序（交互式菜单）

```bash
python main.py
```

### 运行单个示例

```bash
# 运行IF语句示例
python example_if.py

# 运行LOOP语句示例
python example_loop.py

# 运行函数调用示例
python example_call.py
```

## 示例输出

### IF语句示例

程序会展示：
1. 原始IR（非SSA形式）
2. 控制流图信息
3. 支配关系信息
4. SSA形式IR
5. 析构后的IR

### LOOP语句示例

展示循环语句的SSA转换过程，包括Phi节点的插入和重命名。

### 函数调用示例

展示函数调用场景下的SSA转换，包括被调用函数和调用函数的SSA形式。

## 算法说明

### SSA构造算法

1. **InsertPhi**：在支配边界处插入Phi节点
2. **Rename**：重命名变量，确保每个变量只被赋值一次

### SSA析构算法

1. **Split Critical Edges**：分离关键边，确保每个节点只有一个出口
2. **Phi Elimination**：将Phi节点替换为复制指令

## 依赖

- Python 3.6+
- 无需额外依赖库

## 注意事项

- 这是一个教学演示程序，简化了某些边界情况的处理
- 主要用于理解SSA构造和析构的核心算法
- 实际编译器中的实现会更加复杂和优化

## 作者

SSA Tutorial Demo
