# AST 节点设计与实现说明

## 1. AST 节点设计原理

AST (Abstract Syntax Tree，抽象语法树) 是编译器前端的核心数据结构，用于表示源代码的语法结构。本项目的 AST 节点设计遵循以下原则：

### 1.1 基于语法结构的节点设计

每个 AST 节点对应 SysY 语言中的一种语法结构，节点的参数设计直接反映了该语法结构的组成部分。例如：
- `Function` 节点对应函数定义，包含返回类型、函数名、参数列表和函数体
- `IfStatement` 节点对应 if 语句，包含条件表达式、then 分支和可选的 else 分支
- `BinaryExpr` 节点对应二元表达式，包含操作符、左操作数和右操作数

### 1.2 访问者模式

所有 AST 节点都继承自 `ASTNode` 基类，并实现了 `accept` 方法，支持访问者模式。这种设计使得：
- 遍历和处理 AST 更加灵活
- 可以在不修改节点结构的情况下添加新的处理逻辑
- 便于实现各种编译器 Pass，如优化、代码生成等

### 1.3 参数设计原则

每个节点的参数设计遵循以下原则：
1. **完整性**：包含表示该语法结构所需的所有信息
2. **最小化**：只包含必要的信息，避免冗余
3. **类型安全**：参数类型明确，便于后续处理
4. **层次结构**：通过组合较小的节点来表示复杂的语法结构

## 2. 节点详细说明

### 2.1 基础节点

#### ASTNode (基础类)

```python
class ASTNode:
    def __init__(self, line=None, col=None):
        self.line = line
        self.col = col
    
    def accept(self, visitor):
        raise NotImplementedError("Subclasses must implement accept method")
```

**参数说明**：
- `line`：节点在源代码中的行号（可选）
- `col`：节点在源代码中的列号（可选）

**设计原因**：
- 行号和列号信息用于错误定位和调试
- 作为所有 AST 节点的基类，提供统一的接口

### 2.2 程序结构节点

#### Program (程序节点)

```python
class Program(ASTNode):
    def __init__(self, functions):
        super().__init__()
        self.functions = functions
```

**参数说明**：
- `functions`：函数列表，表示程序中定义的所有函数

**设计原因**：
- SysY 程序由一系列函数定义组成
- 函数是程序的基本组成单元

#### Function (函数节点)

```python
class Function(ASTNode):
    def __init__(self, return_type, name, params, body):
        super().__init__()
        self.return_type = return_type
        self.name = name
        self.params = params
        self.body = body
```

**参数说明**：
- `return_type`：返回类型（如 'int' 或 'void'）
- `name`：函数名
- `params`：参数列表
- `body`：函数体（Block 节点）

**设计原因**：
- 函数定义包含返回类型、函数名、参数列表和函数体
- 这些信息是函数调用和代码生成所必需的

#### Param (参数节点)

```python
class Param(ASTNode):
    def __init__(self, param_type, name):
        super().__init__()
        self.param_type = param_type
        self.name = name
```

**参数说明**：
- `param_type`：参数类型
- `name`：参数名

**设计原因**：
- 函数参数包含类型和名称信息
- 这些信息用于函数调用时的参数类型检查和代码生成

#### Block (块节点)

```python
class Block(ASTNode):
    def __init__(self, statements):
        super().__init__()
        self.statements = statements
```

**参数说明**：
- `statements`：语句列表，表示块中包含的所有语句

**设计原因**：
- 代码块由一系列语句组成
- 块节点用于表示函数体、if 语句分支、循环体等

### 2.3 语句节点

#### Declaration (声明节点)

```python
class Declaration(ASTNode):
    def __init__(self, var_type, name, init_expr=None):
        super().__init__()
        self.var_type = var_type
        self.name = name
        self.init_expr = init_expr
```

**参数说明**：
- `var_type`：变量类型
- `name`：变量名
- `init_expr`：初始化表达式（可选）

**设计原因**：
- 变量声明包含类型、名称和可选的初始化表达式
- 初始化表达式是可选的，反映了 SysY 语言的语法规则

#### Assignment (赋值节点)

```python
class Assignment(ASTNode):
    def __init__(self, target, expr):
        super().__init__()
        self.target = target
        self.expr = expr
```

**参数说明**：
- `target`：赋值目标（通常是 Identifier 节点）
- `expr`：赋值表达式

**设计原因**：
- 赋值语句由目标和表达式组成
- 目标通常是变量名，表达式是要赋的值

#### IfStatement (If 语句节点)

```python
class IfStatement(ASTNode):
    def __init__(self, condition, then_branch, else_branch=None):
        super().__init__()
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch
```

**参数说明**：
- `condition`：条件表达式
- `then_branch`：then 分支（Block 节点）
- `else_branch`：else 分支（Block 节点，可选）

**设计原因**：
- if 语句包含条件、then 分支和可选的 else 分支
- else 分支是可选的，反映了 SysY 语言的语法规则

#### WhileStatement (While 语句节点)

```python
class WhileStatement(ASTNode):
    def __init__(self, condition, body):
        super().__init__()
        self.condition = condition
        self.body = body
```

**参数说明**：
- `condition`：循环条件表达式
- `body`：循环体（Block 节点）

**设计原因**：
- while 语句包含条件和循环体
- 这些信息是生成循环代码所必需的

#### ReturnStatement (Return 语句节点)

```python
class ReturnStatement(ASTNode):
    def __init__(self, expr=None):
        super().__init__()
        self.expr = expr
```

**参数说明**：
- `expr`：返回表达式（可选）

**设计原因**：
- return 语句可以包含返回表达式（对于非 void 函数）
- 对于 void 函数，返回表达式是可选的

### 2.4 表达式节点

#### Expression (表达式基类)

```python
class Expression(ASTNode):
    pass
```

**设计原因**：
- 作为所有表达式节点的基类
- 提供统一的类型标识，便于类型检查

#### BinaryExpr (二元表达式节点)

```python
class BinaryExpr(Expression):
    def __init__(self, op, left, right):
        super().__init__()
        self.op = op
        self.left = left
        self.right = right
```

**参数说明**：
- `op`：操作符（如 '+', '-', '*', '/' 等）
- `left`：左操作数（Expression 节点）
- `right`：右操作数（Expression 节点）

**设计原因**：
- 二元表达式由操作符和两个操作数组成
- 这些信息是计算表达式值所必需的

#### UnaryExpr (一元表达式节点)

```python
class UnaryExpr(Expression):
    def __init__(self, op, expr):
        super().__init__()
        self.op = op
        self.expr = expr
```

**参数说明**：
- `op`：操作符（如 '-', '!' 等）
- `expr`：操作数（Expression 节点）

**设计原因**：
- 一元表达式由操作符和一个操作数组成
- 这些信息是计算表达式值所必需的

#### Identifier (标识符节点)

```python
class Identifier(Expression):
    def __init__(self, name):
        super().__init__()
        self.name = name
```

**参数说明**：
- `name`：标识符名称

**设计原因**：
- 标识符是变量名、函数名等的表示
- 名称是标识符的核心信息

#### Literal (字面量节点)

```python
class Literal(Expression):
    def __init__(self, value, value_type='int'):
        super().__init__()
        self.value = value
        self.value_type = value_type
```

**参数说明**：
- `value`：字面量值
- `value_type`：值类型（默认为 'int'）

**设计原因**：
- 字面量包含值和类型信息
- 类型信息用于类型检查和代码生成

#### StringLiteral (字符串字面量节点)

```python
class StringLiteral(Expression):
    def __init__(self, value):
        super().__init__()
        self.value = value  # 包含引号的完整字符串
```

**参数说明**：
- `value`：字符串值（包含引号）

**设计原因**：
- 字符串字面量是一种特殊的字面量类型
- 包含引号的完整字符串便于后续处理

#### FunctionCall (函数调用节点)

```python
class FunctionCall(Expression):
    def __init__(self, name, args):
        super().__init__()
        self.name = name
        self.args = args
```

**参数说明**：
- `name`：函数名（Identifier 节点）
- `args`：参数列表（Expression 节点列表）

**设计原因**：
- 函数调用包含函数名和参数列表
- 这些信息是生成函数调用代码所必需的

## 2. AST 节点与语法结构的对应关系

### 2.1 程序结构对应关系

| 语法结构 | AST 节点 | 节点参数 |
|---------|---------|--------|
| 程序 | Program | functions (函数列表) |
| 函数定义 | Function | return_type, name, params, body |
| 函数参数 | Param | param_type, name |
| 代码块 | Block | statements (语句列表) |

### 2.2 语句对应关系

| 语法结构 | AST 节点 | 节点参数 |
|---------|---------|--------|
| 变量声明 | Declaration | var_type, name, init_expr (可选) |
| 赋值语句 | Assignment | target, expr |
| if 语句 | IfStatement | condition, then_branch, else_branch (可选) |
| while 语句 | WhileStatement | condition, body |
| return 语句 | ReturnStatement | expr (可选) |

### 2.3 表达式对应关系

| 语法结构 | AST 节点 | 节点参数 |
|---------|---------|--------|
| 二元表达式 | BinaryExpr | op, left, right |
| 一元表达式 | UnaryExpr | op, expr |
| 标识符 | Identifier | name |
| 整型字面量 | Literal | value, value_type='int' |
| 字符串字面量 | StringLiteral | value |
| 函数调用 | FunctionCall | name, args |

## 3. AST 节点的使用场景

### 3.1 语法分析

在语法分析阶段，ANTLR4 生成的解析器会根据源代码构建 AST：
- 解析函数定义时创建 Function 节点
- 解析 if 语句时创建 IfStatement 节点
- 解析表达式时创建相应的表达式节点

### 3.2 语义分析

在语义分析阶段，访问者会遍历 AST 进行类型检查、变量作用域分析等：
- 检查函数参数类型是否正确
- 检查变量是否已声明
- 检查表达式类型是否匹配

### 3.3 优化 Pass

在优化阶段，各种 Pass 会遍历和修改 AST：
- 常量折叠 Pass 会将常量表达式替换为字面量
- 公共子表达式消除 Pass 会识别并消除重复的表达式
- 死代码消除 Pass 会移除未使用的变量和语句

### 3.4 代码生成

在代码生成阶段，LLVM 代码生成器会遍历 AST 生成 LLVM IR：
- 为函数定义生成函数声明和函数体
- 为表达式生成计算指令
- 为控制流语句生成分支和跳转指令

## 4. 设计总结

本项目的 AST 节点设计具有以下特点：

1. **直观性**：节点结构直接反映语法结构，易于理解和维护
2. **完整性**：涵盖了 SysY 语言的所有核心语法结构
3. **灵活性**：支持访问者模式，便于添加新的处理逻辑
4. **可扩展性**：可以轻松添加新的节点类型以支持语言扩展

通过合理的 AST 节点设计，编译器前端能够准确表示源代码的语法结构，为后续的语义分析、优化和代码生成提供坚实的基础。