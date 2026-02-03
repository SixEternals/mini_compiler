# 参考链接
https://wangbyby.github.io/ssa-construction-and-destruction/

# DF 支配边界
支配关系例子：A支配B，说明要去到B一定要经过A
```
    Entry
     |
     A
    / \
   B   C
    \ /
     D
     |
    Exit
```
- Entry 支配 A, B, C, D, Exit
- A 支配 B, C, D, Exit
- B 不支配 C，C 也不支配 B
*- B 和 C 都不支配 D（因为到D有两条路径）*

## 支配边界是？
DF(A)代表的是满足以下要求的节点X集合：
1. A不直接支配X
2. A至少支配X的一个直接前驱节点
直观理解：支配边界就是“控制流汇合点”，即多个控制流路径汇合的地方，需要在此插入Phi节点，来选择使用哪个值

## 如何计算支配边界
```python
DF(x) = ∅
for each Y in CFG:
    if each Y in CFG:
        if (X 支配 Y 的某个直接前驱) 且 (X 不直接支配 Y):
            DF(X) = DF(X) ∪ {Y}
```
具体例子：
```
    A (x = 1)
     |
     B (if cond)
    / \
   C   D
(x=2) (x=3)
    \ /
     E (需要Phi)
     |
    Exit
```
计算DF(C)：
- C的直接后继是E
- C支配E的直接前驱吗？是，C是E的前驱之一
- C不直接支配E
- 所以E ∈ DF(C)

计算DF(D) ：
- D 的直接后继是 E
- D 支配 E 的直接前驱吗？是的，D是E的前驱之一
- D 不直接支配 E（因为C也是E的前继，D不直接支配E）
- 所以 E ∈ DF(D)
结果 ：DF(C) = {E}, DF(D) = {E}

# SSA构建算法
依赖于1. dom tree 2. DF 3. llvm ir

对于以下C语言代码
```cpp
int foo(int a){
    int b = a;
    return b;
}
```
将会产生类似IR
```mlir
define i32 @foo(i32 %a){
    %pa = alloc i32
    %pb = alloc i32
    store %a, %pa  // 将参数a的值存储到分配的内存位置pa中
    store %a, %pb  // 将参数a的值存储到分配的内存位置pb中，这两行代码是等价的，因为b的初始值就是a
    %b1 = load i32, %pb  
    ret i32 %b1
}
```
可以看出llvm采用了alloc+load+store指令来实现c中局部变量的存放，能看出有很多荣誉的Load和Store。可以使用SROA(mem2reg)来消除
因为我们预期的IR应该是
```mlir
define i32 @foo(i32 %a){
	ret i32 %a
}
```
但如果是比较复杂的控制流就很难看了
```cpp
int b = a;
if(a > 10){
    b = b + a;
}else{
    b = b * a;
}
==>
bb0:
    %pb = alloc i32
    store %a, %pb
    %c = CMP_GT %a, 10
    br %c, %bb1, %bb2
    
    bb1:
        %b0 = load %pb
        %b1 = add %b0, %a
        store %b1, %pb
        br %bb3

    bb2:
        %b0 = load %pb
        %b1 = mul %b0, %a
        store %b1, %pb
        br %bb3
    
    bb3:
        %b1 = load i32, %pb
        ret i32 %b1
```
能看出上述内容有非常多的load和store，我们可以引入phi node，而且必须拿到控制流信息。
phi node是个逻辑节点，在实际的CPU上没对应的指令/寄存器表示，所以要在生成实际的汇编之前删掉phi

# ssa构建算法
原理大致分为两步：InsertPhi, Rename，伪代码如下
```cpp
func InsertPhi(variable_list):
    for each variable v in variable_list:
        Worklist <- ∅
        EverOnWorklist <- ∅
        AlreadyHasPhiFunc <- ∅
        for each node n containing an assignment to v:
            WorkList <- Worklist ∪ {n}  // 意思是将n加入到工作列表中
        end

        EverOnWorkList <- WorkList
        while WorkList != ∅:
            Remove some node n from WorkList
            for each d ∈ DF(n): // 对于控制点的汇合处
                if d ∉ AlreadyHasPhiFunc:
                    Insert a φ-function for v at d
                    AlreadyHasPhiFunc <- AlreadyHasPhiFunc ∪ {d}
                    if d ∉ EverOnWorkList:
                        WorkList <- WorkList ∪ {d}
                        EverOnWorkList <- EverOnWorkList ∪ {d}

procedure Rename(block b)

    if b previously visited return
    for each φ-function p in b
        v = LHS(p)
        vn = GenName(v) and replace v with vn
    end

    for each statement s in b (in order)
        for each variable v ∈ RHS(s)
            replace v by Top(Stacks[v])
        end

        for each variable v ∈ LHS(s)
            vn = GenName(v) and replace v with vn
        end

        for each s ∈ succ(b) (in CFG)
            j ← position in s’s φ-function corresponding to block b
            for each φ-function p in s
                replace the jth operand of RHS(p) by Top(Stacks[v])
            end
        end
    end

    for each s ∈ child(b) (in DT)
        Rename(s)
    end

    for each φ-function or statement t in b
        for each vi ∈ LHS(t)
            Pop(Stacks[v])
        end
    end
end procedure

SSAConstruction:
    InsertPHI(list)
    Rename(entry)
end
```
我们看到这种伪代码的形式和LLVMIR区别很大。因为IR格式不一样，接下来看llvm ir下如何实现mem2reg
```python
mem2reg(Function f){
    list = []
    for inst in f.entry(){
        if inst is alloc and isPromotable(inst):
            # 有些alloc不能删除，比如volatile
            list.append(inst)
    }
    if list.empty() return
    
    Phi2Alloc = InsertPHI(list)

    # init map: alloc -> stack<value> with first value undef
    incomings_map = {}
    for alloc in list{ incomings_map[alloc] = [undef] }
    Rename(f.entry(), incomings_map, Phi2Alloc)
}
```
![alt text](image.png)
# SSA析构算法
如何删除phinode
llvm的phi-elimination是在mir阶段发生。
一般来说，SSA *destruction是将phinode替换为copy指令。*
1. 暴力做法：对于p = phi(%a1, %bb1), (%a2, %bb2)... ，在bb1 bb2...尾部插入p=copy %a ...然后删掉phi节点。但是这样copy的负担很大

## 什么是关键边（Critical Edge）

**定义**：一条边（从节点A到节点B）是关键边，如果满足以下条件：
- 节点A有**多个后继**（A有多个出口）
- 节点B有**多个前驱**（B有多个入口）

**图示**：
```
    A (多个后继)
   / \
  /   \
B1    B2 (多个前驱)
  \   /
   \ /
     C
```

在这个图中：
- B1→C 是关键边（B1有多个后继，C有多个前继）
- B2→C 是关键边（B2有多个后继，C有多个前继）

## 暴力SSA析构的问题

### 暴力算法的伪代码逻辑
```cpp
for (每个phi节点) {
    for (phi节点的每个前驱块) {
        在前驱块末尾插入: store(phi输入值, 变量内存位置);
    }
}
```

**核心问题**：这个算法**不考虑前驱块是否有多个后继**！

### 具体问题场景

考虑以下CFG：
```
    [A]
   /   \
  [B]   [C]
   | \   |
   |  \  |
   |   \ |
  [D]   [E]
```

假设：
- C块有两个后继：D和E
- D需要x和y（通过phi节点）
- E需要x和z（**不需要y**）

暴力算法会：
1. 发现D需要x和y的phi节点
2. 在C块末尾插入：`store(x2, mem_x)` 和 `store(y2, mem_y)`
3. **无论C的后继是D还是E，这些存储指令都会执行**

**问题表现**：
- 当执行C→E路径时，E不需要y，但`mem_y`也被错误地修改了
- 当执行C→E路径时，E需要z，但C的phi节点不需要z，暴力算法不会在C末尾存储z，E读取的`mem_z`可能是未定义值

## 分离关键边的解决方案

### 核心思想

暴力算法的问题根源：**关键边**（有多个后继的块 → 有多个前驱的块）

分离关键边的核心思想：把关键边拆开，插入中间块
```
C → D  变成   C → NewBlock → D
```

### 正确做法

1. **识别关键边**：C→D（C有2个后继，D有2个前继）
2. **插入中间块**：创建C_to_D块
3. **精确插入指令**：
   - 在C→E路径上：只存储E需要的变量（x和z）
   - 在C→C_to_D路径上：只存储D需要的变量（x和y）

### 分离后的CFG
```
    [A]
   /   \
  [B]   [C]
   | \   |
   |  \  |
   |   \ |
  [D]   [E]
   |
[C_to_D] (新插入的空节点)
```

## 具体例子演示

### 原始SSA代码
```mlir
bb0:
    %a = 1
    %cond = cmp %a, 10
    br %cond, %bb1, %bb2

bb1:
    %b = add %a, 1
    br %cond, %bb3, %bb4  // bb1有两个出口！

bb2:
    %c = mul %a, 2
    br %bb3

bb3:
    %x = phi(%b, %bb1)  // Phi节点
    %y = phi(%c, %bb2)
    ret %x

bb4:
    ret 0
```

### 暴力算法的问题

处理Phi(%b, %bb1)时：
- 需要在bb1的末尾插入：`%x = %b`
- **问题**：bb1有两个出口（到bb3和bb4），插入`%x = %b`会影响跳转到bb4的分支
- 这是不正确的！因为bb4不需要%x的值

### 分离关键边算法

**Step 1: Split critical edges**
```mlir
bb0:
    %a = 1
    %cond = cmp %a, 10
    br %cond, %bb1, %bb2

bb1:
    %b = add %a, 1
    br %cond, %bb1_split, %bb4  // 修改跳转目标

bb1_split:  // 新插入的空节点
    br %bb3

bb2:
    %c = mul %a, 2
    br %bb3

bb3:
    %x = phi(%b, %bb1_split)  // Phi节点的前驱改为bb1_split
    %y = phi(%c, %bb2)
    ret %x

bb4:
    ret 0
```

**Step 2: 处理Phi节点**
```mlir
bb0:
    %a = 1
    %cond = cmp %a, 10
    br %cond, %bb1, %bb2

bb1:
    %b = add %a, 1
    br %cond, %bb1_split, %bb4

bb1_split:
    %x = %b        // 在新节点中插入复制指令
    br %bb3

bb2:
    %c = mul %a, 2
    %y = %c        // 在bb2中插入复制指令
    br %bb3

bb3:
    ret %x

bb4:
    ret 0
```

## 总结对比

| 特性 | 暴力算法 | Split Critical Edges |
|------|----------|---------------------|
| 复杂度 | 简单 | 需要预处理步骤 |
| 正确性 | 在复杂情况下可能出错 | 总是正确 |
| 性能 | 可能产生冗余代码 | 代码更清晰 |
| 适用性 | 只适用于简单控制流 | 适用于所有控制流 |

**关键区别**：
- **暴力算法**：直接在Phi节点的前驱节点末尾插入代码，如果前驱有多个出口，会出错
- **Split算法**：先split所有critical edges，确保每个节点只有一个出口，然后安全地插入代码

这就是为什么现代编译器（如LLVM）在SSA析构时都使用split critical edges的方法。

