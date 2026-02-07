# Mermaid 图汇总（用于论文插图）

## 图4-1 词法分析流程
```mermaid
flowchart LR
    A[源代码字符流] --> B[SysYLexer]
    B --> C[Token 流]
    C --> D[SysYParser]
```

## 图4-3 语法分析流程示意
```mermaid
flowchart LR
    A[Token 流] --> B[ANTLR4 解析器]
    B --> C[解析树 Parse Tree]
    C --> D[ASTBuilder 访问器]
```

## 图4-5 AST 节点类层次结构（简化）
```mermaid
classDiagram
    class ASTNode
    class Program
    class Function
    class Param
    class Block
    class Declaration
    class Assignment
    class IfStatement
    class WhileStatement
    class ReturnStatement   
    class Expression
    class BinaryExpr
    class UnaryExpr
    class Identifier
    class Literal
    class StringLiteral
    class FunctionCall

    ASTNode <|-- Program
    ASTNode <|-- Function
    ASTNode <|-- Param
    ASTNode <|-- Block
    ASTNode <|-- Declaration
    ASTNode <|-- Assignment
    ASTNode <|-- IfStatement
    ASTNode <|-- WhileStatement
    ASTNode <|-- ReturnStatement
    ASTNode <|-- Expression
    Expression <|-- BinaryExpr
    Expression <|-- UnaryExpr
    Expression <|-- Identifier
    Expression <|-- Literal
    Expression <|-- StringLiteral
    Expression <|-- FunctionCall
```

## 图5-1 Pass 管道结构
```mermaid
flowchart LR
    A[AST] --> B[PassManager]
    B --> C[常量传播]
    C --> D[CSE]
    D --> E[常量折叠]
    E --> F[死代码消除]
    F --> G[优化后 AST]
```

## 图5-2 常量传播流程
```mermaid
flowchart TD
    A[遍历 AST] --> B{声明/赋值右值为常量?}
    B -- 是 --> C[记录变量→常量]
    B -- 否 --> D[清除变量映射]
    A --> E{遇到标识符引用?}
    E -- 是且命中映射 --> F[替换为字面量]
    A --> G{进入 while?}
    G -- 是 --> H["清空映射(保守)"]
```

## 图5-3 CSE 两阶段流程
```mermaid
flowchart TD
    A[阶段一：遍历 AST] --> B[计算表达式结构哈希]
    B --> C[统计出现次数]
    C --> D[标记重复表达式]
    D --> E[阶段二：再次遍历]
    E --> F{是否重复表达式?}
    F -- 是 --> G[创建临时变量并插入声明]
    G --> H[用临时变量替换]
    F -- 否 --> I[保持原表达式]
```

## 图5-4 不同优化级别的默认顺序
```mermaid
flowchart LR
    subgraph O1
        A1[常量传播] --> A2[CSE] --> A3[常量折叠] --> A4[死代码消除]
    end
    subgraph O2
        B1[常量传播] --> B2[CSE] --> B3[常量折叠] --> B4[死代码消除] --> B5[GVN]
    end
    subgraph O3
        C1[常量传播] --> C2[CSE] --> C3[常量折叠] --> C4[死代码消除] --> C5[GVN] --> C6[LICM] --> C7[循环展开] --> C8[循环融合]
    end
```

## 图6-1 SSA 生成策略对比
```mermaid
flowchart LR
    A[AST] --> B{策略选择}
    B -- 传统策略 --> C[生成内存形式 IR]
    C --> D[mem2reg 转换]
    D --> E[SSA 形式 IR]
    B -- 直接生成 --> F[直接生成 SSA 形式 IR]
```

## 图6-2 变量版本演化示意
```mermaid
stateDiagram-v2
    [*] --> v0
    v0 --> v1: 赋值
    v1 --> v2: 再次赋值
    v2 --> v3: 再次赋值
```

## 图6-3 Phi 节点插入流程
```mermaid
flowchart TD
    A[合流块] --> B[比较前驱块变量版本]
    B --> C{值是否不同?}
    C -- 是 --> D[插入 Phi 节点]
    D --> E[更新当前映射]
    C -- 否 --> F[保持原值]
```

## 图6-4 If-Else 的 SSA 合流示意
```mermaid
flowchart TD
    A[entry] --> B{cond}
    B -- true --> C[then]
    B -- false --> D[else]
    C --> E[merge]
    D --> E[merge]
    E --> F[Phi 合并]
```

## 图6-5 While 的 SSA 控制流示意
```mermaid
flowchart TD
    A[entry] --> B[test]
    B -- true --> C[body]
    C --> B
    B -- false --> D[exit]
    B --> E[Phi at test]
```
