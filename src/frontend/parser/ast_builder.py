from antlr4 import *
from src.frontend.parser.grammar.SysYLexer import SysYLexer
from src.frontend.parser.grammar.SysYParser import SysYParser
from src.frontend.parser.grammar.SysYVisitor import SysYVisitor
from src.frontend.ast.ast_nodes import *

# AST构建器，使用Visitor模式
class ASTBuilder(SysYVisitor):
    # 重写visit方法，直接调用相应的方法
    # 此处ctx指的是tree，来自于    tree = parser.program()
    # 这里的visit相当于是个分发器，所有节点访问都会经过这里
    # child.accept(self)  # 这里会调用 visit()
    def visit(self, ctx):
        # 获取上下文类名
        ctx_class_name = type(ctx).__name__
        
        # ANTLR4的访问器方法命名是基于规则名称，而不是上下文类名
        # ProgramContext -> visitProgram
        if ctx_class_name.endswith('Context'):
            rule_name = ctx_class_name[:-7]  # 去掉'Context'后缀
            method_name = f'visit{rule_name}'
            
            if hasattr(self, method_name):
                # getattr(self, method_name)：根据字符串 method_name 从当前 ASTBuilder 实例里取出对应的 visitXxx 方法
                method = getattr(self, method_name)
                # 调用取出的方法并传入当前语法树节点 ctx，完成该节点的 AST 构建
                return method(ctx)
        
        # 如果没有对应的方法，调用默认的visitChildren方法
        return super().visitChildren(ctx)
    
    # 访问程序节点
    def visitProgram(self, ctx: SysYParser.ProgramContext):
        functions = [self.visit(func) for func in ctx.function()]
        return Program(functions)
    
    # 访问函数节点
    def visitFunction(self, ctx: SysYParser.FunctionContext):
        # 确保type_()返回的是TypeContext对象
        type_ctx = ctx.type_()
        if type_ctx is None:
            raise ValueError(f"Function must have a return type, ctx: {ctx.getText()}")
        
        # 直接调用visitType_方法，而不是通过visit方法间接调用
        return_type = self.visitType_(type_ctx)
        if return_type is None:
            raise ValueError(f"Failed to determine function return type, type_ctx: {type_ctx.getText()}")
            
        name = ctx.IDENT().getText()
        print(f"Function: {name}, return_type: {return_type}")
        
        params = self.visit(ctx.params()) if ctx.params() else []
        body = self.visit(ctx.block())
        return Function(return_type, name, params, body)
    
    # 访问参数列表
    def visitParams(self, ctx: SysYParser.ParamsContext):
        return [self.visit(param) for param in ctx.param()]
    
    # 访问参数节点
    def visitParam(self, ctx: SysYParser.ParamContext):
        # 直接调用visitType_方法，而不是通过visit方法间接调用
        param_type = self.visitType_(ctx.type_())
        name = ctx.IDENT().getText()
        return Param(param_type, name)
    
    # 访问类型节点
    def visitType_(self, ctx: SysYParser.TypeContext):
        # 检查是否有INT或VOID token
        if hasattr(ctx, 'INT') and ctx.INT() is not None:
            return 'int'
        elif hasattr(ctx, 'VOID') and ctx.VOID() is not None:
            return 'void'
        else:
            # 直接根据文本判断
            text = ctx.getText()
            if text == 'int':
                return 'int'
            elif text == 'void':
                return 'void'
            else:
                raise ValueError(f"Unknown type: {text}")
    
    # 访问块节点
    def visitBlock(self, ctx: SysYParser.BlockContext):
        statements = [self.visit(stmt) for stmt in ctx.statement()]
        return Block(statements)
    
    # 访问语句节点
    def visitStatement(self, ctx: SysYParser.StatementContext):
        if ctx.declaration():
            return self.visit(ctx.declaration())
        elif ctx.assignment():
            return self.visit(ctx.assignment())
        elif ctx.expression():
            return self.visit(ctx.expression())
        elif ctx.if_statement():
            return self.visit(ctx.if_statement())
        elif ctx.while_statement():
            return self.visit(ctx.while_statement())
        elif ctx.return_statement():
            return self.visit(ctx.return_statement())
        elif ctx.block():
            return self.visit(ctx.block())
        else:
            raise ValueError(f"Unknown statement type: {ctx.getText()}")
    
    # 访问声明节点
    def visitDeclaration(self, ctx: SysYParser.DeclarationContext):
        # 直接调用visitType_方法，而不是通过visit方法间接调用
        var_type = self.visitType_(ctx.type_())
        name = ctx.IDENT().getText()
        init_expr = self.visit(ctx.expression()) if ctx.expression() else None
        return Declaration(var_type, name, init_expr)
    
    # 访问赋值节点
    def visitAssignment(self, ctx: SysYParser.AssignmentContext):
        target = Identifier(ctx.IDENT().getText())
        expr = self.visit(ctx.expression())
        return Assignment(target, expr)
    
    # 访问if语句节点
    def visitIf_statement(self, ctx: SysYParser.If_statementContext):
        condition = self.visit(ctx.expression())
        then_branch = self.visit(ctx.statement(0))
        else_branch = self.visit(ctx.statement(1)) if ctx.ELSE() else None
        return IfStatement(condition, then_branch, else_branch)
    
    # 访问while语句节点
    def visitWhile_statement(self, ctx: SysYParser.While_statementContext):
        condition = self.visit(ctx.expression())
        body = self.visit(ctx.statement())
        return WhileStatement(condition, body)
    
    # 访问return语句节点
    def visitReturn_statement(self, ctx: SysYParser.Return_statementContext):
        expr = self.visit(ctx.expression()) if ctx.expression() else None
        return ReturnStatement(expr)
    
    # 访问表达式节点
    def visitExpression(self, ctx: SysYParser.ExpressionContext):
        return self.visit(ctx.assignment_expression())
    
    # 访问赋值表达式节点
    def visitAssignment_expression(self, ctx: SysYParser.Assignment_expressionContext):
        if ctx.ASSIGN():
            left = self.visit(ctx.logical_or_expression())
            right = self.visit(ctx.assignment_expression())
            return BinaryExpr('=', left, right)
        else:
            return self.visit(ctx.logical_or_expression())
    
    # 访问逻辑或表达式节点
    def visitLogical_or_expression(self, ctx: SysYParser.Logical_or_expressionContext):
        # 获取所有的AND表达式和OR操作符
        logical_and_exprs = ctx.logical_and_expression()
        or_ops = ctx.OR()
        
        if not or_ops:
            # 只有一个AND表达式
            return self.visit(logical_and_exprs[0])
        else:
            # 构建二元表达式链
            result = self.visit(logical_and_exprs[0])
            for i, op in enumerate(or_ops):
                result = BinaryExpr('||', result, self.visit(logical_and_exprs[i+1]))
            return result
    
    # 访问逻辑与表达式节点
    def visitLogical_and_expression(self, ctx: SysYParser.Logical_and_expressionContext):
        # 获取所有的相等性表达式和AND操作符
        equality_exprs = ctx.equality_expression()
        and_ops = ctx.AND()
        
        if not and_ops:
            # 只有一个相等性表达式
            return self.visit(equality_exprs[0])
        else:
            # 构建二元表达式链
            result = self.visit(equality_exprs[0])
            for i, op in enumerate(and_ops):
                result = BinaryExpr('&&', result, self.visit(equality_exprs[i+1]))
            return result
    
    # 访问相等性表达式节点
    def visitEquality_expression(self, ctx: SysYParser.Equality_expressionContext):
        # 获取所有的关系表达式和相等性操作符
        relational_exprs = ctx.relational_expression()
        eq_ops = ctx.EQ()
        ne_ops = ctx.NE()
        
        if not eq_ops and not ne_ops:
            # 只有一个关系表达式
            return self.visit(relational_exprs[0])
        else:
            # 构建二元表达式链
            result = self.visit(relational_exprs[0])
            for i in range(len(eq_ops) + len(ne_ops)):
                if i < len(eq_ops) and eq_ops[i]:
                    result = BinaryExpr('==', result, self.visit(relational_exprs[i+1]))
                elif i - len(eq_ops) < len(ne_ops) and ne_ops[i - len(eq_ops)]:
                    result = BinaryExpr('!=', result, self.visit(relational_exprs[i+1]))
            return result
    
    # 访问关系表达式节点
    def visitRelational_expression(self, ctx: SysYParser.Relational_expressionContext):
        # 获取所有的加法表达式和关系操作符
        additive_exprs = ctx.additive_expression()
        lt_ops = ctx.LT()
        le_ops = ctx.LE()
        gt_ops = ctx.GT()
        ge_ops = ctx.GE()
        
        if not lt_ops and not le_ops and not gt_ops and not ge_ops:
            # 只有一个加法表达式
            return self.visit(additive_exprs[0])
        else:
            # 构建二元表达式链
            result = self.visit(additive_exprs[0])
            for i in range(len(lt_ops) + len(le_ops) + len(gt_ops) + len(ge_ops)):
                if i < len(lt_ops) and lt_ops[i]:
                    result = BinaryExpr('<', result, self.visit(additive_exprs[i+1]))
                elif i - len(lt_ops) < len(le_ops) and le_ops[i - len(lt_ops)]:
                    result = BinaryExpr('<=', result, self.visit(additive_exprs[i+1]))
                elif i - len(lt_ops) - len(le_ops) < len(gt_ops) and gt_ops[i - len(lt_ops) - len(le_ops)]:
                    result = BinaryExpr('>', result, self.visit(additive_exprs[i+1]))
                elif i - len(lt_ops) - len(le_ops) - len(gt_ops) < len(ge_ops) and ge_ops[i - len(lt_ops) - len(le_ops) - len(gt_ops)]:
                    result = BinaryExpr('>=', result, self.visit(additive_exprs[i+1]))
            return result
    
    # 访问加法表达式节点
    def visitAdditive_expression(self, ctx: SysYParser.Additive_expressionContext):
        # 获取所有的乘法表达式和加减操作符
        multiplicative_exprs = ctx.multiplicative_expression()
        add_ops = ctx.ADD()
        sub_ops = ctx.SUB()
        
        if not add_ops and not sub_ops:
            # 只有一个乘法表达式
            return self.visit(multiplicative_exprs[0])
        else:
            # 构建二元表达式链
            result = self.visit(multiplicative_exprs[0])
            for i in range(len(add_ops) + len(sub_ops)):
                if i < len(add_ops) and add_ops[i]:
                    result = BinaryExpr('+', result, self.visit(multiplicative_exprs[i+1]))
                elif i - len(add_ops) < len(sub_ops) and sub_ops[i - len(add_ops)]:
                    result = BinaryExpr('-', result, self.visit(multiplicative_exprs[i+1]))
            return result
    
    # 访问乘法表达式节点
    def visitMultiplicative_expression(self, ctx: SysYParser.Multiplicative_expressionContext):
        # 获取所有的一元表达式和乘除模操作符
        unary_exprs = ctx.unary_expression()
        mul_ops = ctx.MUL()
        div_ops = ctx.DIV()
        mod_ops = ctx.MOD()
        
        if not mul_ops and not div_ops and not mod_ops:
            # 只有一个一元表达式
            return self.visit(unary_exprs[0])
        else:
            # 构建二元表达式链
            result = self.visit(unary_exprs[0])
            for i in range(len(mul_ops) + len(div_ops) + len(mod_ops)):
                if i < len(mul_ops) and mul_ops[i]:
                    result = BinaryExpr('*', result, self.visit(unary_exprs[i+1]))
                elif i - len(mul_ops) < len(div_ops) and div_ops[i - len(mul_ops)]:
                    result = BinaryExpr('/', result, self.visit(unary_exprs[i+1]))
                elif i - len(mul_ops) - len(div_ops) < len(mod_ops) and mod_ops[i - len(mul_ops) - len(div_ops)]:
                    result = BinaryExpr('%', result, self.visit(unary_exprs[i+1]))
            return result
    
    # 访问一元表达式节点
    def visitUnary_expression(self, ctx: SysYParser.Unary_expressionContext):
        if ctx.ADD():
            expr = self.visit(ctx.unary_expression())
            return UnaryExpr('+', expr)
        elif ctx.SUB():
            expr = self.visit(ctx.unary_expression())
            return UnaryExpr('-', expr)
        else:
            return self.visit(ctx.primary_expression())
    
    # 访问基本表达式节点
    def visitPrimary_expression(self, ctx: SysYParser.Primary_expressionContext):
        if ctx.IDENT():
            if ctx.LPAREN() and ctx.RPAREN():
                # 函数调用表达式
                name = ctx.IDENT().getText()
                args = []
                if ctx.arguments():
                    args = [self.visit(expr) for expr in ctx.arguments().expression()]
                return FunctionCall(name, args)
            else:
                # 普通标识符
                return Identifier(ctx.IDENT().getText())
        elif ctx.INTEGER():
            return Literal(int(ctx.INTEGER().getText()))
        elif ctx.STRING():
            return StringLiteral(ctx.STRING().getText())
        elif ctx.LPAREN() and ctx.RPAREN():
            return self.visit(ctx.expression())
        else:
            raise ValueError(f"Unknown primary expression: {ctx.getText()}")

# 解析文件并构建AST
def parse_file(file_path):
    # 使用UTF-8编码读取文件
    input_stream = FileStream(file_path, encoding='utf-8')
    lexer = SysYLexer(input_stream)
    token_stream = CommonTokenStream(lexer)
    parser = SysYParser(token_stream)
    tree = parser.program()
    
    ast_builder = ASTBuilder()
    ast = ast_builder.visit(tree)
    
    return ast
