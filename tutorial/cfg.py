from typing import List, Set, Dict
from ir import BasicBlock, Instruction, Opcode


class CFGBuilder:
    def __init__(self):
        pass
    
    def build_cfg(self, function) -> None:
        for block in function.blocks:
            self._build_block_edges(block)
    
    def _build_block_edges(self, block: BasicBlock) -> None:
        if not block.instructions:
            return
        
        last_inst = block.instructions[-1]
        
        if last_inst.opcode == Opcode.BR:
            target = last_inst.operands[0]
            block.add_successor(target)
            target.add_predecessor(block)
        
        elif last_inst.opcode == Opcode.BR_COND:
            true_block = last_inst.operands[1]
            false_block = last_inst.operands[2]
            block.add_successor(true_block)
            block.add_successor(false_block)
            true_block.add_predecessor(block)
            false_block.add_predecessor(block)
    
    def find_critical_edges(self, function) -> List[tuple]:
        critical_edges = []
        for block in function.blocks:
            for succ in block.successors:
                if block.is_critical(succ):
                    critical_edges.append((block, succ))
        return critical_edges
    
    def split_critical_edge(self, from_block: BasicBlock, to_block: BasicBlock, 
                            new_block_name: str) -> BasicBlock:
        new_block = BasicBlock(new_block_name)
        
        for i, succ in enumerate(from_block.successors):
            if succ == to_block:
                from_block.successors[i] = new_block
                break
        
        for i, pred in enumerate(to_block.predecessors):
            if pred == from_block:
                to_block.predecessors[i] = new_block
                break
        
        new_block.predecessors.append(from_block)
        new_block.successors.append(to_block)
        
        last_inst = from_block.instructions[-1]
        if last_inst.opcode == Opcode.BR:
            last_inst.operands[0] = new_block
        elif last_inst.opcode == Opcode.BR_COND:
            if last_inst.operands[1] == to_block:
                last_inst.operands[1] = new_block
            elif last_inst.operands[2] == to_block:
                last_inst.operands[2] = new_block
        
        br_inst = Instruction(Opcode.BR, [to_block])
        new_block.add_instruction(br_inst)
        
        return new_block
    
    def split_all_critical_edges(self, function) -> int:
        split_count = 0
        block_counter = 0
        
        while True:
            critical_edges = self.find_critical_edges(function)
            if not critical_edges:
                break
            
            from_block, to_block = critical_edges[0]
            new_block_name = f"{from_block.name}_split_{block_counter}"
            block_counter += 1
            
            new_block = self.split_critical_edge(from_block, to_block, new_block_name)
            function.blocks.append(new_block)
            split_count += 1
        
        return split_count
    
    def print_cfg(self, function) -> str:
        lines = []
        lines.append("Control Flow Graph:")
        lines.append("")
        
        for block in function.blocks:
            lines.append(f"{block.name}:")
            lines.append(f"  Predecessors: {[p.name for p in block.predecessors]}")
            lines.append(f"  Successors: {[s.name for s in block.successors]}")
            lines.append("")
        
        return "\n".join(lines)
