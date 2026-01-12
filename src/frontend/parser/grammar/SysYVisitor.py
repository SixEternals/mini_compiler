# Generated from grammar/SysY.g4 by ANTLR 4.13.1
from antlr4 import *
if "." in __name__:
    from .SysYParser import SysYParser
else:
    from SysYParser import SysYParser

# This class defines a complete generic visitor for a parse tree produced by SysYParser.

class SysYVisitor(ParseTreeVisitor):

    # Visit a parse tree produced by SysYParser#program.
    def visitProgram(self, ctx:SysYParser.ProgramContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#function.
    def visitFunction(self, ctx:SysYParser.FunctionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#params.
    def visitParams(self, ctx:SysYParser.ParamsContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#param.
    def visitParam(self, ctx:SysYParser.ParamContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#type.
    def visitType(self, ctx:SysYParser.TypeContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#block.
    def visitBlock(self, ctx:SysYParser.BlockContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#statement.
    def visitStatement(self, ctx:SysYParser.StatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#declaration.
    def visitDeclaration(self, ctx:SysYParser.DeclarationContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#assignment.
    def visitAssignment(self, ctx:SysYParser.AssignmentContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#if_statement.
    def visitIf_statement(self, ctx:SysYParser.If_statementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#while_statement.
    def visitWhile_statement(self, ctx:SysYParser.While_statementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#return_statement.
    def visitReturn_statement(self, ctx:SysYParser.Return_statementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#expression.
    def visitExpression(self, ctx:SysYParser.ExpressionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#assignment_expression.
    def visitAssignment_expression(self, ctx:SysYParser.Assignment_expressionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#logical_or_expression.
    def visitLogical_or_expression(self, ctx:SysYParser.Logical_or_expressionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#logical_and_expression.
    def visitLogical_and_expression(self, ctx:SysYParser.Logical_and_expressionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#equality_expression.
    def visitEquality_expression(self, ctx:SysYParser.Equality_expressionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#relational_expression.
    def visitRelational_expression(self, ctx:SysYParser.Relational_expressionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#additive_expression.
    def visitAdditive_expression(self, ctx:SysYParser.Additive_expressionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#multiplicative_expression.
    def visitMultiplicative_expression(self, ctx:SysYParser.Multiplicative_expressionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#unary_expression.
    def visitUnary_expression(self, ctx:SysYParser.Unary_expressionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#primary_expression.
    def visitPrimary_expression(self, ctx:SysYParser.Primary_expressionContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by SysYParser#arguments.
    def visitArguments(self, ctx:SysYParser.ArgumentsContext):
        return self.visitChildren(ctx)



del SysYParser