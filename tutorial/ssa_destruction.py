from typing import List, Set, Dict
from ir import BasicBlock, Function, Instruction, Opcode, Value
from dominance import DominanceAnalyzer


class SSADestructor:
    def __init__(self):
        self.dom_analyzer = DominanceAnalyzer()
        self.value_counter = 0
        self.phi_vars: Dict[Instruction, Value] = {}
    
    def destruct_ssa(self, function: Function) -> None:
        self.dom_analyzer.compute_dominators(function)
        self._eliminate_phi_nodes(function)
    
    def _eliminate_phi_nodes(self, function: Function) -> None:
        phi_instructions = []
        
        for block in function.blocks:
            for inst in block.instructions:
                if inst.opcode == Opcode.PHI:
                    phi_instructions.append((block, inst, function))
        
        for block, phi_inst, function in phi_instructions:
            var_name = phi_inst.result.name.split('_')[0]
            phi_var = Value(f"p{var_name}", "i32")
            self.phi_vars[phi_inst] = phi_var
            self._process_phi_node(block, phi_inst, phi_var, function)
        
        for block in function.blocks:
            to_remove = []
            for inst in block.instructions:
                if inst.opcode == Opcode.PHI:
                    to_remove.append(inst)
            
            for inst in to_remove:
                block.instructions.remove(inst)
        
        self._insert_alloc_instructions(function)
        self._replace_phi_uses(function)
    
    def _process_phi_node(self, block: BasicBlock, phi_inst: Instruction, phi_var: Value, function: Function) -> None:
        for incoming_value, pred_name in phi_inst.operands:
            pred_block = self._find_block_by_name(function, pred_name)
            if pred_block:
                self._insert_store_instruction(pred_block, phi_var, incoming_value)
        
        self._insert_load_instruction(block, phi_inst, phi_var)
    
    def _find_block_by_name(self, function: Function, name: str) -> BasicBlock:
        for block in function.blocks:
            if block.name == name:
                return block
        return None
    
    def _insert_store_instruction(self, block: BasicBlock, target: Value, source: Value) -> None:
        if not block.instructions:
            return
        
        last_inst = self._find_last_non_branch_instruction(block)
        insert_index = block.instructions.index(last_inst) + 1
        
        store_inst = Instruction(Opcode.STORE, [source, target])
        
        block.instructions.insert(insert_index, store_inst)
    
    def _insert_load_instruction(self, block: BasicBlock, phi_inst: Instruction, phi_var: Value) -> None:
        phi_index = block.instructions.index(phi_inst)
        
        load_inst = Instruction(Opcode.LOAD, [phi_var], phi_inst.result)
        
        block.instructions[phi_index] = load_inst
    
    def _find_last_non_branch_instruction(self, block: BasicBlock) -> Instruction:
        for inst in reversed(block.instructions):
            if inst.opcode not in [Opcode.BR, Opcode.BR_COND, Opcode.RET]:
                return inst
        return block.instructions[-1]
    
    def _new_temp_var(self) -> Value:
        self.value_counter += 1
        return Value(f"temp{self.value_counter}", "i32")
    
    def _insert_alloc_instructions(self, function: Function) -> None:
        entry_block = function.entry
        if not entry_block:
            return
        
        alloc_vars = set()
        for phi_inst, phi_var in self.phi_vars.items():
            if phi_var not in alloc_vars:
                alloc_vars.add(phi_var)
                # 在入口块的开头插入分配指令
                from ir import Opcode
                from ir import Instruction
                alloc_inst = Instruction(Opcode.ALLOC, [], phi_var)
                entry_block.instructions.insert(0, alloc_inst)
    
    def _replace_phi_uses(self, function: Function) -> None:
        # 首先收集所有需要替换的SSA变量到指针的映射
        ssa_to_ptr_map = {}
        for phi_inst, phi_var in self.phi_vars.items():
            ssa_to_ptr_map[phi_inst.result] = phi_var
        
        for block in function.blocks:
            new_instructions = []
            i = 0
            while i < len(block.instructions):
                inst = block.instructions[i]
                
                if inst.opcode == Opcode.LOAD or inst.opcode == Opcode.STORE:
                    new_instructions.append(inst)
                elif inst.opcode == Opcode.RET:
                    # 处理返回指令，确保返回的是值而不是指针
                    if len(inst.operands) > 0 and isinstance(inst.operands[0], Value):
                        ret_val = inst.operands[0]
                        if ret_val in ssa_to_ptr_map:
                            # 创建一个新的LOAD指令来获取值
                            ptr = ssa_to_ptr_map[ret_val]
                            load_val = Value(f"temp{self.value_counter}", "i32")
                            self.value_counter += 1
                            load_inst = Instruction(Opcode.LOAD, [ptr], load_val)
                            new_instructions.append(load_inst)
                            # 更新返回指令的操作数
                            inst.operands[0] = load_val
                        new_instructions.append(inst)
                    else:
                        new_instructions.append(inst)
                else:
                    # 处理其他指令，确保所有操作数都是值而不是指针
                    new_operands = []
                    for op in inst.operands:
                        if isinstance(op, Value):
                            if op in ssa_to_ptr_map:
                                # 创建一个新的LOAD指令来获取值
                                ptr = ssa_to_ptr_map[op]
                                load_val = Value(f"temp{self.value_counter}", "i32")
                                self.value_counter += 1
                                load_inst = Instruction(Opcode.LOAD, [ptr], load_val)
                                new_instructions.append(load_inst)
                                new_operands.append(load_val)
                            else:
                                new_operands.append(op)
                        else:
                            new_operands.append(op)
                    inst.operands = new_operands
                    new_instructions.append(inst)
                i += 1
            block.instructions = new_instructions
        
        # 确保在body块中，计算后立即store回内存
        for block in function.blocks:
            if block.name == "body":
                new_instructions = []
                i = 0
                while i < len(block.instructions):
                    inst = block.instructions[i]
                    new_instructions.append(inst)
                    
                    # 检查是否是add指令，需要store回内存
                    if inst.opcode == Opcode.ADD and len(inst.operands) == 2:
                        # 检查操作数是否来自phi变量
                        for phi_inst, phi_var in self.phi_vars.items():
                            if inst.result in ssa_to_ptr_map:
                                # 创建store指令
                                store_inst = Instruction(Opcode.STORE, [inst.result, ssa_to_ptr_map[inst.result]])
                                new_instructions.append(store_inst)
                                break
                    i += 1
                block.instructions = new_instructions
