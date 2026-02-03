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
            
            # 正确的 IDom 查找逻辑：找到不被任何其他支配者支配的那个
            idom_candidate = None
            for candidate in doms:
                # 检查 candidate 是否不被任何其他支配者支配
                is_idom = True
                for other in doms:
                    if candidate != other and candidate in self.dominators[other]:
                        is_idom = False
                        break
                if is_idom:
                    idom_candidate = candidate
                    break
            
            if idom_candidate:
                self.idom[block] = idom_candidate
            else:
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
