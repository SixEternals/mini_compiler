1. 定位"支配关系计算错误"的代码

请帮我找到项目中计算控制流图（CFG）支配关系（Dominators）和直接支配者（Immediate Dominator / IDom）的代码段。我想查看它是如何处理循环回边（Back-edge）的，以及它是如何更新支配树的。请列出核心算法函数。



### 核心代码位置：`dominance.py`



#### 1. 计算支配关系

```python

def _iterative_dataflow_framework(self, function: Function) -> None:

    changed = True

    

    while changed:

        changed = False

        

        for block in function.blocks:

            if block == function.entry:

                continue

            

            if not block.predecessors:

                continue

            

            new_dom = set(self.dominators[block.predecessors[0]])

            

            for pred in block.predecessors[1:]:

                new_dom.intersection_update(self.dominators[pred])

            

            new_dom.add(block)

            

            if new_dom != self.dominators[block]:

                self.dominators[block] = new_dom

                changed = True

```



#### 2. 计算直接支配者

```python

def _compute_immediate_dominators(self, function: Function) -> None:

    entry = function.entry

    self.idom[entry] = None

    

    for block in function.blocks:

        if block == entry:

            continue

        

        doms = self.dominators[block].copy()

        doms.remove(block)

        

        if not doms:

            self.idom[block] = entry

            continue

        

        candidates = doms.copy()

        

        for candidate in candidates:

            for other in doms:

                if candidate != other and other in self.dominators[candidate]:

                    break

            else:

                self.idom[block] = candidate

                break

        

        if block not in self.idom:

            self.idom[block] = entry

```



#### 3. 构建支配树

```python

def _build_dom_tree(self, function: Function) -> None:

    for block in function.blocks:

        self.dom_tree_children[block] = []

    

    for block, idom in self.idom.items():

        if idom is not None:

            self.dom_tree_children[idom].append(block)

```



#### 4. 计算支配边界

```python

def compute_dominance_frontier(self, function: Function) -> None:

    for block in function.blocks:

        block.dominance_frontier = set()

    

    for block in function.blocks:

        if len(block.predecessors) >= 2:

            for pred in block.predecessors:

                runner = pred

                while runner != self.idom[block]:

                    runner.dominance_frontier.add(block)

                    runner = self.idom[runner]

                    if runner is None:

                        break

```



2. 定位"变量重命名缺失"与"废话指令"的代码

请找到 SSA 转换过程中负责"变量重命名（Variable Renaming）"或"构建 Use-Def 链"的代码。 具体来说，我想看：



当遇到 store 指令时，是如何更新变量定义的？



当遇到 load 指令时，是如何查找当前活跃的 SSA 值并替换原有引用的？



是如何处理 load/store 指令移除的？



### 核心代码位置：`ssa_construction.py`



#### 1. 变量重命名

```python

def _rename_block(self, block: BasicBlock, visited: Set[BasicBlock]) -> None:

    if block in visited:

        return

    visited.add(block)

    

    old_stacks: Dict[str, Value] = {}

    

    for inst in block.instructions:

        if inst.opcode == Opcode.PHI:

            var_name = self.phi2var.get(inst)

            if var_name:

                new_name = self._new_ssa_name(var_name)

                inst.result = Value(new_name, "i32")

                self.stacks[var_name].append(inst.result)

                old_stacks[var_name] = inst.result

    

    for inst in block.instructions:

        if inst.opcode == Opcode.LOAD:

            ptr = inst.operands[0]

            var_name = self.alloc2var.get(ptr)

            if var_name and var_name in self.stacks:

                current_value = self.stacks[var_name][-1]

                inst.result = current_value

                inst.opcode = Opcode.CONST

                inst.operands = [current_value]

        

        elif inst.opcode == Opcode.STORE:

            ptr = inst.operands[1]

            var_name = self.alloc2var.get(ptr)

            if var_name and var_name in self.stacks:

                value = inst.operands[0]

                # 处理值可能是另一个变量的情况

                if not value.is_constant:

                    for v_name, stack in self.stacks.items():

                        if stack and value.name.startswith(v_name):

                            value = stack[-1]

                            break

                new_name = self._new_ssa_name(var_name)

                new_value = Value(new_name, "i32")

                inst.result = new_value

                inst.opcode = Opcode.CONST

                inst.operands = [value]

                self.stacks[var_name].append(new_value)

                old_stacks[var_name] = new_value

```



#### 2. 处理 load/store 指令移除

```python

def _remove_alloc_load_store(self, function: Function, allocs: List[Instruction]) -> None:

    for block in function.blocks:

        new_instructions = []

        for inst in block.instructions:

            if inst.opcode not in [Opcode.ALLOC, Opcode.LOAD, Opcode.STORE]:

                new_instructions.append(inst)

        block.instructions = new_instructions

```



3. 定位"Phi 节点插入"的代码

请找到确定在哪些基本块（Basic Block）插入 Phi 节点的代码逻辑。我想看它是如何利用支配边界（Dominance Frontier）来放置 Phi 函数的，以及它是如何确定 Phi 函数的参数（Incoming Values）的。



### 核心代码位置：`ssa_construction.py`



#### 1. 插入 Phi 节点

```python

def _insert_phi_nodes(self, function: Function, allocs: List[Instruction]) -> Dict[Instruction, str]:

    phi2var = {}

    

    for alloc in allocs:

        var_name = alloc.result.name[1:]

        worklist: Set[BasicBlock] = set()

        ever_on_worklist: Set[BasicBlock] = set()

        already_has_phi: Set[BasicBlock] = set()

        

        for block in function.blocks:

            if self._block_defines_variable(block, var_name):

                worklist.add(block)

        

        ever_on_worklist = worklist.copy()

        

        while worklist:

            node = worklist.pop()

            

            for df_node in self.dom_analyzer.get_dominance_frontier(node):

                if df_node not in already_has_phi:

                    phi_inst = self._create_phi_instruction(df_node, var_name)

                    phi2var[phi_inst] = var_name

                    already_has_phi.add(df_node)

                    

                    if df_node not in ever_on_worklist:

                        worklist.add(df_node)

                        ever_on_worklist.add(df_node)

    

    return phi2var

```



#### 2. 创建 Phi 指令

```python

def _create_phi_instruction(self, block: BasicBlock, var_name: str) -> Instruction:

    incoming = []

    for pred in block.predecessors:

        incoming.append((Value("undef", "i32"), pred.name))

    

    result = Value(f"{var_name}_phi", "i32")

    phi_inst = Instruction(Opcode.PHI, incoming, result)

    

    block.instructions.insert(0, phi_inst)

    block.phi_instructions.append(phi_inst)

    

    return phi_inst

```



#### 3. 确定 Phi 函数的参数

```python

def _rename_block(self, block: BasicBlock, visited: Set[BasicBlock]) -> None:

    # ...

    

    for succ in block.successors:

        for inst in succ.instructions:

            if inst.opcode == Opcode.PHI:

                var_name = self.phi2var.get(inst)

                if var_name and var_name in self.stacks:

                    for i, (x, pred_name) in enumerate(inst.operands):

                        if pred_name == block.name:

                            current_value = self.stacks[var_name][-1]

                            inst.operands[i] = (current_value, block.name)

    

    # ...

```



补充说明

dominiance.py

from typing import List, Set, Dict, Optional

from ir import BasicBlock, Function





class DominanceAnalyzer:

    def __init__(self):

        self.dominators: Dict[BasicBlock, Set[BasicBlock]] = {}

        self.idom: Dict[BasicBlock, Optional[BasicBlock]] = {}

        self.dom_tree_children: Dict[BasicBlock, List[BasicBlock]] = {}

        self.post_order: List[BasicBlock] = []

        self.visited: Set[BasicBlock] = set()

    

    def compute_dominators(self, function: Function) -> None:

        if not function.entry:

            return

        

        self._initialize_dominators(function)

        self._iterative_dataflow_framework(function)

        self._compute_immediate_dominators(function)

        self._build_dom_tree(function)

    

    def _initialize_dominators(self, function: Function) -> None:

        entry = function.entry

        all_blocks = set(function.blocks)

        

        for block in function.blocks:

            if block == entry:

                self.dominators[block] = {entry}

            else:

                self.dominators[block] = all_blocks.copy()

    

    def _iterative_dataflow_framework(self, function: Function) -> None:

        changed = True

        

        while changed:

            changed = False

            

            for block in function.blocks:

                if block == function.entry:

                    continue

                

                if not block.predecessors:

                    continue

                

                new_dom = set(self.dominators[block.predecessors[0]])

                

                for pred in block.predecessors[1:]:

                    new_dom.intersection_update(self.dominators[pred])

                

                new_dom.add(block)

                

                if new_dom != self.dominators[block]:

                    self.dominators[block] = new_dom

                    changed = True

    

    def _compute_immediate_dominators(self, function: Function) -> None:

        entry = function.entry

        self.idom[entry] = None

        

        for block in function.blocks:

            if block == entry:

                continue

            

            doms = self.dominators[block].copy()

            doms.remove(block)

            

            if not doms:

                self.idom[block] = entry

                continue

            

            candidates = doms.copy()

            

            for candidate in candidates:

                for other in doms:

                    if candidate != other and other in self.dominators[candidate]:

                        break

                else:

                    self.idom[block] = candidate

                    break

            

            if block not in self.idom:

                self.idom[block] = entry

    

    def _build_dom_tree(self, function: Function) -> None:

        for block in function.blocks:

            self.dom_tree_children[block] = []

        

        for block, idom in self.idom.items():

            if idom is not None:

                self.dom_tree_children[idom].append(block)

    

    def compute_dominance_frontier(self, function: Function) -> None:

        for block in function.blocks:

            block.dominance_frontier = set()

        

        for block in function.blocks:

            if len(block.predecessors) >= 2:

                for pred in block.predecessors:

                    runner = pred

                    while runner != self.idom[block]:

                        runner.dominance_frontier.add(block)

                        runner = self.idom[runner]

                        if runner is None:

                            break

    

    def get_dominance_frontier(self, block: BasicBlock) -> Set[BasicBlock]:

        return block.dominance_frontier

    

    def get_immediate_dominator(self, block: BasicBlock) -> Optional[BasicBlock]:

        return self.idom.get(block)

    

    def get_dominator_tree_children(self, block: BasicBlock) -> List[BasicBlock]:

        return self.dom_tree_children.get(block, [])

    

    def print_dominator_tree(self, function: Function, indent: int = 0) -> str:

        lines = []

        entry = function.entry

        lines.append(self._print_dom_tree_recursive(entry, indent))

        return "\n".join(lines)

    

    def _print_dom_tree_recursive(self, block: BasicBlock, indent: int) -> str:

        lines = []

        prefix = "  " * indent

        lines.append(f"{prefix}{block.name}")

        

        for child in self.dom_tree_children.get(block, []):

            lines.append(self._print_dom_tree_recursive(child, indent + 1))

        

        return "\n".join(lines)

    

    def print_dominance_info(self, function: Function) -> str:

        lines = []

        lines.append("Dominance Information:")

        lines.append("")

        

        for block in function.blocks:

            lines.append(f"{block.name}:")

            lines.append(f"  IDom: {self.idom[block].name if self.idom[block] else 'None'}")

            lines.append(f"  DF: {[b.name for b in block.dominance_frontier]}")

            lines.append("")

        

        return "\n".join(lines)



dominanct_tree.py

# 支配树分析Pass

# 该Pass计算基本块之间的支配关系，包括直接支配者和支配前沿



class DominatorTreePass:

    def __init__(self):

        self.name = "DominatorTreePass"

    

    def run(self, function, cfg):

        """计算函数的支配树

        

        参数:

            function: llvmlite.ir.Function - 要分析的函数

            cfg: dict - CFG分析结果

        

        返回:

            dict: 包含支配关系信息的字典

                {'dominators': {block: {dom1, dom2, ...}, ...},

                 'idoms': {block: immediate_dominator, ...},

                 'dominance_frontier': {block: {frontier1, frontier2, ...}, ...}}

        """

        print(f"Running {self.name} on function: {function.name}")

        

        predecessors = cfg['predecessors']

        successors = cfg['successors']

        

        # 1. 计算支配者

        dominators = self._compute_dominators(function, predecessors)

        

        # 2. 计算直接支配者

        idoms = self._compute_immediate_dominators(function, dominators)

        

        # 3. 计算支配前沿

        dominance_frontier = self._compute_dominance_frontier(function, successors, idoms)

        

        # 输出支配关系信息

        self._print_dominance_info(function, dominators, idoms, dominance_frontier)

        

        return {

            'dominators': dominators,

            'idoms': idoms,

            'dominance_frontier': dominance_frontier

        }

    

    def _compute_dominators(self, function, predecessors):

        """使用迭代算法计算每个基本块的支配者

        

        算法：

        1. 初始化：entry块的支配者只有自己，其他块的支配者是所有块

        2. 迭代更新：对于每个块，其支配者是所有前驱支配者的交集加上自身

        3. 直到没有变化

        """

        blocks = list(function.basic_blocks)

        if not blocks:

            return {}

        

        entry_block = blocks[0]

        

        # 初始化支配者集合

        dominators = {}

        for block in blocks:

            if block == entry_block:

                dominators[block] = {entry_block}

            else:

                dominators[block] = set(blocks)

        

        # 迭代更新直到收敛

        changed = True

        while changed:

            changed = False

            

            for block in blocks:

                if block == entry_block:

                    continue

                

                # 计算所有前驱支配者的交集

                pred_doms = None

                for pred in predecessors[block]:

                    if pred_doms is None:

                        pred_doms = dominators[pred].copy()

                    else:

                        pred_doms.intersection_update(dominators[pred])

                

                # 如果没有前驱，块的支配者只有自己

                if pred_doms is None:

                    new_doms = {block}

                else:

                    # 新的支配者是前驱支配者的交集加上自身

                    new_doms = pred_doms.union({block})

                

                # 检查是否有变化

                if new_doms != dominators[block]:

                    dominators[block] = new_doms

                    changed = True

        

        return dominators

    

    def _compute_immediate_dominators(self, function, dominators):

        """计算每个基本块的直接支配者

        

        直接支配者(idom)是该块的支配者集合中，除了自身之外的最大支配者

        """

        blocks = list(function.basic_blocks)

        idoms = {}

        

        for block in blocks:

            if block == blocks[0]:  # 入口块没有直接支配者

                idoms[block] = None

                continue

            

            # 所有支配者（除了自身）

            doms = dominators[block] - {block}

            

            # 寻找直接支配者：是其他所有支配者的支配者

            idom = None

            for dom in doms:

                is_idom = True

                for other_dom in doms:

                    if dom != other_dom and dom not in dominators[other_dom]:

                        is_idom = False

                        break

                if is_idom:

                    idom = dom

                    break

            

            idoms[block] = idom

        

        return idoms

    

    def _compute_dominance_frontier(self, function, successors, idoms):

        """计算每个基本块的支配前沿

        

        支配前沿(DF)的定义：

        DF(b) = { y | b doms pred(y) but b does not strictly dom y }

        或者更简单地说：y在b的支配前沿中，如果b支配y的一个前驱，但b不严格支配y

        """

        blocks = list(function.basic_blocks)

        df = {block: set() for block in blocks}

        

        # 对于每个块b

        for b in blocks:

            # 如果b有多个前驱，那么b在每个前驱的支配前沿中

            if len(successors[b]) > 1:

                for succ in successors[b]:

                    runner = succ

                    while runner is not None and runner != idoms[b]:

                        df[b].add(runner)

                        if runner == idoms[runner]:  # 到达入口块

                            break

                        runner = idoms[runner]

        

        return df

    

    def _print_dominance_info(self, function, dominators, idoms, dominance_frontier):

        """打印支配关系信息"""

        print(f"Dominance information for function {function.name}:")

        

        # 打印支配者

        print("  Dominators:")

        for block in function.basic_blocks:

            dom_names = [dom.name for dom in dominators[block]]

            print(f"    Block {block.name}: {dom_names}")

        

        # 打印直接支配者

        print("  Immediate Dominators:")

        for block in function.basic_blocks:

            idom_name = idoms[block].name if idoms[block] else "None"

            print(f"    Block {block.name}: {idom_name}")

        

        # 打印支配前沿

        print("  Dominance Frontier:")

        for block in function.basic_blocks:

            frontier_names = [frontier.name for frontier in dominance_frontier[block]]

            print(f"    Block {block.name}: {frontier_names}")

ssa_construction.py

from typing import List, Set, Dict, Optional

from ir import BasicBlock, Function, Instruction, Opcode, Value

from dominance import DominanceAnalyzer





class SSAConstructor:

    def __init__(self):

        self.dom_analyzer = DominanceAnalyzer()

        self.value_counter = 0

        self.stacks: Dict[str, List[Value]] = {}

        self.phi2var: Dict[Instruction, str] = {}

        self.alloc2var: Dict[Value, str] = {}

        self.var_initial_values: Dict[str, Value] = {}

    

    def construct_ssa(self, function: Function) -> None:

        self.dom_analyzer.compute_dominators(function)

        self.dom_analyzer.compute_dominance_frontier(function)

        

        allocs = self._find_alloc_instructions(function)

        

        if not allocs:

            return

        

        self._find_initial_values(function, allocs)

        self.phi2var = self._insert_phi_nodes(function, allocs)

        self._initialize_stacks(allocs)

        self._rename_variables(function)

        self._remove_alloc_load_store(function, allocs)

    

    def _find_alloc_instructions(self, function: Function) -> List[Instruction]:

        allocs = []

        for block in function.blocks:

            for inst in block.instructions:

                if inst.opcode == Opcode.ALLOC:

                    allocs.append(inst)

                    var_name = inst.result.name[1:]

                    self.alloc2var[inst.result] = var_name

        return allocs

    

    def _find_initial_values(self, function: Function, allocs: List[Instruction]) -> None:

        for alloc in allocs:

            var_name = alloc.result.name[1:]

            ptr = alloc.result

            

            for block in function.blocks:

                for inst in block.instructions:

                    if inst.opcode == Opcode.STORE:

                        if inst.operands[1] == ptr:

                            value = inst.operands[0]

                            if value.is_constant:

                                self.var_initial_values[var_name] = value

                                break

                if var_name in self.var_initial_values:

                    break

    

    def _insert_phi_nodes(self, function: Function, allocs: List[Instruction]) -> Dict[Instruction, str]:

        phi2var = {}

        

        for alloc in allocs:

            var_name = alloc.result.name[1:]

            worklist: Set[BasicBlock] = set()

            ever_on_worklist: Set[BasicBlock] = set()

            already_has_phi: Set[BasicBlock] = set()

            

            for block in function.blocks:

                if self._block_defines_variable(block, var_name):

                    worklist.add(block)

            

            ever_on_worklist = worklist.copy()

            

            while worklist:

                node = worklist.pop()

                

                for df_node in self.dom_analyzer.get_dominance_frontier(node):

                    if df_node not in already_has_phi:

                        phi_inst = self._create_phi_instruction(df_node, var_name)

                        phi2var[phi_inst] = var_name

                        already_has_phi.add(df_node)

                        

                        if df_node not in ever_on_worklist:

                            worklist.add(df_node)

                            ever_on_worklist.add(df_node)

        

        return phi2var

    

    def _block_defines_variable(self, block: BasicBlock, var_name: str) -> bool:

        for inst in block.instructions:

            if inst.opcode == Opcode.STORE:

                ptr = inst.operands[1]

                if ptr.name.startswith(f"p{var_name}"):

                    return True

        return False

    

    def _create_phi_instruction(self, block: BasicBlock, var_name: str) -> Instruction:

        incoming = []

        for pred in block.predecessors:

            incoming.append((Value("undef", "i32"), pred.name))

        

        result = Value(f"{var_name}_phi", "i32")

        phi_inst = Instruction(Opcode.PHI, incoming, result)

        

        block.instructions.insert(0, phi_inst)

        block.phi_instructions.append(phi_inst)

        

        return phi_inst

    

    def _initialize_stacks(self, allocs: List[Instruction]) -> None:

        for alloc in allocs:

            var_name = alloc.result.name[1:]

            if var_name in self.var_initial_values:

                initial_value = self.var_initial_values[var_name]

            else:

                initial_value = Value(f"undef_{var_name}", "i32")

            self.stacks[var_name] = [initial_value]

    

    def _rename_variables(self, function: Function) -> None:

        if not function.entry:

            return

        

        visited: Set[BasicBlock] = set()

        self._rename_block(function.entry, visited)

    

    def _rename_block(self, block: BasicBlock, visited: Set[BasicBlock]) -> None:

        if block in visited:

            return

        visited.add(block)

        

        old_stacks: Dict[str, Value] = {}

        

        for inst in block.instructions:

            if inst.opcode == Opcode.PHI:

                var_name = self.phi2var.get(inst)

                if var_name:

                    new_name = self._new_ssa_name(var_name)

                    inst.result = Value(new_name, "i32")

                    self.stacks[var_name].append(inst.result)

                    old_stacks[var_name] = inst.result

        

        for inst in block.instructions:

            if inst.opcode == Opcode.LOAD:

                ptr = inst.operands[0]

                var_name = self.alloc2var.get(ptr)

                if var_name and var_name in self.stacks:

                    current_value = self.stacks[var_name][-1]

                    inst.result = current_value

                    inst.opcode = Opcode.CONST

                    inst.operands = [current_value]

            

            elif inst.opcode == Opcode.STORE:

                ptr = inst.operands[1]

                var_name = self.alloc2var.get(ptr)

                if var_name and var_name in self.stacks:

                    value = inst.operands[0]

                    # 处理值可能是另一个变量的情况

                    if not value.is_constant:

                        for v_name, stack in self.stacks.items():

                            if stack and value.name.startswith(v_name):

                                value = stack[-1]

                                break

                    new_name = self._new_ssa_name(var_name)

                    new_value = Value(new_name, "i32")

                    inst.result = new_value

                    inst.opcode = Opcode.CONST

                    inst.operands = [value]

                    self.stacks[var_name].append(new_value)

                    old_stacks[var_name] = new_value

            

            elif inst.opcode in [Opcode.ADD, Opcode.SUB, Opcode.MUL, Opcode.DIV, Opcode.CMP_LT, Opcode.CMP_GT, Opcode.CMP_EQ]:

                new_operands = []

                for op in inst.operands:

                    if isinstance(op, Value) and not op.is_constant:

                        replaced = False

                        for var_name, stack in self.stacks.items():

                            if stack and op.name.startswith(var_name):

                                new_operands.append(stack[-1])

                                replaced = True

                                break

                        if not replaced:

                            new_operands.append(op)

                    else:

                        new_operands.append(op)

                inst.operands = new_operands

            

            elif inst.opcode == Opcode.RET:

                if inst.operands:

                    op = inst.operands[0]

                    if isinstance(op, Value) and not op.is_constant:

                        for var_name, stack in self.stacks.items():

                            if stack and op.name.startswith(var_name):

                                inst.operands[0] = stack[-1]

                                break

        

        for succ in block.successors:

            for inst in succ.instructions:

                if inst.opcode == Opcode.PHI:

                    var_name = self.phi2var.get(inst)

                    if var_name and var_name in self.stacks:

                        for i, (x, pred_name) in enumerate(inst.operands):

                            if pred_name == block.name:

                                current_value = self.stacks[var_name][-1]

                                inst.operands[i] = (current_value, block.name)

        

        for child in self.dom_analyzer.get_dominator_tree_children(block):

            self._rename_block(child, visited)

        

        for var_name, value in old_stacks.items():

            if self.stacks[var_name] and self.stacks[var_name][-1] == value:

                self.stacks[var_name].pop()

    

    def _new_ssa_name(self, var_name: str) -> str:

        self.value_counter += 1

        return f"{var_name}_{self.value_counter}"

    

    def _remove_alloc_load_store(self, function: Function, allocs: List[Instruction]) -> None:

        for block in function.blocks:

            new_instructions = []

            for inst in block.instructions:

                if inst.opcode not in [Opcode.ALLOC, Opcode.LOAD, Opcode.STORE]:

                    new_instructions.append(inst)

            block.instructions = new_instructions





你看看到底是谁的问题