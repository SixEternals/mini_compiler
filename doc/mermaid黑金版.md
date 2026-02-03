# Mermaid 图黑白金风格转换版

## 🎨 **已转换：所有图都应用黑白金配色**

---

## **图4-1 词法分析流程（黑白金版）**
```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {
    'primaryColor': '#000000',
    'primaryTextColor': '#ffffff',
    'primaryBorderColor': '#FFD700',
    'lineColor': '#FFD700',
    'edgeLabelBackground': '#000000',
    'fontFamily': 'Arial, sans-serif'
}}}%%
flowchart LR
    A[源代码字符流] --> B[SysYLexer]
    B --> C[Token 流]
    C --> D[SysYParser]
    
    style A fill:#000000,stroke:#FFD700,stroke-width:2px,color:#ffffff
    style B fill:#1a1a1a,stroke:#FFD700,stroke-width:2px,color:#ffffff
    style C fill:#000000,stroke:#FFD700,stroke-width:2px,color:#FFD700
    style D fill:#1a1a1a,stroke:#FFD700,stroke-width:2px,color:#ffffff
```

---

## **图4-3 语法分析流程示意（黑白金版）**
```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {
    'primaryColor': '#000000',
    'primaryTextColor': '#ffffff',
    'primaryBorderColor': '#FFD700',
    'lineColor': '#FFD700',
    'edgeLabelBackground': '#000000',
    'fontFamily': 'Arial, sans-serif'
}}}%%
flowchart LR
    A[Token 流] --> B[ANTLR4 解析器]
    B --> C[解析树 Parse Tree]
    C --> D[ASTBuilder 访问器]
    
    style A fill:#000000,stroke:#FFD700,stroke-width:2px,color:#ffffff
    style B fill:#1a1a1a,stroke:#FFD700,stroke-width:2px,color:#ffffff
    style C fill:#000000,stroke:#FFD700,stroke-width:2px,color:#FFD700
    style D fill:#1a1a1a,stroke:#FFD700,stroke-width:2px,color:#ffffff
```

---

## **图4-5 AST 节点类层次结构（黑白金版）**
```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {
    'primaryColor': '#000000',
    'primaryTextColor': '#ffffff',
    'primaryBorderColor': '#FFD700',
    'lineColor': '#FFD700',
    'edgeLabelBackground': '#000000',
    'fontFamily': 'Arial, sans-serif'
}}}%%
classDiagram
    class ASTNode {
        <<abstract>>
        +accept(visitor)
    }
    class Program
    class Function
    class Param
    class Block
    class Declaration
    class Assignment
    class IfStatement
    class WhileStatement
    class ReturnStatement
    class Expression {
        <<abstract>>
    }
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
    
    %% 样式定义
    classDef abstractNode fill:#000000,stroke:#FFD700,stroke-width:2px,color:#FFD700
    classDef concreteNode fill:#1a1a1a,stroke:#FFD700,stroke-width:1px,color:#ffffff
    classDef expressionNode fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    
    class ASTNode,Expression abstractNode
    class Program,Function,Param,Block,Declaration,Assignment,IfStatement,WhileStatement,ReturnStatement concreteNode
    class BinaryExpr,UnaryExpr,Identifier,Literal,StringLiteral,FunctionCall expressionNode
```

---

## **图5-1 Pass 管道结构（黑白金版）**
```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {
    'primaryColor': '#000000',
    'primaryTextColor': '#ffffff',
    'primaryBorderColor': '#FFD700',
    'lineColor': '#FFD700',
    'edgeLabelBackground': '#000000',
    'fontFamily': 'Arial, sans-serif'
}}}%%
flowchart LR
    A[AST] --> B[PassManager]
    B --> C[常量传播]
    C --> D[CSE]
    D --> E[常量折叠]
    E --> F[死代码消除]
    F --> G[优化后 AST]
    
    style A fill:#000000,stroke:#FFD700,stroke-width:2px,color:#ffffff
    style B fill:#1a1a1a,stroke:#FFD700,stroke-width:2px,color:#FFD700
    style C fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style D fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style E fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style F fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style G fill:#000000,stroke:#FFD700,stroke-width:2px,color:#FFD700
```

---

## **图5-2 常量传播流程（黑白金版）**
```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {
    'primaryColor': '#000000',
    'primaryTextColor': '#ffffff',
    'primaryBorderColor': '#FFD700',
    'lineColor': '#FFD700',
    'edgeLabelBackground': '#000000',
    'fontFamily': 'Arial, sans-serif'
}}}%%
flowchart TD
    A[遍历 AST] --> B{声明/赋值右值为常量?}
    B -- 是 --> C[记录变量→常量]
    B -- 否 --> D[清除变量映射]
    A --> E{遇到标识符引用?}
    E -- 是且命中映射 --> F[替换为字面量]
    A --> G{进入 while?}
    G -- 是 --> H["清空映射(保守)"]
    
    style A fill:#000000,stroke:#FFD700,stroke-width:2px,color:#ffffff
    style B fill:#1a1a1a,stroke:#FFD700,stroke-width:2px,color:#FFD700,stroke-dasharray: 5 5
    style C fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style D fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style E fill:#1a1a1a,stroke:#FFD700,stroke-width:2px,color:#FFD700,stroke-dasharray: 5 5
    style F fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style G fill:#1a1a1a,stroke:#FFD700,stroke-width:2px,color:#FFD700,stroke-dasharray: 5 5
    style H fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
```

---

## **图5-3 CSE 两阶段流程（黑白金版）**
```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {
    'primaryColor': '#000000',
    'primaryTextColor': '#ffffff',
    'primaryBorderColor': '#FFD700',
    'lineColor': '#FFD700',
    'edgeLabelBackground': '#000000',
    'fontFamily': 'Arial, sans-serif'
}}}%%
flowchart TD
    A[阶段一：遍历 AST] --> B[计算表达式结构哈希]
    B --> C[统计出现次数]
    C --> D[标记重复表达式]
    D --> E[阶段二：再次遍历]
    E --> F{是否重复表达式?}
    F -- 是 --> G[创建临时变量并插入声明]
    G --> H[用临时变量替换]
    F -- 否 --> I[保持原表达式]
    
    style A fill:#000000,stroke:#FFD700,stroke-width:2px,color:#ffffff
    style B fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style C fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style D fill:#000000,stroke:#FFD700,stroke-width:2px,color:#FFD700
    style E fill:#000000,stroke:#FFD700,stroke-width:2px,color:#ffffff
    style F fill:#1a1a1a,stroke:#FFD700,stroke-width:2px,color:#FFD700,stroke-dasharray: 5 5
    style G fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style H fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style I fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
```

---

## **图5-4 不同优化级别的默认顺序（黑白金版）**
```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {
    'primaryColor': '#000000',
    'primaryTextColor': '#ffffff',
    'primaryBorderColor': '#FFD700',
    'lineColor': '#FFD700',
    'edgeLabelBackground': '#000000',
    'fontFamily': 'Arial, sans-serif'
}}}%%
flowchart LR
    subgraph O1["O1级别"]
        A1[常量传播] --> A2[CSE] --> A3[常量折叠] --> A4[死代码消除]
    end
    subgraph O2["O2级别"]
        B1[常量传播] --> B2[CSE] --> B3[常量折叠] --> B4[死代码消除] --> B5[GVN]
    end
    subgraph O3["O3级别"]
        C1[常量传播] --> C2[CSE] --> C3[常量折叠] --> C4[死代码消除] --> C5[GVN] --> C6[LICM] --> C7[循环展开] --> C8[循环融合]
    end
    
    style O1 fill:#1a1a1a,stroke:#FFD700,stroke-width:2px,color:#ffffff
    style O2 fill:#1a1a1a,stroke:#FFD700,stroke-width:2px,color:#ffffff
    style O3 fill:#1a1a1a,stroke:#FFD700,stroke-width:2px,color:#ffffff
    
    style A1,B1,C1 fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style A2,B2,C2 fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style A3,B3,C3 fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style A4,B4,C4 fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style B5,C5 fill:#333333,stroke:#FFD700,stroke-width:1px,color:#FFD700
    style C6,C7,C8 fill:#333333,stroke:#FFD700,stroke-width:1px,color:#FFD700
```

---

## **图6-1 SSA 生成策略对比（黑白金版）**
```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {
    'primaryColor': '#000000',
    'primaryTextColor': '#ffffff',
    'primaryBorderColor': '#FFD700',
    'lineColor': '#FFD700',
    'edgeLabelBackground': '#000000',
    'fontFamily': 'Arial, sans-serif'
}}}%%
flowchart LR
    A[AST] --> B{策略选择}
    B -- 传统策略 --> C[生成内存形式 IR]
    C --> D[mem2reg 转换]
    D --> E[SSA 形式 IR]
    B -- 直接生成 --> F[直接生成 SSA 形式 IR]
    
    style A fill:#000000,stroke:#FFD700,stroke-width:2px,color:#ffffff
    style B fill:#1a1a1a,stroke:#FFD700,stroke-width:2px,color:#FFD700,stroke-dasharray: 5 5
    style C fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style D fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style E fill:#000000,stroke:#FFD700,stroke-width:2px,color:#FFD700
    style F fill:#000000,stroke:#FFD700,stroke-width:3px,color:#FFD700
```

---

## **图6-2 变量版本演化示意（黑白金版）**
```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {
    'primaryColor': '#000000',
    'primaryTextColor': '#ffffff',
    'primaryBorderColor': '#FFD700',
    'lineColor': '#FFD700',
    'edgeLabelBackground': '#000000',
    'fontFamily': 'Arial, sans-serif'
}}}%%
stateDiagram-v2
    [*] --> v0
    v0 --> v1: 赋值
    v1 --> v2: 再次赋值
    v2 --> v3: 再次赋值
    
    state v0 {
        [*] --> 变量x初始版本
    }
    state v1 {
        [*] --> x1 = 值
    }
    state v2 {
        [*] --> x2 = 值
    }
    state v3 {
        [*] --> x3 = 值
    }
    
    note right of v3
        SSA形式：每个版本
        只赋值一次
    end note
```

---

## **图6-3 Phi 节点插入流程（黑白金版）**
```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {
    'primaryColor': '#000000',
    'primaryTextColor': '#ffffff',
    'primaryBorderColor': '#FFD700',
    'lineColor': '#FFD700',
    'edgeLabelBackground': '#000000',
    'fontFamily': 'Arial, sans-serif'
}}}%%
flowchart TD
    A[合流块] --> B[比较前驱块变量版本]
    B --> C{值是否不同?}
    C -- 是 --> D[插入 Phi 节点]
    D --> E[更新当前映射]
    C -- 否 --> F[保持原值]
    
    style A fill:#000000,stroke:#FFD700,stroke-width:2px,color:#ffffff
    style B fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style C fill:#1a1a1a,stroke:#FFD700,stroke-width:2px,color:#FFD700,stroke-dasharray: 5 5
    style D fill:#333333,stroke:#FFD700,stroke-width:1px,color:#FFD700
    style E fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style F fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
```

---

## **图6-4 If-Else 的 SSA 合流示意（黑白金版）**
```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {
    'primaryColor': '#000000',
    'primaryTextColor': '#ffffff',
    'primaryBorderColor': '#FFD700',
    'lineColor': '#FFD700',
    'edgeLabelBackground': '#000000',
    'fontFamily': 'Arial, sans-serif'
}}}%%
flowchart TD
    A[entry] --> B{cond}
    B -- true --> C[then]
    B -- false --> D[else]
    C --> E[merge]
    D --> E[merge]
    E --> F["y3 = φ(y1, y2)"]
    
    style A fill:#000000,stroke:#FFD700,stroke-width:2px,color:#ffffff
    style B fill:#1a1a1a,stroke:#FFD700,stroke-width:2px,color:#FFD700,stroke-dasharray: 5 5
    style C fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style D fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style E fill:#000000,stroke:#FFD700,stroke-width:2px,color:#FFD700
    style F fill:#000000,stroke:#FFD700,stroke-width:3px,color:#FFD700
    
    linkStyle 0,1 stroke:#FFD700,stroke-width:2px
    linkStyle 2,3 stroke:#FFD700,stroke-width:1px
```

---

## **图6-5 While 的 SSA 控制流示意（黑白金版）**
```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {
    'primaryColor': '#000000',
    'primaryTextColor': '#ffffff',
    'primaryBorderColor': '#FFD700',
    'lineColor': '#FFD700',
    'edgeLabelBackground': '#000000',
    'fontFamily': 'Arial, sans-serif'
}}}%%
flowchart TD
    A[entry] --> B["test (含Phi节点)"]
    B -- true --> C[body]
    C --> B
    B -- false --> D[exit]
    
    style A fill:#000000,stroke:#FFD700,stroke-width:2px,color:#ffffff
    style B fill:#000000,stroke:#FFD700,stroke-width:3px,color:#FFD700
    style C fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style D fill:#000000,stroke:#FFD700,stroke-width:2px,color:#ffffff
    
    linkStyle 0 stroke:#FFD700,stroke-width:2px
    linkStyle 1 stroke:#FFD700,stroke-width:2px
    linkStyle 2 stroke:#FFD700,stroke-width:1px
    linkStyle 3 stroke:#FFD700,stroke-width:2px
```

---

## 🎯 **使用说明**

### **如何应用到你的PPT中**：

1. **在线渲染后截图**：
   - 访问 [Mermaid Live Editor](https://mermaid.live)
   - 粘贴上面的代码
   - 截图插入PPT

2. **直接复制到Markdown文件**（如果PPT支持嵌入）：
   - 将代码复制到.md文件
   - 用插件渲染后截图

3. **颜色自定义调整**：
   ```mermaid
   %% 如果需要调整金色深浅
   %%{init: {'themeVariables': {
       'primaryBorderColor': '#FFD700',  /* 标准金色 */
   %%    'primaryBorderColor': '#F5DEB3',  /* 浅金色 */
   %%    'primaryBorderColor': '#DAA520',  /* 深金色 */
   }}}%%
   ```

### **重点图表推荐**：
- **图6-1**：SSA生成策略对比（关键创新点）
- **图6-4**：If-Else的SSA合流（教学演示好）
- **图5-1**：Pass管道结构（展示优化流程）
- **图5-4**：不同优化级别（展示系统可配置性）

### **注意事项**：
1. 如果图表在PPT中显示模糊，建议截图时放大到200%再缩小
2. 可以适当调整字体大小，确保在PPT中清晰可见
3. 复杂的类图（图4-5）建议简化或拆分展示

**需要我帮你简化任何图表，或创建额外的示意图吗？**

# 修复后的 AST 节点类层次结构图

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {
    'primaryColor': '#000000',
    'primaryTextColor': '#ffffff',
    'primaryBorderColor': '#FFD700',
    'lineColor': '#FFD700',
    'edgeLabelBackground': '#000000',
    'fontFamily': 'Arial, sans-serif'
}}}%%
classDiagram
    class ASTNode {
        <<abstract>>
        +accept(visitor)
    }
    
    class Program {
        +functions: List
    }
    
    class Function {
        +name: String
        +params: List
        +body: Block
    }
    
    class Param {
        +type: String
        +name: String
    }
    
    class Block {
        +statements: List
    }
    
    class Declaration {
        +type: String
        +name: String
        +initializer: Expression
    }
    
    class Assignment {
        +lhs: Identifier
        +rhs: Expression
    }
    
    class IfStatement {
        +condition: Expression
        +thenBranch: Block
        +elseBranch: Block
    }
    
    class WhileStatement {
        +condition: Expression
        +body: Block
    }
    
    class ReturnStatement {
        +value: Expression
    }
    
    class Expression {
        <<abstract>>
        +type: String
    }
    
    class BinaryExpr {
        +op: String
        +left: Expression
        +right: Expression
    }
    
    class UnaryExpr {
        +op: String
        +operand: Expression
    }
    
    class Identifier {
        +name: String
    }
    
    class Literal {
        +value: Object
    }
    
    class StringLiteral {
        +value: String
    }
    
    class FunctionCall {
        +name: String
        +arguments: List
    }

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
    
    %% 简化样式定义，避免冲突
    style ASTNode fill:#000000,stroke:#FFD700,stroke-width:2px,color:#FFD700
    style Expression fill:#000000,stroke:#FFD700,stroke-width:2px,color:#FFD700
    
    style Program fill:#1a1a1a,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style Function fill:#1a1a1a,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style Param fill:#1a1a1a,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style Block fill:#1a1a1a,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style Declaration fill:#1a1a1a,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style Assignment fill:#1a1a1a,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style IfStatement fill:#1a1a1a,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style WhileStatement fill:#1a1a1a,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style ReturnStatement fill:#1a1a1a,stroke:#FFD700,stroke-width:1px,color:#ffffff
    
    style BinaryExpr fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style UnaryExpr fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style Identifier fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style Literal fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style StringLiteral fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style FunctionCall fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
```

## 如果还有问题，这里是**简化版本**：

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {
    'primaryColor': '#000000',
    'primaryTextColor': '#ffffff',
    'primaryBorderColor': '#FFD700',
    'lineColor': '#FFD700',
    'edgeLabelBackground': '#000000',
    'fontFamily': 'Arial, sans-serif'
}}}%%
flowchart TD
    subgraph ASTNode["ASTNode (抽象类)"]
        direction LR
        ASTNode_Abstract["+accept(visitor)"]
    end
    
    subgraph 非表达式节点
        Program["Program"]
        Function["Function"]
        Param["Param"]
        Block["Block"]
        Declaration["Declaration"]
        Assignment["Assignment"]
        IfStatement["IfStatement"]
        WhileStatement["WhileStatement"]
        ReturnStatement["ReturnStatement"]
    end
    
    subgraph Expression["Expression (抽象类)"]
        direction LR
        Expression_Abstract["+type: String"]
    end
    
    subgraph 表达式节点
        BinaryExpr["BinaryExpr"]
        UnaryExpr["UnaryExpr"]
        Identifier["Identifier"]
        Literal["Literal"]
        StringLiteral["StringLiteral"]
        FunctionCall["FunctionCall"]
    end
    
    ASTNode --> 非表达式节点
    ASTNode --> Expression
    Expression --> 表达式节点
    
    %% 样式
    style ASTNode fill:#000000,stroke:#FFD700,stroke-width:2px,color:#FFD700
    style Expression fill:#000000,stroke:#FFD700,stroke-width:2px,color:#FFD700
    
    style 非表达式节点 fill:#1a1a1a,stroke:#FFD700,stroke-width:1px,color:#ffffff
    style 表达式节点 fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
    
    style ASTNode_Abstract fill:#000000,stroke:none,color:#FFD700
    style Expression_Abstract fill:#000000,stroke:none,color:#FFD700
```

## 或者使用**分组版本**（更清晰）：

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {
    'primaryColor': '#000000',
    'primaryTextColor': '#ffffff',
    'primaryBorderColor': '#FFD700',
    'lineColor': '#FFD700',
    'edgeLabelBackground': '#000000',
    'fontFamily': 'Arial, sans-serif'
}}}%%
graph TB
    ASTNode["ASTNode<br/>抽象基类"] --> Program["Program"]
    ASTNode --> Function["Function"]
    ASTNode --> Param["Param"]
    ASTNode --> Block["Block"]
    ASTNode --> Declaration["Declaration"]
    ASTNode --> Assignment["Assignment"]
    ASTNode --> IfStatement["IfStatement"]
    ASTNode --> WhileStatement["WhileStatement"]
    ASTNode --> ReturnStatement["ReturnStatement"]
    ASTNode --> Expression["Expression<br/>表达式抽象类"]
    
    Expression --> BinaryExpr["BinaryExpr<br/>二元表达式"]
    Expression --> UnaryExpr["UnaryExpr<br/>一元表达式"]
    Expression --> Identifier["Identifier<br/>标识符"]
    Expression --> Literal["Literal<br/>字面量"]
    Expression --> StringLiteral["StringLiteral<br/>字符串字面量"]
    Expression --> FunctionCall["FunctionCall<br/>函数调用"]
    
    %% 抽象类样式
    style ASTNode fill:#000000,stroke:#FFD700,stroke-width:2px,color:#FFD700
    style Expression fill:#000000,stroke:#FFD700,stroke-width:2px,color:#FFD700
    
    %% 具体节点样式
    style Program,Function,Param,Block,Declaration,Assignment,IfStatement,WhileStatement,ReturnStatement fill:#1a1a1a,stroke:#FFD700,stroke-width:1px,color:#ffffff
    
    %% 表达式节点样式
    style BinaryExpr,UnaryExpr,Identifier,Literal,StringLiteral,FunctionCall fill:#333333,stroke:#FFD700,stroke-width:1px,color:#ffffff
```

## **问题诊断**：
如果仍然有问题，可能是：
1. **Mermaid版本问题**：有些在线编辑器支持的特性不同
2. **类图语法限制**：复杂的类图在特定配置下可能不兼容
3. **建议**：使用第三个"分组版本"，它更稳定且视觉效果更好

## **使用建议**：
1. 将代码复制到 [Mermaid Live Editor](https://mermaid.live) 预览
2. 选择效果最好的版本截图到PPT
3. 如果需要调整细节（如文字大小、边框粗细），请告诉我