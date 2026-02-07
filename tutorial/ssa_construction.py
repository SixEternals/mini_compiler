from typing import List, Set, Dict, Optional
from ir import BasicBlock, Function, Instruction, Opcode, Value
from dominance import DominanceAnalyzer


class SSAConstructor:
    def __init__(self):
        self.dom_analyzer = DominanceAnalyzer()
        self.var_counters: Dict[str, int] = {}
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
        self._insert_initial_values(function)
        self._rename_variables(function)
        self._remove_alloc_load_store(function, allocs)
    
    def _insert_initial_values(self, function: Function) -> None:
        entry_block = function.entry
        if not entry_block:
            return
        
        # 保存初始值的SSA变量映射
        initial_ssa_values = {}
        
        # 在 entry 块的开头插入初始值定义
        for var_name, value in self.var_initial_values.items():
            new_name = self._new_ssa_name(var_name)
            new_value = Value(new_name, "i32")
            # 如果value是Value对象，使用它的操作数作为常量值
            if hasattr(value, 'operands') and len(value.operands) > 0:
                const_val = value.operands[0]
            else:
                const_val = value
            const_inst = Instruction(Opcode.CONST, [const_val], new_value)
            entry_block.instructions.insert(0, const_inst)
            # 保存初始值的SSA变量
            initial_ssa_values[var_name] = new_value
            # 更新栈顶值
            if var_name in self.stacks:
                self.stacks[var_name] = [new_value]
            else:
                self.stacks[var_name] = [new_value]
        
        # 替换var_initial_values为SSA变量
        self.var_initial_values = initial_ssa_values
    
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

        # 记录本块内对 stack 的修改，用于回溯
        pushed_vars: Dict[str, int] = {}
        # 核心：建立临时寄存器(%v0, %v1)到 SSA 值的映射
        replace_map: Dict[Value, Value] = {}

        # 1. 处理 PHI 节点：定义新的 SSA 名字
        for inst in block.instructions:
            if inst.opcode == Opcode.PHI:
                var_name = self.phi2var.get(inst)
                if var_name:
                    new_val = Value(self._new_ssa_name(var_name), "i32")
                    inst.result = new_val
                    self.stacks[var_name].append(new_val)
                    pushed_vars[var_name] = pushed_vars.get(var_name, 0) + 1

        # 2. 处理普通指令
        new_instructions = []
        for inst in block.instructions:
            if inst.opcode == Opcode.PHI:
                new_instructions.append(inst)
                continue

            # A. 替换所有操作数：无论什么指令，只要操作数在 replace_map 里或对应内存变量，就替换
            for i, op in enumerate(inst.operands):
                if isinstance(op, Value):
                    # 如果该值是之前某条 LOAD 的结果，替换它
                    if op in replace_map:
                        inst.operands[i] = replace_map[op]
                    # 如果该值是某个内存变量名（如 %n 在某些实现中），确保它是最新的
                    # (注意：通常只有 %v0 这种临时值需要映射)

            # B. 处理 LOAD：消除它，并将结果映射到当前 SSA 栈顶
            if inst.opcode == Opcode.LOAD:
                ptr = inst.operands[0]
                var_name = self.alloc2var.get(ptr)
                if var_name:
                    # 记录：以后看到 inst.result (%v0)，请使用 stack 里的最新值
                    replace_map[inst.result] = self.stacks[var_name][-1]
                # 注意：不把 LOAD 加入 new_instructions，实现自动删除

            # C. 处理 STORE：消除它，并产生新的 SSA 版本
            elif inst.opcode == Opcode.STORE:
                val_to_store = inst.operands[0]
                ptr = inst.operands[1]
                var_name = self.alloc2var.get(ptr)
                if var_name:
                    # 如果存的是个变量，先看这个变量有没有被 replace 过
                    actual_val = replace_map.get(val_to_store, val_to_store)
                    self.stacks[var_name].append(actual_val)
                    pushed_vars[var_name] = pushed_vars.get(var_name, 0) + 1
                # STORE 也不加入 new_instructions

            # D. 其他指令（ADD, CMP, RET 等）：保留并更新结果名
            else:
                # 如果指令有返回值且不是内存相关的，给结果起个新名字（可选，取决于是否需要全量 SSA）
                # 这里简单起见，保持原样，但操作数已经在 A 步骤更新过了
                new_instructions.append(inst)

        # 替换原有的指令列表
        block.instructions = new_instructions

        # 3. 为后继节点的 PHI 节点填充参数
        for succ in block.successors:
            for inst in succ.instructions:
                if inst.opcode == Opcode.PHI:
                    var_name = self.phi2var.get(inst)
                    if var_name:
                        current_val = self.stacks[var_name][-1]
                        # 找到对应 block.name 的那个槽位进行填充
                        for i, (val, pred_name) in enumerate(inst.operands):
                            if pred_name == block.name:
                                # 确保使用正确的SSA变量名
                                if block.name == "entry" and var_name in self.var_initial_values:
                                    # 在entry块中，使用初始定义的SSA变量
                                    current_val = self.var_initial_values[var_name]
                                inst.operands[i] = (current_val, block.name)

        # 4. 递归处理支配树子节点
        for child in self.dom_analyzer.get_dominator_tree_children(block):
            self._rename_block(child, visited)

        # 5. 回溯：弹出当前块推入的所有版本，恢复现场
        for var_name, count in pushed_vars.items():
            for _ in range(count):
                self.stacks[var_name].pop()
    
    def _new_ssa_name(self, var_name: str) -> str:
        if var_name not in self.var_counters:
            self.var_counters[var_name] = 0
        self.var_counters[var_name] += 1
        return f"{var_name}_{self.var_counters[var_name]}"
    
    def _remove_alloc_load_store(self, function: Function, allocs: List[Instruction]) -> None:
        # 由于在 _rename_block 中已经通过不添加到 new_instructions 实现了自动删除
        # 所以这个函数可以简化为仅处理 ALLOC 指令
        for block in function.blocks:
            new_instructions = []
            for inst in block.instructions:
                if inst.opcode != Opcode.ALLOC:
                    new_instructions.append(inst)
            block.instructions = new_instructions
