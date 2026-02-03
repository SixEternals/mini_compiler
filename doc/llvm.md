# LLVM-lite 后端使用与中端-后端交互分析

## 1. 后端入口与整体流水线

项目使用 llvmlite (文档中称 LLVM-lite) 生成 LLVM IR，后端入口在编译主流程中完成：

- 编译流程：解析得到 AST -> 中端 Pass 作用于 AST -> 选择 LLVM 后端生成器 -> 输出 LLVM IR 文件。
  - 见 `compiler.py:65` 开始的主流程，Phase 1 解析 AST，Phase 2 运行优化 Pass，Phase 3 生成 LLVM IR，Phase 5 写文件。`compiler.py:65`
  - O0 使用内存形式代码生成器 `LLVMCodeGenerator`，O1+ 使用 SSA 生成器 `LLVMCodeGeneratorSSA`。`compiler.py:168`

**中端-后端交互的关键点**：中端 Pass 的输入/输出是 AST，后端代码生成器直接遍历（visitor）AST 并生成 LLVM IR。即“中端优化后的 AST”是后端的输入接口。

## 2. 中端（AST 级）与后端接口

### 2.1 Pass 管理与 AST 变换

- Pass 管理器通过 `PassManager.run_passes(ast)` 串行执行优化 Pass，每个 Pass 接收 AST 并返回新的 AST。`src/passes/base_pass.py:1`
- 以常量传播为例，Pass 内部通过 AST visitor 替换/改写节点（如用 Literal 替换 Identifier）。`src/passes/constant_propagation.py:1`

**结论**：中端所有优化均发生在 AST 层面；后端只负责将优化后的 AST 转成 LLVM IR，不关心中端内部的分析状态。

### 2.2 中端与后端的连接点

- AST 在完成中端优化后，直接传入后端：`code_generator.generate(ast)`。`compiler.py:179`
- 后端生成器内部通过 `ast.accept(self)` 分派到各 AST 节点的 visit_* 方法。`src/backend/llvm/llvm_code_generator.py:36`，`src/backend/llvm/llvm_code_generator_ssa.py:61`

**交互形态**：中端 -> 后端 的“协议”就是 AST 节点接口和字段结构（如 `Function`, `Block`, `Declaration`, `Assignment` 等）。

## 3. LLVM-lite 后端实现（llvmlite.ir）

### 3.1 非 SSA 后端（基于内存）

- 后端类：`LLVMCodeGenerator`，使用 `llvmlite.ir` 构建模块、函数、IRBuilder。`src/backend/llvm/llvm_code_generator.py:1`
- 变量策略：为局部变量分配 `alloca`，赋值使用 `store`，取值使用 `load`。`src/backend/llvm/llvm_code_generator.py:114`
- 控制流：`if/while` 通过创建基本块并生成 `cbranch/branch`。`src/backend/llvm/llvm_code_generator.py:150`

**与中端关系**：该生成器直接遍历 AST 表达式与语句节点，逐一翻译为 llvmlite IR；中端优化只影响 AST 结构/常量结果，不改变后端接口。

### 3.2 SSA 后端（直接生成 SSA 形式 IR）

- 后端类：`LLVMCodeGeneratorSSA`，在后端内部维护变量版本和 phi 插入逻辑。`src/backend/llvm/llvm_code_generator_ssa.py:1`
- 变量版本化：`var_versions` / `var_map` / `current_var_map` 管理 SSA 版本。`src/backend/llvm/llvm_code_generator_ssa.py:15`
- if/else 合流处：在 merge block 插入 phi 节点，更新变量新版本。`src/backend/llvm/llvm_code_generator_ssa.py:378` 与 `src/backend/llvm/llvm_code_generator_ssa.py:1040`
- while 循环：在测试块创建 phi，回边更新 incoming 值，保持 SSA 形式。`src/backend/llvm/llvm_code_generator_ssa.py:481`

**与中端关系**：SSA 版本生成器依赖 AST 的控制流结构（if/while）来决定基本块划分与 phi 插入位置；中端对 AST 的结构性改写会直接影响 SSA 的块结构与 phi 布局。

### 3.3 CFG / Dataflow 可视化输出（后端附加能力）

- SSA 生成器在生成 IR 时同步记录 CFG 和数据流图节点/边，可输出 DOT 文件。`src/backend/llvm/llvm_code_generator_ssa.py:32`
- 编译主流程在检测到 `generate_cfg_dot/generate_dataflow_dot` 时输出 DOT 文件。`compiler.py:194`

**与中端关系**：DOT 图展示的是后端根据 AST 生成的控制流/数据流结构，属于后端输出的可视化产物。

## 4. LLVM IR 级“中端/后端”交互（目前未接入主流程）

项目内还实现了 LLVM IR 级的 Mem2Reg（将内存形式 IR 提升到 SSA），使用 llvmlite IR + CFG + 支配树分析：

- Mem2Reg Pass 主入口：`Mem2RegPass.run(module)`，遍历 llvmlite 的 `ir.Module`。`src/passes/mem2reg.py:1`
- 依赖的 CFG/支配树分析分别在 `CFGAnalysisPass` 与 `DominatorTreePass`。`src/passes/cfg_analysis.py:1`，`src/passes/dominator_tree.py:1`
- 编译主流程中注释说明：SSA 生成器已直接生成 SSA，不再需要 mem2reg。`compiler.py:182`

**结论**：LLVM IR 级别的优化/分析存在，但目前未在主流程中调用；现实主流程中的“中端”仍是 AST 级 Pass，而 LLVM IR 级 pass 属于可选后端增强。

## 5. 交互小结（中端-后端）

- 中端输入/输出为 AST，后端以 AST 为唯一输入接口并生成 llvmlite IR。`compiler.py:73`
- 不同优化等级影响选择哪个后端（内存 vs SSA），但不改变中端与后端的交互方式。`compiler.py:171`
- SSA 后端对 AST 的控制流节点敏感，控制流结构决定 phi 插入和基本块布局。`src/backend/llvm/llvm_code_generator_ssa.py:378`

