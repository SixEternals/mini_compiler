# Pass基础类
class Pass:
    def __init__(self, name):
        self.name = name
    
    def run(self, ast):
        raise NotImplementedError("Subclasses must implement run method")

# Pass管理器
class PassManager:
    def __init__(self):
        self.passes = []
    
    def add_pass(self, pass_):
        self.passes.append(pass_)
    
    def run_passes(self, ast):
        current_ast = ast
        for pass_ in self.passes:
            current_ast = pass_.run(current_ast)
        return current_ast
