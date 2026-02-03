# SysY Compiler 项目观察报告（基于真实代码）

> 说明：本报告只依据当前仓库中的实际代码与测试产物撰写；项目内既有文档可能过时或不准确，本报告不以其为准。读者假设为“完全不懂编译原理的学生”，因此会从最基础的概念开始解释。

## 0. 一句话总结
这是一个用 Python + ANTLR4 + llvmlite 实现的 SysY 语言小型编译器：**前端把源码解析成 AST，中端的优化 Pass 直接在 AST 上工作，后端用 llvmlite 生成 LLVM IR**。O0 输出内存形式 IR（alloca/load/store），O1+ 直接生成 SSA 形式 IR（带 Phi）。

---

## 1. 代码结构与入口（真实目录）

```
/home/pama/code/only_test
├── compiler.py                # 编译器入口：解析/优化/生成LLVM IR/输出
├── src/
│   ├── frontend/
│   │   ├── parser/             # ANTLR4 语法 + AST 构建
│   │   └── ast/ast_nodes.py     # AST 节点定义
│   ├── passes/                 # AST级优化Pass + LLVM IR级 Mem2Reg
│   ├── backend/llvm/           # LLVM IR 代码生成器（O0/SSA）
│   └── analysis/               # 代码分析系统（变量/控制流/循环/函数）
├── tests/                      # 真实测试样例 + 生成的 .ll / .dot
└── tutorial/                   # 教学用自定义IR + SSA构造/析构/可视化
```

**实际入口**：`compiler.py`。
- Phase 1：解析 AST
- Phase 2：AST 优化 Pass
- Phase 3：LLVM IR 生成（O0 vs SSA）
- Phase 4：LLVM IR 级优化（当前未接入）
- Phase 5：输出 .ll

对应代码：`compiler.py`。

---

## 2. 实际编译流水线（以源码为准）

### 2.1 真实流水线概览

```mermaid
flowchart TD
    A[源代码 .cpp] --> B[ANTLR 语法解析]
    B --> C[AST 构建 (ASTBuilder)]
    C --> D[AST 优化 Passes]
    D --> E{优化级别}
    E -->|O0| F[LLVMCodeGenerator
内存形式IR]
    E -->|O1+| G[LLVMCodeGeneratorSSA
SSA形式IR]
    F --> H[输出 .ll]
    G --> H[输出 .ll + CFG/DATAFLOW DOT]
```

**关键事实**：中端优化**全部发生在 AST**，后端只看优化后的 AST。LLVM IR 级别的 Mem2Reg 等工具存在，但**目前没有接入主流程**。

代码证据：
- AST 构建：`src/frontend/parser/ast_builder.py:307-330`
- Pass 管理：`src/passes/base_pass.py`
- 选择生成器：`compiler.py:168-178`

### 2.2 两种 IR 形态（O0 vs O1+）

| 模式 | 生成器 | IR 形态 | 关键特征 |
|---|---|---|---|
| O0 | `LLVMCodeGenerator` | 内存形式 | alloca / load / store，大量内存访问 |
| O1+ | `LLVMCodeGeneratorSSA` | SSA 形式 | 变量单赋值，Phi 合并控制流 |

对应代码：
- O0 生成器：`src/backend/llvm/llvm_code_generator.py`
- SSA 生成器：`src/backend/llvm/llvm_code_generator_ssa.py`

---

## 3. 前端：如何从源码得到 AST

### 3.1 ANTLR + Visitor
- `parse_file()` 读取源码，交给 ANTLR Lexer/Parser。
- `ASTBuilder` 重写 Visitor，把 parse tree 转成 AST 节点。

代码位置：`src/frontend/parser/ast_builder.py`。

### 3.2 AST 节点
AST 是一种“树形语法结构”，本项目包含：
- 程序/函数/参数/语句块/声明/赋值/if/while/return
- 表达式：二元/一元/标识符/字面量/函数调用/字符串字面量

代码位置：`src/frontend/ast/ast_nodes.py`。

---

## 4. 中端：AST 级优化 Pass（真实顺序）

### 4.1 Pass 执行顺序（O1 默认）
`compiler.py` 中的默认顺序：
1) 常量传播 (`ConstantPropagationPass`)
2) 公共子表达式消除 (`CommonSubexpressionEliminationPass`)
3) 常量折叠 (`ConstantFoldingPass`)
4) 死代码消除 (`DeadCodeEliminationPass`)

O2/O3 会追加：
- 全局值编号 (GVN)
- 循环优化：循环不变式外提、循环展开、循环融合

### 4.2 Pass 的真实策略（重点摘要）

- **常量传播**：维护“变量 -> 常量值”字典，遇到变量使用就替换为 Literal。
  - 在 `while` 中保守处理：进入循环后清空常量映射。
- **常量折叠**：表达式两侧都是字面量就计算结果。
  - `while` 体内不折叠（保守）。
- **CSE**：两遍扫描（先计数，再用临时变量替换重复表达式），临时变量在块头声明。
- **DCE**：
  - 删除 return 之后的语句
  - 删除“从未使用”的局部变量声明
  - 条件为常量时剪枝 if/while
  - 删除“无副作用且未使用”的赋值
- **GVN**：表达式 => value number；相同 value number 就复用；若能求值就直接变成常量。
- **循环不变式外提**：只把“不会随循环变化”的赋值/声明搬到循环外。
- **循环展开**：复制循环体 N 次（默认因子 2），仅做简单的部分展开。
- **循环融合**：相邻 while 且条件相同则合并，计数器更新只保留一份。

代码位置：`src/passes/*.py`。

---

## 5. 后端：LLVM IR 生成（O0 vs SSA）

### 5.1 O0 内存形式生成（LLVMCodeGenerator）
特征：每个变量 = alloca；读写 = load/store。
- if/while：显式生成基本块 + br/cbranch。
- 表达式：直接生成 add/sub/mul/div/icmp。

代码：`src/backend/llvm/llvm_code_generator.py`。

### 5.2 SSA 形式生成（LLVMCodeGeneratorSSA）
核心思想：每次赋值都生成一个“新版本”的变量名，控制流汇合处插入 Phi。

**关键数据结构**：
- `var_versions`: 变量名 -> 当前版本号
- `current_var_map`: 变量名 -> 当前 SSA 值
- `block_predecessors`: 基本块前驱关系
- `cfg_nodes/dataflow_nodes`: 用于 DOT 可视化

**Phi 插入点**：
- if/else 合流块：比较 then/else 分支的变量值，不同则插入 Phi。
- while 循环：在条件块（loop header）插入 Phi，将 entry 与 body 的值合并。

代码位置：`src/backend/llvm/llvm_code_generator_ssa.py`。

### 5.3 CFG / Dataflow 图输出
- SSA 生成器会记录 CFG 与数据流图信息。
- `compiler.py` 会在 O1+ 生成 `*_CFG.dot` 与 `*_DATAFLOW.dot`。

代码位置：`compiler.py:194-210`，`src/backend/llvm/llvm_code_generator_ssa.py:158-220`。

---

## 6. LLVM IR 级 Pass（目前未接入主流程）

仓库中存在 LLVM IR 级别的分析/优化，但默认不运行：
- CFG 分析：`src/passes/cfg_analysis.py`
- 支配树 + 支配前沿：`src/passes/dominator_tree.py`
- Mem2Reg：`src/passes/mem2reg.py`

**重点**：这些 pass **不在 `compiler.py` 的执行路径里**，所以只是“可选模块”。

---

## 7. 教学用 SSA 构造/析构系统（tutorial/）

`tutorial/` 下是一个**自定义 IR** 的教学系统，用来展示 SSA 的“完整过程”，包括：
- 构造 SSA：`tutorial/ssa_construction.py`
- 析构 SSA：`tutorial/ssa_destruction.py`
- CFG/支配树/支配前沿/可视化

**注意**：这套系统**不参与真正的编译流程**，只是教学与演示。

---

## 8. 关键算法伪代码（非 C++/非 Python）

> 伪代码使用“自然语言+结构化”形式，强调流程而非语法细节。

### 8.1 Pass 管理器
```
PassManager:
  输入: AST
  对每个 Pass in Passes:
    AST = Pass.run(AST)
  输出: 最终 AST
```

### 8.2 常量传播（AST 级）
```
对每个函数 F:
  常量表 = {}
  访问语句:
    若声明 x = 常量:
      常量表[x] = 值
    若赋值 x = 非常量:
      从常量表删除 x
    若表达式里出现变量 x 且 x 在常量表:
      用字面量替换 x
    若进入 while:
      常量表 = {}   # 保守清空
```

### 8.3 常量折叠（AST 级）
```
遍历表达式:
  若左右子表达式都为字面量:
    计算结果 -> 替换为字面量
  否则:
    保持原表达式
```

### 8.4 CSE（两阶段）
```
阶段1: 统计表达式出现次数
阶段2: 再次遍历
  若表达式出现次数 > 1 且未缓存:
    创建临时变量 t
    在块开头插入: int t = 表达式
    用 t 替换原表达式
```

### 8.5 DCE（死代码消除）
```
遍历块:
  若遇到 return:
    删除其后所有语句
  收集变量使用情况
  删除未使用变量的声明 (除非初始化有副作用)
  若 if 条件为常量:
    只保留会执行的分支
  若 while 条件为常量且为 false:
    删除整个循环
```

### 8.6 GVN（全局值编号）
```
value_number = 0
表达式 -> 编号映射
变量 -> 编号映射

遍历表达式:
  生成表达式描述 desc
  若 desc 已有编号:
    复用已有值
  否则:
    分配新编号
    若表达式可计算常量:
      直接变为字面量
```

### 8.7 循环不变式外提（LICM）
```
对每个 while:
  找循环变量
  找循环内被修改的变量
  若语句中表达式不依赖循环变量
    且不依赖循环内被修改变量:
      将该语句搬到循环前
```

### 8.8 循环展开（简单版）
```
对每个 while:
  若识别为计数器循环:
    复制循环体 N 次
    用新循环替换原循环
```

### 8.9 循环融合（相邻 while）
```
遍历块内语句:
  若两个相邻 while 条件相同:
    新循环体 = loop1.body + loop2.body (去掉重复计数器更新)
    替换成一个 while
```

### 8.10 SSA 生成：if 合流处的 Phi 插入
```
进入 if:
  保存 then/else 分支开始前的变量映射
  生成 then 分支，记录 then_end_map
  生成 else 分支，记录 else_end_map
  在 merge 块:
    对每个变量 v:
      若 then_end_map[v] != else_end_map[v]:
        插入 phi(v_then, v_else)
        v 的新版本 = phi 结果
```

### 8.11 SSA 生成：while 循环 Phi
```
进入 while:
  entry_map = 当前变量映射
  临时分析循环体，找出被修改的变量集合 M
  在 loop header 为 M 中每个变量插入 phi:
    phi(v_entry, v_body)
  条件使用 phi 变量
  循环体结束后，把 v_body 作为 phi 的回边输入
```

### 8.12 Mem2Reg（IR 级，可选）
```
对每个 alloca 变量 v:
  收集所有 store 与 load
  计算 CFG + 支配树 + 支配前沿
  在支配前沿插入 phi(v)
  用栈重命名变量版本
  删除原始 alloca/load/store
```

### 8.13 SSA 析构（tutorial/）
```
对每个 phi:
  为 phi 变量分配内存 slot
  在每个前驱块末尾插入 store
  在 phi 位置插入 load
  替换所有对 phi 结果的使用
  删除 phi
```

---

## 9. 一个真实例子：if + “for(用 while 模拟)” + 赋值

**注意**：当前 SysY 语法实现不支持 `for`，只有 `while`。因此例子里用 `while` 来表达等价的 `for (i=0; i<n; i++)`。

这里使用新建的真实测试：`tests/mycode.cpp`。

### 9.1 源码
```cpp
// tests/mycode.cpp
int main() {
    int n = 5;
    int i = 0;
    int sum = 0;
    int x = 1;

    // 这里用 while 模拟 for (i=0; i<n; i++)
    while (i < n) {
        if (i % 2 == 0) {
            sum = sum + i;
        } else {
            sum = sum + x;
        }
        x = x + 1;
        i = i + 1;
    }

    return sum;
}
```

### 9.2 AST 的“形状”
> 不是精确打印，而是让初学者理解结构。
```
Program
  Function(main)
    Block
      Declaration(n = 5)
      Declaration(i = 0)
      Declaration(sum = 0)
      Declaration(x = 1)
      While
        condition: (i < n)
        body:
          If
            condition: (i % 2 == 0)
            then: Assignment(sum = sum + i)
            else: Assignment(sum = sum + x)
          Assignment(x = x + 1)
          Assignment(i = i + 1)
      Return(sum)
```

### 9.3 SSA LLVM IR（真实输出）
该源码在 O1 下的 SSA 输出位于：`tests/mycode_O1.ll`。
关键片段如下（完整文件可查看原始测试输出）：

```llvm
while_cond:
  %"i.phi" = phi  i32 [0, %"entry"], [%"i.2", %"while_body"]
  %"sum.phi" = phi  i32 [0, %"entry"], [%"sum.6", %"while_body"]
  %"x.phi" = phi  i32 [1, %"entry"], [%"x.2", %"while_body"]
  %"lt" = icmp slt i32 %"i.phi", 5
  br i1 %"lt", label %"while_body", label %"while_exit"
while_body:
  %"mod.1" = srem i32 %"i.phi", 2
  %"eq.1" = icmp eq i32 %"mod.1", 0
  br i1 %"eq.1", label %"then.1", label %"else.1"
then.1:
  %"sum.4" = add i32 %"sum.phi", %"i.phi"
  br label %"if_cont.1"
else.1:
  %"sum.5" = add i32 %"sum.phi", %"x.phi"
  br label %"if_cont.1"
if_cont.1:
  %"sum.6" = phi  i32 [%"sum.4", %"then.1"], [%"sum.5", %"else.1"]
  %"x.2" = add i32 %"x.phi", 1
  %"i.2" = add i32 %"i.phi", 1
  br label %"while_cond"
```

**数据流解释**：
- `i.phi/sum.phi/x.phi` 合并“进入循环前的值”和“循环体更新后的值”。 
- `sum.6` 是 if-else 合流处生成的新版本（Phi）。
- `x.2`、`i.2` 是循环体内对变量的“新赋值版本”。

### 9.4 O0 内存形式 IR 的真实形态（对比理解）
同一源码的 O0 输出位于：`tests/mycode_O0.ll`。
典型片段如下（展示“内存形式 IR 的样子”）：

```llvm
%"sum" = alloca i32
store i32 0, i32* %"sum"
...
%"sum.1" = load i32, i32* %"sum"
%"i.3" = load i32, i32* %"i"
%"add" = add i32 %"sum.1", %"i.3"
store i32 %"add", i32* %"sum"
```

**理解要点**：
- O0：变量是“地址”，每次读写都 load/store。
- O1+：变量是“值”，每次赋值产生新版本，用 Phi 解决控制流合并。

### 9.5 CFG 图示（简化）
```mermaid
flowchart TD
    Entry --> Cond
    Cond -->|true| Body
    Cond -->|false| Exit
    Body --> IfCond
    IfCond -->|true| Then
    IfCond -->|false| Else
    Then --> IfMerge
    Else --> IfMerge
    IfMerge --> Cond
```

### 9.6 数据流的直观示意
```mermaid
flowchart LR
    I0[i.0=0] --> PhiI[i.phi]
    S0[sum.0=0] --> PhiS[sum.phi]
    X0[x.0=1] --> PhiX[x.phi]
    PhiI --> Mod[i % 2] --> Cmp[==0]
    PhiS --> AddT[sum + i] --> PhiIf[sum.6]
    PhiX --> AddE[sum + x] --> PhiIf
    PhiIf --> PhiS
    PhiX --> IncX[x+1] --> PhiX
    PhiI --> IncI[i+1] --> PhiI
```

### 9.7 全链路对照表（该例子）

| 阶段 | 代表性产物 | 文件/位置 | 观察要点 |
|---|---|---|---|
| 源码 | C-like 源码 | `tests/mycode.cpp` | while 模拟 for，if 分支内赋值 |
| AST | 结构化语法树 | 见 9.2 | 控制流结构清晰，便于优化 |
| O0 IR | 内存形式 LLVM IR | `tests/mycode_O0.ll` | alloca/load/store 明显 |
| O1 IR | SSA 形式 LLVM IR | `tests/mycode_O1.ll` | Phi 合并、版本化变量 |
| CFG/DATAFLOW | DOT 图 | `tests/mycode_CFG.dot`, `tests/mycode_DATAFLOW.dot` | 控制流与数据流分离可视化 |

### 9.8 这个例子里 O1 优化“看得见”的效果

1) **常量传播/折叠影响条件与算术**  
   - `n = 5` 被折叠到比较中：`icmp slt i32 %i.phi, 5`。  
   - 分支内部出现了常量算术，如 `add i32 0, 0` 与 `add i32 0, 1`，这是常量传播后的直接体现。  

2) **SSA 版本化 + Phi 合并**  
   - `sum` 在 if-else 合流处变成 `sum.6`（Phi 结果）。  
   - `i` 与 `x` 在每次迭代产生新版本 `i.2`、`x.2`，并回流到循环头的 Phi。  

3) **O0 vs O1 的本质差异**  
   - O0：变量存内存，读写都要 load/store。  
   - O1：变量是 SSA 值，读写是“新版本”的值流动。  

### 9.9 O0 vs O1 逐行对照讲解（节选）

下面用同一处逻辑（循环内 if-else 更新 `sum`）做逐行对比。  

#### 9.9.1 O0（内存形式，来自 `tests/mycode_O0.ll`）
```llvm
then:
  %"sum.1" = load i32, i32* %"sum"
  %"i.3" = load i32, i32* %"i"
  %"add" = add i32 %"sum.1", %"i.3"
  store i32 %"add", i32* %"sum"
  br label %"if_cont"
else:
  %"sum.2" = load i32, i32* %"sum"
  %"x.1" = load i32, i32* %"x"
  %"add.1" = add i32 %"sum.2", %"x.1"
  store i32 %"add.1", i32* %"sum"
  br label %"if_cont"
```

逐行理解（O0）：  
1) `load`：从内存取出旧的 `sum`、`i` 或 `x`。  
2) `add`：在寄存器里做加法。  
3) `store`：把新结果写回内存地址 `sum`。  
4) 分支结束后跳转到 `if_cont`。  

**要点**：O0 的变量都是“内存里的地址”，每次读写都显式 `load/store`。  

#### 9.9.2 O1（SSA 形式，来自 `tests/mycode_O1.ll`）
```llvm
then.1:
  %"sum.4" = add i32 %"sum.phi", %"i.phi"
  br label %"if_cont.1"
else.1:
  %"sum.5" = add i32 %"sum.phi", %"x.phi"
  br label %"if_cont.1"
if_cont.1:
  %"sum.6" = phi  i32 [%"sum.4", %"then.1"], [%"sum.5", %"else.1"]
  %"x.2" = add i32 %"x.phi", 1
  %"i.2" = add i32 %"i.phi", 1
  br label %"while_cond"
```

逐行理解（O1）：  
1) `sum.phi / i.phi / x.phi` 是“当前版本”的值，不需要 load。  
2) `sum.4` / `sum.5` 是 then/else 分支中新产生的 **不同版本**。  
3) `sum.6 = phi(...)` 在合流处选择正确版本。  
4) `x.2` / `i.2` 表示循环体结束后的新版本，回流到下一轮。  

**要点**：O1 的变量是“值本身”，控制流合流通过 Phi 解决。  

#### 9.9.3 循环头对照：while_cond 与 Phi

**O0 循环头（来自 `tests/mycode_O0.ll`）**  
```llvm
while_test:
  %"i.1" = load i32, i32* %"i"
  %"n.1" = load i32, i32* %"n"
  %"lt" = icmp slt i32 %"i.1", %"n.1"
  br i1 %"lt", label %"while_body", label %"while_exit"
```

逐行理解（O0）：  
1) 从内存加载 `i` 和 `n`。  
2) 做比较 `i < n`。  
3) 条件跳转：真进 `while_body`，假进 `while_exit`。  

**O1 循环头（来自 `tests/mycode_O1.ll`）**  
```llvm
while_cond:
  %"i.phi" = phi  i32 [0, %"entry"], [%"i.2", %"while_body"]
  %"sum.phi" = phi  i32 [0, %"entry"], [%"sum.6", %"while_body"]
  %"x.phi" = phi  i32 [1, %"entry"], [%"x.2", %"while_body"]
  %"lt" = icmp slt i32 %"i.phi", 5
  br i1 %"lt", label %"while_body", label %"while_exit"
```

逐行理解（O1）：  
1) `i.phi/sum.phi/x.phi` 从“入口值”和“回边值”中选择正确版本。  
2) 比较 `i.phi < 5`（这里 5 是常量传播后的结果）。  
3) 条件跳转逻辑与 O0 相同，但数据流来源不同。  

**核心差异**：  
- O0：**先 load 内存，再比较**。  
- O1：**先 Phi 合并版本，再比较**。  

#### 9.9.4 循环回边对照（while_body 末尾）

**O0 循环回边（来自 `tests/mycode_O0.ll`）**  
```llvm
if_cont:
  %"x.2" = load i32, i32* %"x"
  %"add.2" = add i32 %"x.2", 1
  store i32 %"add.2", i32* %"x"
  %"i.4" = load i32, i32* %"i"
  %"add.3" = add i32 %"i.4", 1
  store i32 %"add.3", i32* %"i"
  br label %"while_test"
```

逐行理解（O0）：  
1) 读取 `x`、`i` 的内存值。  
2) 计算 `x+1`、`i+1`。  
3) 写回内存。  
4) 跳转到 `while_test` 继续判断。  

**O1 循环回边（来自 `tests/mycode_O1.ll`）**  
```llvm
if_cont.1:
  %"sum.6" = phi  i32 [%"sum.4", %"then.1"], [%"sum.5", %"else.1"]
  %"x.2" = add i32 %"x.phi", 1
  %"i.2" = add i32 %"i.phi", 1
  br label %"while_cond"
```

逐行理解（O1）：  
1) `sum.6` 是 if 合流后的新版本。  
2) `x.2`、`i.2` 直接在 SSA 值上计算新版本。  
3) 跳转到 `while_cond`，把 `i.2/x.2/sum.6` 回流给 Phi。  

**核心差异**：  
- O0：**更新=load+add+store**。  
- O1：**更新=直接生成新 SSA 值**。  

#### 9.9.5 if 条件判断对照（取模+比较）

**O0 if 条件（来自 `tests/mycode_O0.ll`）**  
```llvm
while_body:
  %"i.2" = load i32, i32* %"i"
  %"mod" = srem i32 %"i.2", 2
  %"eq" = icmp eq i32 %"mod", 0
  br i1 %"eq", label %"then", label %"else"
```

逐行理解（O0）：  
1) `i` 从内存载入。  
2) 计算 `i % 2`。  
3) 比较是否等于 0。  
4) 跳转到 then/else。  

**O1 if 条件（来自 `tests/mycode_O1.ll`）**  
```llvm
while_body:
  %"mod.1" = srem i32 %"i.phi", 2
  %"eq.1" = icmp eq i32 %"mod.1", 0
  br i1 %"eq.1", label %"then.1", label %"else.1"
```

逐行理解（O1）：  
1) `i.phi` 已经是当前版本，无需 load。  
2) 直接计算 `i % 2` 和比较。  
3) 跳转逻辑与 O0 相同。  

**核心差异**：  
- O0：条件依赖内存 load。  
- O1：条件依赖 SSA 值，数据流更“直”。  

### 9.10 横向对比小结（同一语义，不同 IR 形态）

| 语义动作 | O0 写法 | O1 写法 | 学生直觉理解 |
|---|---|---|---|
| 读取变量 | `load` | 直接使用 SSA 值 | O1 少了一层内存访问 |
| 赋值 | `store` | 新版本变量名 | O1 的“赋值”就是创建新值 |
| if 合流 | 无显式合并 | `phi` | O1 明确表示“来自哪个分支” |
| 循环回边 | 回写内存 + 跳转 | 生成新版本 + 回流 Phi | O1 体现“值流动” |

---

## 10. LLVM-lite（llvmlite）接口如何被调用（基于真实例子）

这里用 `tests/mycode.cpp` 这份真实输入，展示**中端到后端的实际调用路径**，并解释 llvmlite 接口如何被触发。  

### 10.1 中端到后端的真实调用链（compiler.py）

以 O1 为例（输出 `tests/mycode_O1.ll`）：  

1) 解析 AST  
```python
ast = parse_file(args.input_file)
```

2) 运行中端优化（AST Pass）  
```python
pass_manager = PassManager()
pass_manager.add_pass(ConstantPropagationPass())
pass_manager.add_pass(CommonSubexpressionEliminationPass())
pass_manager.add_pass(ConstantFoldingPass())
pass_manager.add_pass(DeadCodeEliminationPass())
ast = pass_manager.run_passes(ast)
```

3) 选择后端并生成 IR  
```python
code_generator = LLVMCodeGeneratorSSA()
code_generator.generate(ast)
ir_content = code_generator.get_ir()
```

4) 写出 `.ll`  
```python
with open(output_file, 'w') as f:
    f.write(ir_content)
```

**关键互动点**：  
- 中端交付的“成品”就是 AST。  
- 后端接收 AST，并在 `generate()` 中深度遍历节点。  

### 10.2 在真实 AST 节点上触发 llvmlite API

以 `tests/mycode.cpp` 为例：  
- 源码包含 `while` 与 `if`。  
- AST 里对应 `WhileStatement` / `IfStatement`。  
- SSA 后端在 `visit_while_statement()` / `visit_if_statement()` 中调用 llvmlite。  

**真实路径（SSA 生成器）**：  
`src/backend/llvm/llvm_code_generator_ssa.py`  

**关键 llvmlite API（真实写法）**：  

1) 创建模块、函数、入口块  
```python
self.module = ir.Module(name='sysy_module')
func = ir.Function(self.module, func_type, name=node.name)
entry_block = func.append_basic_block(name='entry')
self.builder = ir.IRBuilder(entry_block)
```

2) 创建基本块并分支（if/while 都会用到）  
```python
then_block = func.append_basic_block(name='then')
else_block = func.append_basic_block(name='else')
merge_block = func.append_basic_block(name='if_cont')
self.builder.cbranch(cond_val, then_block, else_block)
```

3) 插入 Phi（if 合流处）  
```python
phi_node = self.builder.phi(then_val.type, name=f"phi.{var_name}")
phi_node.add_incoming(then_val, then_block)
phi_node.add_incoming(else_val, else_block)
```

4) 插入 Phi（while 循环头）  
```python
phi_node = self.builder.phi(entry_val.type, name=f"{var_name}.phi")
phi_node.add_incoming(entry_val, entry_block)
phi_node.add_incoming(body_val, body_block)
```

### 10.3 “你看到的 IR”如何对应这些调用

在 `tests/mycode_O1.ll` 里你能直接看到：  
- `while_cond` 的 `i.phi / sum.phi / x.phi`（对应循环头 Phi）  
- `if_cont.1` 的 `sum.6 = phi [...]`（对应 if 合流 Phi）  

这两类 Phi **就是 llvmlite 的 `builder.phi(...).add_incoming(...)` 产生的**。  

### 10.4 输出 LLVM IR 的真实方式

项目最终输出由 llvmlite 模块对象转字符串得到：  
```python
ir_text = str(self.module)
```

**结论**：本项目没有任何“手写 IR 字符串”的逻辑，全部依赖 llvmlite 的对象模型。

### 10.5 AST 节点 → 后端方法 → llvmlite 调用（映射表，含代码行号）

下表把“中端输出的 AST 节点”和“后端实际调用的 llvmlite 接口”对应起来，便于你按代码定位：  

| AST 节点 | 后端方法 | 关键 llvmlite API（SSA） | 关键 llvmlite API（O0） | 代码位置（SSA） | 代码位置（O0） | 主要效果 | 小白版理解（SSA vs O0） |
|---|---|---|---|---|---|---|---|
| `Program` | `visit_program` | `ir.Module(...)` | `ir.Module(...)` | `src/backend/llvm/llvm_code_generator_ssa.py:234` | `src/backend/llvm/llvm_code_generator.py:53` | 创建模块并遍历函数 | 两边都是“搭架子”，没本质差别 |
| `Function` | `visit_function` | `ir.FunctionType`, `ir.Function`, `IRBuilder` | `ir.FunctionType`, `ir.Function`, `IRBuilder` | `src/backend/llvm/llvm_code_generator_ssa.py:240` | `src/backend/llvm/llvm_code_generator.py:59` | 创建函数与入口块 | 两边都在“开函数 + 入口块” |
| `Block` | `visit_block` | 无（遍历子语句） | 无（遍历子语句） | `src/backend/llvm/llvm_code_generator_ssa.py:316` | `src/backend/llvm/llvm_code_generator.py:108` | 控制流结构在子语句里建 | 都只是“把里面的语句一个个处理” |
| `Declaration` | `visit_declaration` | `ir.Constant`（SSA 初始化值） | `alloca`, `store` | `src/backend/llvm/llvm_code_generator_ssa.py:323` | `src/backend/llvm/llvm_code_generator.py:115` | 初始化变量版本 | O0：先开内存盒子再放值；SSA：直接给一个值 |
| `Assignment` | `visit_assignment` | SSA 变量版本更新 | `store` | `src/backend/llvm/llvm_code_generator_ssa.py:347` | `src/backend/llvm/llvm_code_generator.py:132` | 生成新版本值 | O0：把值塞回内存；SSA：生成“新版本名字” |
| `IfStatement` | `visit_if_statement` | `append_basic_block`, `cbranch`, `phi` | `append_basic_block`, `cbranch` | `src/backend/llvm/llvm_code_generator_ssa.py:379` | `src/backend/llvm/llvm_code_generator.py:151` | 建立分支与合流 | SSA 会多一个 Phi，表示“从哪条路来的值” |
| `WhileStatement` | `visit_while_statement` | `append_basic_block`, `cbranch`, `phi` | `append_basic_block`, `cbranch` | `src/backend/llvm/llvm_code_generator_ssa.py:482` | `src/backend/llvm/llvm_code_generator.py:191` | 建立循环头/体/退出 | SSA 在循环头放 Phi，让值“回到下一轮” |
| `ReturnStatement` | `visit_return_statement` | `ret` / `ret_void` | `ret` / `ret_void` | `src/backend/llvm/llvm_code_generator_ssa.py:652` | `src/backend/llvm/llvm_code_generator.py:226` | 生成返回 | 没差别，都是“把结果返回” |
| `BinaryExpr` | `visit_binary_expr` | `add/sub/mul/sdiv/srem`, `icmp` | `add/sub/mul/sdiv/srem`, `icmp` | `src/backend/llvm/llvm_code_generator_ssa.py:663` | `src/backend/llvm/llvm_code_generator.py:237` | 生成算术/比较 | O0 先 load 再算；SSA 直接算“当前值” |
| `FunctionCall` | `visit_function_call` | `call` | `call` | `src/backend/llvm/llvm_code_generator_ssa.py:998` | `src/backend/llvm/llvm_code_generator.py:379` | 生成函数调用 | 没差别，都是“调用函数” |

**定位提示**：  
- SSA 后端实现：`src/backend/llvm/llvm_code_generator_ssa.py`  
- O0 后端实现：`src/backend/llvm/llvm_code_generator.py`  

**O0 对应位置已并入表格**，便于直接横向对照。  

### 10.6 小白版流程图：同一段语义在 O0 vs SSA 的“走法”

```mermaid
flowchart LR
    subgraph O0["O0（内存形式）"]
      A1[变量声明] --> A2[alloca 开内存盒子]
      A2 --> A3[store 放值进盒子]
      A3 --> A4[load 取值]
      A4 --> A5[算术/比较]
      A5 --> A6[store 写回盒子]
    end

    subgraph SSA["O1+（SSA 形式）"]
      B1[变量声明] --> B2[直接生成初值]
      B2 --> B3[算术/比较]
      B3 --> B4[新版本名字]
      B4 --> B5[Phi 合流/回边]
    end
```

**直觉解释**：  
- O0 更像“把东西放进盒子 → 再拿出来 → 再放回去”。  
- SSA 更像“每次算完就拿一个新名字，合流处用 Phi 选正确的那个”。  

### 10.7 小白版流程图：if/while 在 O0 vs SSA 的差异（带真实变量名 i/sum/x）

```mermaid
flowchart TB
  subgraph O0_IF["O0 的 if（取 mycode.cpp）"]
    O0I1[算条件: load i; i % 2 == 0] --> O0I2{分支}
    O0I2 --> O0I3[then: load sum/i; sum = sum + i; store sum]
    O0I2 --> O0I4[else: load sum/x; sum = sum + x; store sum]
    O0I3 --> O0I5[合流块 if_cont]
    O0I4 --> O0I5
  end

  subgraph SSA_IF["SSA 的 if（取 mycode.cpp）"]
    SI1[算条件: i.phi % 2 == 0] --> SI2{分支}
    SI2 --> SI3[then: sum.4 = sum.phi + i.phi]
    SI2 --> SI4[else: sum.5 = sum.phi + x.phi]
    SI3 --> SI5[Phi: sum.6 = phi(sum.4, sum.5)]
    SI4 --> SI5
  end
```

```mermaid
flowchart TB
  subgraph O0_WHILE["O0 的 while（取 mycode.cpp）"]
    O0W1[循环头: load i/n; i < n] --> O0W2{条件}
    O0W2 --> O0W3[循环体: 更新 sum/x/i 用 load+store]
    O0W3 --> O0W1
    O0W2 --> O0W4[退出: load sum 返回]
  end

  subgraph SSA_WHILE["SSA 的 while（取 mycode.cpp）"]
    SW1[循环头: i.phi/sum.phi/x.phi] --> SW2{条件 i.phi < 5}
    SW2 --> SW3[循环体: sum.6/x.2/i.2 新版本]
    SW3 --> SW1
    SW2 --> SW4[退出: ret sum.phi]
  end
```

**小白解释**：  
- O0 的分支/循环里，“变量动作”几乎都伴随 load/store。  
- SSA 的分支/循环里，“变量动作”变成“产生新版本 + Phi 选正确版本”。  

### 10.8 图中关键点的真实行号对照（可直接点开文件跳转）

**SSA 版（`tests/mycode_O1.ll`）**  
- 循环头 `while_cond`：`tests/mycode_O1.ll:11`  
- `i.phi / sum.phi / x.phi`：`tests/mycode_O1.ll:12`、`tests/mycode_O1.ll:13`、`tests/mycode_O1.ll:14`  
- if 条件 `i.phi % 2 == 0`：`tests/mycode_O1.ll:18`、`tests/mycode_O1.ll:19`  
- if 合流 Phi `sum.6 = phi(...)`：`tests/mycode_O1.ll:40`  
- 循环回边 `x.2 / i.2`：`tests/mycode_O1.ll:41`、`tests/mycode_O1.ll:42`  
- 退出返回 `ret sum.phi`：`tests/mycode_O1.ll:22`  

**O0 版（`tests/mycode_O0.ll`）**  
- 循环头 `while_test`：`tests/mycode_O0.ll:19`  
- 条件计算 `i < n`：`tests/mycode_O0.ll:20`、`tests/mycode_O0.ll:21`、`tests/mycode_O0.ll:22`  
- if 条件 `i % 2 == 0`：`tests/mycode_O0.ll:25`、`tests/mycode_O0.ll:26`、`tests/mycode_O0.ll:27`  
- then 分支更新 `sum = sum + i`：`tests/mycode_O0.ll:33`～`tests/mycode_O0.ll:36`  
- else 分支更新 `sum = sum + x`：`tests/mycode_O0.ll:39`～`tests/mycode_O0.ll:42`  
- 循环回边更新 `x/i`：`tests/mycode_O0.ll:45`～`tests/mycode_O0.ll:50`  
- 退出返回 `ret sum`：`tests/mycode_O0.ll:30`～`tests/mycode_O0.ll:31`  

---

## 11. 中端与后端如何互动（更细节版）

### 11.1 中端“输出物”的真实形态

中端执行完后，没有产生“新的 IR 文件”，而是**直接在 AST 上改写节点**。  
例如 `tests/mycode.cpp` 中：  
- 常量传播让 `n=5` 进入比较表达式  
- AST 里的 `Identifier(n)` 被替换为 `Literal(5)`  

这些改写都发生在 AST 节点对象内部。  

### 11.2 后端如何消费这些 AST 改写

后端遍历 AST（Visitor 模式）时：  
- 看到 `Literal(5)` 就生成 `ir.Constant(i32, 5)`  
- 看到 `BinaryExpr('<', i, n)` 但 n 已被常量替换  
  → 最终生成 `icmp slt i32 %i.phi, 5`  

这就是为什么你能在 `tests/mycode_O1.ll` 中直接看到常量 `5`。  

### 11.3 O0 vs O1 的互动差异（但接口相同）

接口层面：  
- 中端始终输出 AST  
- 后端始终输入 AST  

差异只体现在：  
- O0：`LLVMCodeGenerator` 生成 alloca/load/store  
- O1+：`LLVMCodeGeneratorSSA` 生成 SSA + Phi  

换句话说：  
> “中端看不到后端细节，后端只关心 AST 长什么样。”  

### 11.4 LLVM IR 级优化为何没介入互动

- 项目确实有 LLVM IR 级分析与 Mem2Reg（`src/passes/mem2reg.py`），但 `compiler.py` 不调用它。  
- 所以真实编译路径仍然是：  
> AST 优化 → 直接生成 LLVM IR  

---

## 12. “下降到汇编”在本项目中的现实情况

当前代码仅生成 `.ll`，没有直接调用 LLVM 的后端（`llc`）或 `clang` 输出汇编。  
如果要从 LLVM IR 继续生成汇编，需要额外的外部工具链步骤，这不在本项目实现范围内。  

---

## 13. 你要求的“全链路”视角：哪些是现实，哪些是教学

你要求描述的链路为：
> 源码 → AST → 内存 IR → SSA IR → 优化 → SSA 析构 → LLVM IR → llvm-lite 降到汇编

结合真实代码，这条链路在本项目中**只有部分成立**：

✅ **真实存在**：
- 源码 → AST（ANTLR + ASTBuilder）
- AST → 优化（AST Pass）
- AST → LLVM IR（O0 内存形式 / O1+ SSA 形式）
- 输出 `.ll`

⚠️ **存在但不接入主流程**：
- LLVM IR 级 Mem2Reg（可把 O0 内存 IR 提升到 SSA）
- LLVM IR 级 CFG / Dominator Tree 分析

⚠️ **仅教学模块存在**：
- SSA 构造与 SSA 析构（在 `tutorial/` 自定义 IR 中实现）

❌ **当前未实现**：
- “llvm-lite 下降到汇编”在代码中没有实现。当前只生成 LLVM IR；要到汇编需要外部 LLVM 工具链（如 `llc` 或 `clang`）。

**结论**：
- 实际编译器：**AST 优化 + LLVM IR 生成**。
- 完整 SSA 构造/析构流程：**tutorial/ 教学系统**。

---

## 14. 关键代码位置索引（方便深入阅读）

- 编译入口：`compiler.py`
- AST 构建：`src/frontend/parser/ast_builder.py`
- AST 节点：`src/frontend/ast/ast_nodes.py`
- Pass 管理：`src/passes/base_pass.py`
- AST 优化：`src/passes/*.py`
- LLVM O0 生成器：`src/backend/llvm/llvm_code_generator.py`
- LLVM SSA 生成器：`src/backend/llvm/llvm_code_generator_ssa.py`
- LLVM IR 级分析/优化（可选）：`src/passes/cfg_analysis.py`, `src/passes/dominator_tree.py`, `src/passes/mem2reg.py`
- 分析系统：`src/analysis/*.py`
- 教学 SSA 构造/析构：`tutorial/ssa_construction.py`, `tutorial/ssa_destruction.py`

---

## 15. 可靠性与限制（实话实说）

1) **优化是 AST 级别**：并不等同于 SSA/IR 级优化，很多高级优化未实现。
2) **SSA 生成是“直接生成 LLVM IR”**：没有中间 IR 层，也没有统一的 SSA 构造 pass。
3) **SSA 析构不在编译主流程**：只在 `tutorial/` 自定义 IR 系统里存在。
4) **O0 与 O1 的 IR 风格完全不同**：对比时需注意“变量是地址还是值”。
5) **分析系统是静态分析**：不参与优化，仅用于报告输出。

---

## 16. 结语（给初学者的理解路径）

如果你只想“快速理解项目在做什么”，建议按下面顺序阅读：
1) `compiler.py`：整体流程
2) `ast_builder.py` + `ast_nodes.py`：前端结构
3) `llvm_code_generator.py`：O0 内存 IR
4) `llvm_code_generator_ssa.py`：SSA IR 与 Phi
5) `src/passes/*.py`：优化如何改写 AST
6) `tutorial/`：完整 SSA 构造与析构（教学视角）

到这里，你已经能够理解：
- 源码如何变成 AST
- AST 如何被优化
- LLVM IR 如何生成
- SSA 版本化与 Phi 如何产生
- 哪些步骤是“真实编译器在做的”，哪些是“教学辅助”
