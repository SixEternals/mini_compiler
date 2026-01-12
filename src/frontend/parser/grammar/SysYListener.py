# Generated from /home/pama/code/only_test/grammar/SysY.g4 by ANTLR 4.13.1
from antlr4 import *
if "." in __name__:
    from .SysYParser import SysYParser
else:
    from SysYParser import SysYParser

# This class defines a complete listener for a parse tree produced by SysYParser.
class SysYListener(ParseTreeListener):

    # Enter a parse tree produced by SysYParser#program.
    def enterProgram(self, ctx:SysYParser.ProgramContext):
        pass

    # Exit a parse tree produced by SysYParser#program.
    def exitProgram(self, ctx:SysYParser.ProgramContext):
        pass


    # Enter a parse tree produced by SysYParser#function.
    def enterFunction(self, ctx:SysYParser.FunctionContext):
        pass

    # Exit a parse tree produced by SysYParser#function.
    def exitFunction(self, ctx:SysYParser.FunctionContext):
        pass


    # Enter a parse tree produced by SysYParser#params.
    def enterParams(self, ctx:SysYParser.ParamsContext):
        pass

    # Exit a parse tree produced by SysYParser#params.
    def exitParams(self, ctx:SysYParser.ParamsContext):
        pass


    # Enter a parse tree produced by SysYParser#param.
    def enterParam(self, ctx:SysYParser.ParamContext):
        pass

    # Exit a parse tree produced by SysYParser#param.
    def exitParam(self, ctx:SysYParser.ParamContext):
        pass


    # Enter a parse tree produced by SysYParser#type.
    def enterType(self, ctx:SysYParser.TypeContext):
        pass

    # Exit a parse tree produced by SysYParser#type.
    def exitType(self, ctx:SysYParser.TypeContext):
        pass


    # Enter a parse tree produced by SysYParser#block.
    def enterBlock(self, ctx:SysYParser.BlockContext):
        pass

    # Exit a parse tree produced by SysYParser#block.
    def exitBlock(self, ctx:SysYParser.BlockContext):
        pass


    # Enter a parse tree produced by SysYParser#statement.
    def enterStatement(self, ctx:SysYParser.StatementContext):
        pass

    # Exit a parse tree produced by SysYParser#statement.
    def exitStatement(self, ctx:SysYParser.StatementContext):
        pass


    # Enter a parse tree produced by SysYParser#declaration.
    def enterDeclaration(self, ctx:SysYParser.DeclarationContext):
        pass

    # Exit a parse tree produced by SysYParser#declaration.
    def exitDeclaration(self, ctx:SysYParser.DeclarationContext):
        pass


    # Enter a parse tree produced by SysYParser#assignment.
    def enterAssignment(self, ctx:SysYParser.AssignmentContext):
        pass

    # Exit a parse tree produced by SysYParser#assignment.
    def exitAssignment(self, ctx:SysYParser.AssignmentContext):
        pass


    # Enter a parse tree produced by SysYParser#if_statement.
    def enterIf_statement(self, ctx:SysYParser.If_statementContext):
        pass

    # Exit a parse tree produced by SysYParser#if_statement.
    def exitIf_statement(self, ctx:SysYParser.If_statementContext):
        pass


    # Enter a parse tree produced by SysYParser#while_statement.
    def enterWhile_statement(self, ctx:SysYParser.While_statementContext):
        pass

    # Exit a parse tree produced by SysYParser#while_statement.
    def exitWhile_statement(self, ctx:SysYParser.While_statementContext):
        pass


    # Enter a parse tree produced by SysYParser#return_statement.
    def enterReturn_statement(self, ctx:SysYParser.Return_statementContext):
        pass

    # Exit a parse tree produced by SysYParser#return_statement.
    def exitReturn_statement(self, ctx:SysYParser.Return_statementContext):
        pass


    # Enter a parse tree produced by SysYParser#expression.
    def enterExpression(self, ctx:SysYParser.ExpressionContext):
        pass

    # Exit a parse tree produced by SysYParser#expression.
    def exitExpression(self, ctx:SysYParser.ExpressionContext):
        pass


    # Enter a parse tree produced by SysYParser#assignment_expression.
    def enterAssignment_expression(self, ctx:SysYParser.Assignment_expressionContext):
        pass

    # Exit a parse tree produced by SysYParser#assignment_expression.
    def exitAssignment_expression(self, ctx:SysYParser.Assignment_expressionContext):
        pass


    # Enter a parse tree produced by SysYParser#logical_or_expression.
    def enterLogical_or_expression(self, ctx:SysYParser.Logical_or_expressionContext):
        pass

    # Exit a parse tree produced by SysYParser#logical_or_expression.
    def exitLogical_or_expression(self, ctx:SysYParser.Logical_or_expressionContext):
        pass


    # Enter a parse tree produced by SysYParser#logical_and_expression.
    def enterLogical_and_expression(self, ctx:SysYParser.Logical_and_expressionContext):
        pass

    # Exit a parse tree produced by SysYParser#logical_and_expression.
    def exitLogical_and_expression(self, ctx:SysYParser.Logical_and_expressionContext):
        pass


    # Enter a parse tree produced by SysYParser#equality_expression.
    def enterEquality_expression(self, ctx:SysYParser.Equality_expressionContext):
        pass

    # Exit a parse tree produced by SysYParser#equality_expression.
    def exitEquality_expression(self, ctx:SysYParser.Equality_expressionContext):
        pass


    # Enter a parse tree produced by SysYParser#relational_expression.
    def enterRelational_expression(self, ctx:SysYParser.Relational_expressionContext):
        pass

    # Exit a parse tree produced by SysYParser#relational_expression.
    def exitRelational_expression(self, ctx:SysYParser.Relational_expressionContext):
        pass


    # Enter a parse tree produced by SysYParser#additive_expression.
    def enterAdditive_expression(self, ctx:SysYParser.Additive_expressionContext):
        pass

    # Exit a parse tree produced by SysYParser#additive_expression.
    def exitAdditive_expression(self, ctx:SysYParser.Additive_expressionContext):
        pass


    # Enter a parse tree produced by SysYParser#multiplicative_expression.
    def enterMultiplicative_expression(self, ctx:SysYParser.Multiplicative_expressionContext):
        pass

    # Exit a parse tree produced by SysYParser#multiplicative_expression.
    def exitMultiplicative_expression(self, ctx:SysYParser.Multiplicative_expressionContext):
        pass


    # Enter a parse tree produced by SysYParser#unary_expression.
    def enterUnary_expression(self, ctx:SysYParser.Unary_expressionContext):
        pass

    # Exit a parse tree produced by SysYParser#unary_expression.
    def exitUnary_expression(self, ctx:SysYParser.Unary_expressionContext):
        pass


    # Enter a parse tree produced by SysYParser#primary_expression.
    def enterPrimary_expression(self, ctx:SysYParser.Primary_expressionContext):
        pass

    # Exit a parse tree produced by SysYParser#primary_expression.
    def exitPrimary_expression(self, ctx:SysYParser.Primary_expressionContext):
        pass


    # Enter a parse tree produced by SysYParser#arguments.
    def enterArguments(self, ctx:SysYParser.ArgumentsContext):
        pass

    # Exit a parse tree produced by SysYParser#arguments.
    def exitArguments(self, ctx:SysYParser.ArgumentsContext):
        pass



del SysYParser