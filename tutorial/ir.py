from typing import List, Dict, Set, Optional, Any
from dataclasses import dataclass, field
from enum import Enum


class Opcode(Enum):
    ALLOC = "alloc"
    STORE = "store"
    LOAD = "load"
    ADD = "add"
    SUB = "sub"
    MUL = "mul"
    DIV = "div"
    CMP_GT = "cmp_gt"
    CMP_LT = "cmp_lt"
    CMP_EQ = "cmp_eq"
    BR = "br"
    BR_COND = "br_cond"
    PHI = "phi"
    CALL = "call"
    RET = "ret"
    CONST = "const"


@dataclass
class Value:
    name: str
    type_: str = "i32"
    is_constant: bool = False
    
    def __hash__(self):
        return hash((self.name, self.type_, self.is_constant))
    
    def __eq__(self, other):
        if not isinstance(other, Value):
            return False
        return self.name == other.name and self.type_ == other.type_ and self.is_constant == other.is_constant
    
    def __str__(self):
        if self.is_constant:
            return self.name
        return f"%{self.name}"


@dataclass
class Instruction:
    opcode: Opcode
    operands: List[Any] = field(default_factory=list)
    result: Optional[Value] = None
    comment: str = ""
    
    def __hash__(self):
        return hash((self.opcode, id(self)))
    
    def __eq__(self, other):
        return self is other
    
    def __str__(self):
        if self.opcode == Opcode.PHI:
            phi_args = []
            for op in self.operands:
                val = op[0]
                block = op[1]
                val_str = f"%{val.name}" if hasattr(val, 'name') else str(val)
                block_str = f"%{block.name}" if hasattr(block, 'name') else str(block)
                phi_args.append(f"[{val_str}, {block_str}]")
            return f"{self.result} = phi({', '.join(phi_args)})"
        elif self.opcode == Opcode.BR:
            target = self.operands[0]
            return f"br %{target.name}" if hasattr(target, 'name') else f"br {str(target)}"
        elif self.opcode == Opcode.BR_COND:
            cond = self.operands[0]
            true_block = self.operands[1]
            false_block = self.operands[2]
            cond_str = f"%{cond.name}" if hasattr(cond, 'name') else str(cond)
            true_str = f"%{true_block.name}" if hasattr(true_block, 'name') else str(true_block)
            false_str = f"%{false_block.name}" if hasattr(false_block, 'name') else str(false_block)
            return f"br {cond_str}, {true_str}, {false_str}"
        elif self.opcode == Opcode.RET:
            if self.operands:
                val = self.operands[0]
                return f"ret %{val.name}" if hasattr(val, 'name') else f"ret {str(val)}"
            return "ret"
        elif self.opcode == Opcode.CALL:
            args = ", ".join([f"%{op.name}" if hasattr(op, 'name') else str(op) for op in self.operands[1:]])
            return f"{self.result} = call @{self.operands[0]}({args})"
        elif self.opcode == Opcode.CONST:
            if self.operands:
                op = self.operands[0]
                if isinstance(op, Value):
                    if op.name == "undef":
                        return f"{self.result} = undef"
                    if op.is_constant:
                        return f"{self.result} = {op.name}"
                    return f"{self.result} = %{op.name}"
                else:
                    return f"{self.result} = {str(op)}"
            return f"{self.result} = undef"
        elif self.result:
            ops = ", ".join([str(op) if isinstance(op, Value) and op.is_constant else (f"%{op.name}" if hasattr(op, 'name') else str(op)) for op in self.operands])
            return f"{self.result} = {self.opcode.value} {ops}"
        else:
            ops = ", ".join([str(op) if isinstance(op, Value) and op.is_constant else (f"%{op.name}" if hasattr(op, 'name') else str(op)) for op in self.operands])
            return f"{self.opcode.value} {ops}"


@dataclass
class BasicBlock:
    name: str
    instructions: List[Instruction] = field(default_factory=list)
    predecessors: List['BasicBlock'] = field(default_factory=list)
    successors: List['BasicBlock'] = field(default_factory=list)
    idom: Optional['BasicBlock'] = None
    dominance_frontier: Set['BasicBlock'] = field(default_factory=set)
    phi_instructions: List[Instruction] = field(default_factory=list)
    
    def __hash__(self):
        return hash(self.name)
    
    def __eq__(self, other):
        if not isinstance(other, BasicBlock):
            return False
        return self.name == other.name
    
    def __str__(self):
        lines = [f"{self.name}:"]
        for inst in self.instructions:
            lines.append(f"    {inst}")
        return "\n".join(lines)
    
    def add_instruction(self, inst: Instruction):
        self.instructions.append(inst)
    
    def add_predecessor(self, pred: 'BasicBlock'):
        if pred not in self.predecessors:
            self.predecessors.append(pred)
    
    def add_successor(self, succ: 'BasicBlock'):
        if succ not in self.successors:
            self.successors.append(succ)
    
    def is_critical(self, other: 'BasicBlock') -> bool:
        return len(self.successors) > 1 and len(other.predecessors) > 1


@dataclass
class Function:
    name: str
    params: List[Value] = field(default_factory=list)
    blocks: List[BasicBlock] = field(default_factory=list)
    entry: Optional[BasicBlock] = None
    variables: Dict[str, Value] = field(default_factory=dict)
    
    def __str__(self):
        params_str = ", ".join([f"{p.type_} %{p.name}" for p in self.params])
        lines = [f"define {params_str} @{self.name} {{", ""]
        for block in self.blocks:
            lines.append(str(block))
            lines.append("")
        lines.append("}")
        return "\n".join(lines)
    
    def add_block(self, block: BasicBlock):
        self.blocks.append(block)
        if not self.entry:
            self.entry = block
    
    def get_block(self, name: str) -> Optional[BasicBlock]:
        for block in self.blocks:
            if block.name == name:
                return block
        return None
    
    def get_variable(self, name: str) -> Optional[Value]:
        return self.variables.get(name)
    
    def add_variable(self, name: str, type_: str = "i32"):
        if name not in self.variables:
            self.variables[name] = Value(name, type_)
        return self.variables[name]


class IRBuilder:
    def __init__(self):
        self.current_block: Optional[BasicBlock] = None
        self.current_function: Optional[Function] = None
        self.value_counter = 0
    
    def new_value(self, name: str = None, type_: str = "i32") -> Value:
        if name is None:
            name = f"v{self.value_counter}"
            self.value_counter += 1
        return Value(name, type_)
    
    def create_function(self, name: str, params: List[Value] = None) -> Function:
        if params is None:
            params = []
        func = Function(name, params)
        self.current_function = func
        return func
    
    def create_block(self, name: str) -> BasicBlock:
        block = BasicBlock(name)
        if self.current_function:
            self.current_function.add_block(block)
        self.current_block = block
        return block
    
    def set_block(self, block: BasicBlock):
        self.current_block = block
    
    def create_alloc(self, var_name: str) -> Instruction:
        result = self.new_value(f"p{var_name}")
        inst = Instruction(Opcode.ALLOC, [], result)
        self.current_block.add_instruction(inst)
        return inst
    
    def create_store(self, value: Value, ptr: Value) -> Instruction:
        inst = Instruction(Opcode.STORE, [value, ptr])
        self.current_block.add_instruction(inst)
        return inst
    
    def create_load(self, ptr: Value) -> Instruction:
        result = self.new_value()
        inst = Instruction(Opcode.LOAD, [ptr], result)
        self.current_block.add_instruction(inst)
        return inst
    
    def create_add(self, left: Value, right: Value) -> Instruction:
        result = self.new_value()
        inst = Instruction(Opcode.ADD, [left, right], result)
        self.current_block.add_instruction(inst)
        return inst
    
    def create_sub(self, left: Value, right: Value) -> Instruction:
        result = self.new_value()
        inst = Instruction(Opcode.SUB, [left, right], result)
        self.current_block.add_instruction(inst)
        return inst
    
    def create_mul(self, left: Value, right: Value) -> Instruction:
        result = self.new_value()
        inst = Instruction(Opcode.MUL, [left, right], result)
        self.current_block.add_instruction(inst)
        return inst
    
    def create_cmp_gt(self, left: Value, right: Value) -> Instruction:
        result = self.new_value()
        inst = Instruction(Opcode.CMP_GT, [left, right], result)
        self.current_block.add_instruction(inst)
        return inst
    
    def create_cmp_lt(self, left: Value, right: Value) -> Instruction:
        result = self.new_value()
        inst = Instruction(Opcode.CMP_LT, [left, right], result)
        self.current_block.add_instruction(inst)
        return inst
    
    def create_br(self, target: BasicBlock) -> Instruction:
        inst = Instruction(Opcode.BR, [target])
        self.current_block.add_instruction(inst)
        return inst
    
    def create_br_cond(self, cond: Value, true_block: BasicBlock, false_block: BasicBlock) -> Instruction:
        inst = Instruction(Opcode.BR_COND, [cond, true_block, false_block])
        self.current_block.add_instruction(inst)
        return inst
    
    def create_phi(self, incoming: List[tuple]) -> Instruction:
        result = self.new_value()
        inst = Instruction(Opcode.PHI, incoming, result)
        self.current_block.add_instruction(inst)
        return inst
    
    def create_ret(self, value: Value = None) -> Instruction:
        if value:
            inst = Instruction(Opcode.RET, [value])
        else:
            inst = Instruction(Opcode.RET, [])
        self.current_block.add_instruction(inst)
        return inst
    
    def create_call(self, func_name: str, args: List[Value]) -> Instruction:
        result = self.new_value()
        inst = Instruction(Opcode.CALL, [func_name] + args, result)
        self.current_block.add_instruction(inst)
        return inst
