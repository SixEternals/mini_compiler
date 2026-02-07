# Generated from /home/pama/code/only_test/grammar/SysY.g4 by ANTLR 4.13.1
# encoding: utf-8
from antlr4 import *
from io import StringIO
import sys
if sys.version_info[1] > 5:
	from typing import TextIO
else:
	from typing.io import TextIO

def serializedATN():
    return [
        4,1,33,213,2,0,7,0,2,1,7,1,2,2,7,2,2,3,7,3,2,4,7,4,2,5,7,5,2,6,7,
        6,2,7,7,7,2,8,7,8,2,9,7,9,2,10,7,10,2,11,7,11,2,12,7,12,2,13,7,13,
        2,14,7,14,2,15,7,15,2,16,7,16,2,17,7,17,2,18,7,18,2,19,7,19,2,20,
        7,20,2,21,7,21,2,22,7,22,1,0,4,0,48,8,0,11,0,12,0,49,1,1,1,1,1,1,
        1,1,3,1,56,8,1,1,1,1,1,1,1,1,2,1,2,1,2,5,2,64,8,2,10,2,12,2,67,9,
        2,1,3,1,3,1,3,1,4,1,4,1,5,1,5,5,5,76,8,5,10,5,12,5,79,9,5,1,5,1,
        5,1,6,1,6,1,6,1,6,1,6,1,6,1,6,1,6,1,6,1,6,1,6,1,6,1,6,1,6,1,6,3,
        6,98,8,6,1,7,1,7,1,7,1,7,3,7,104,8,7,1,8,1,8,1,8,1,8,1,9,1,9,1,9,
        1,9,1,9,1,9,1,9,3,9,117,8,9,1,10,1,10,1,10,1,10,1,10,1,10,1,11,1,
        11,3,11,127,8,11,1,12,1,12,1,13,1,13,1,13,3,13,134,8,13,1,14,1,14,
        1,14,5,14,139,8,14,10,14,12,14,142,9,14,1,15,1,15,1,15,5,15,147,
        8,15,10,15,12,15,150,9,15,1,16,1,16,1,16,5,16,155,8,16,10,16,12,
        16,158,9,16,1,17,1,17,1,17,5,17,163,8,17,10,17,12,17,166,9,17,1,
        18,1,18,1,18,5,18,171,8,18,10,18,12,18,174,9,18,1,19,1,19,1,19,5,
        19,179,8,19,10,19,12,19,182,9,19,1,20,1,20,1,20,3,20,187,8,20,1,
        21,1,21,1,21,3,21,192,8,21,1,21,3,21,195,8,21,1,21,1,21,1,21,1,21,
        1,21,1,21,3,21,203,8,21,1,22,1,22,1,22,5,22,208,8,22,10,22,12,22,
        211,9,22,1,22,0,0,23,0,2,4,6,8,10,12,14,16,18,20,22,24,26,28,30,
        32,34,36,38,40,42,44,0,5,1,0,1,2,1,0,13,14,1,0,15,18,1,0,8,9,1,0,
        10,12,216,0,47,1,0,0,0,2,51,1,0,0,0,4,60,1,0,0,0,6,68,1,0,0,0,8,
        71,1,0,0,0,10,73,1,0,0,0,12,97,1,0,0,0,14,99,1,0,0,0,16,105,1,0,
        0,0,18,109,1,0,0,0,20,118,1,0,0,0,22,124,1,0,0,0,24,128,1,0,0,0,
        26,130,1,0,0,0,28,135,1,0,0,0,30,143,1,0,0,0,32,151,1,0,0,0,34,159,
        1,0,0,0,36,167,1,0,0,0,38,175,1,0,0,0,40,186,1,0,0,0,42,202,1,0,
        0,0,44,204,1,0,0,0,46,48,3,2,1,0,47,46,1,0,0,0,48,49,1,0,0,0,49,
        47,1,0,0,0,49,50,1,0,0,0,50,1,1,0,0,0,51,52,3,8,4,0,52,53,5,28,0,
        0,53,55,5,22,0,0,54,56,3,4,2,0,55,54,1,0,0,0,55,56,1,0,0,0,56,57,
        1,0,0,0,57,58,5,23,0,0,58,59,3,10,5,0,59,3,1,0,0,0,60,65,3,6,3,0,
        61,62,5,27,0,0,62,64,3,6,3,0,63,61,1,0,0,0,64,67,1,0,0,0,65,63,1,
        0,0,0,65,66,1,0,0,0,66,5,1,0,0,0,67,65,1,0,0,0,68,69,3,8,4,0,69,
        70,5,28,0,0,70,7,1,0,0,0,71,72,7,0,0,0,72,9,1,0,0,0,73,77,5,24,0,
        0,74,76,3,12,6,0,75,74,1,0,0,0,76,79,1,0,0,0,77,75,1,0,0,0,77,78,
        1,0,0,0,78,80,1,0,0,0,79,77,1,0,0,0,80,81,5,25,0,0,81,11,1,0,0,0,
        82,83,3,14,7,0,83,84,5,26,0,0,84,98,1,0,0,0,85,86,3,16,8,0,86,87,
        5,26,0,0,87,98,1,0,0,0,88,89,3,24,12,0,89,90,5,26,0,0,90,98,1,0,
        0,0,91,98,3,18,9,0,92,98,3,20,10,0,93,94,3,22,11,0,94,95,5,26,0,
        0,95,98,1,0,0,0,96,98,3,10,5,0,97,82,1,0,0,0,97,85,1,0,0,0,97,88,
        1,0,0,0,97,91,1,0,0,0,97,92,1,0,0,0,97,93,1,0,0,0,97,96,1,0,0,0,
        98,13,1,0,0,0,99,100,3,8,4,0,100,103,5,28,0,0,101,102,5,7,0,0,102,
        104,3,24,12,0,103,101,1,0,0,0,103,104,1,0,0,0,104,15,1,0,0,0,105,
        106,5,28,0,0,106,107,5,7,0,0,107,108,3,24,12,0,108,17,1,0,0,0,109,
        110,5,3,0,0,110,111,5,22,0,0,111,112,3,24,12,0,112,113,5,23,0,0,
        113,116,3,12,6,0,114,115,5,4,0,0,115,117,3,12,6,0,116,114,1,0,0,
        0,116,117,1,0,0,0,117,19,1,0,0,0,118,119,5,5,0,0,119,120,5,22,0,
        0,120,121,3,24,12,0,121,122,5,23,0,0,122,123,3,12,6,0,123,21,1,0,
        0,0,124,126,5,6,0,0,125,127,3,24,12,0,126,125,1,0,0,0,126,127,1,
        0,0,0,127,23,1,0,0,0,128,129,3,26,13,0,129,25,1,0,0,0,130,133,3,
        28,14,0,131,132,5,7,0,0,132,134,3,26,13,0,133,131,1,0,0,0,133,134,
        1,0,0,0,134,27,1,0,0,0,135,140,3,30,15,0,136,137,5,20,0,0,137,139,
        3,30,15,0,138,136,1,0,0,0,139,142,1,0,0,0,140,138,1,0,0,0,140,141,
        1,0,0,0,141,29,1,0,0,0,142,140,1,0,0,0,143,148,3,32,16,0,144,145,
        5,19,0,0,145,147,3,32,16,0,146,144,1,0,0,0,147,150,1,0,0,0,148,146,
        1,0,0,0,148,149,1,0,0,0,149,31,1,0,0,0,150,148,1,0,0,0,151,156,3,
        34,17,0,152,153,7,1,0,0,153,155,3,34,17,0,154,152,1,0,0,0,155,158,
        1,0,0,0,156,154,1,0,0,0,156,157,1,0,0,0,157,33,1,0,0,0,158,156,1,
        0,0,0,159,164,3,36,18,0,160,161,7,2,0,0,161,163,3,36,18,0,162,160,
        1,0,0,0,163,166,1,0,0,0,164,162,1,0,0,0,164,165,1,0,0,0,165,35,1,
        0,0,0,166,164,1,0,0,0,167,172,3,38,19,0,168,169,7,3,0,0,169,171,
        3,38,19,0,170,168,1,0,0,0,171,174,1,0,0,0,172,170,1,0,0,0,172,173,
        1,0,0,0,173,37,1,0,0,0,174,172,1,0,0,0,175,180,3,40,20,0,176,177,
        7,4,0,0,177,179,3,40,20,0,178,176,1,0,0,0,179,182,1,0,0,0,180,178,
        1,0,0,0,180,181,1,0,0,0,181,39,1,0,0,0,182,180,1,0,0,0,183,184,7,
        3,0,0,184,187,3,40,20,0,185,187,3,42,21,0,186,183,1,0,0,0,186,185,
        1,0,0,0,187,41,1,0,0,0,188,194,5,28,0,0,189,191,5,22,0,0,190,192,
        3,44,22,0,191,190,1,0,0,0,191,192,1,0,0,0,192,193,1,0,0,0,193,195,
        5,23,0,0,194,189,1,0,0,0,194,195,1,0,0,0,195,203,1,0,0,0,196,203,
        5,29,0,0,197,203,5,30,0,0,198,199,5,22,0,0,199,200,3,24,12,0,200,
        201,5,23,0,0,201,203,1,0,0,0,202,188,1,0,0,0,202,196,1,0,0,0,202,
        197,1,0,0,0,202,198,1,0,0,0,203,43,1,0,0,0,204,209,3,24,12,0,205,
        206,5,27,0,0,206,208,3,24,12,0,207,205,1,0,0,0,208,211,1,0,0,0,209,
        207,1,0,0,0,209,210,1,0,0,0,210,45,1,0,0,0,211,209,1,0,0,0,20,49,
        55,65,77,97,103,116,126,133,140,148,156,164,172,180,186,191,194,
        202,209
    ]

class SysYParser ( Parser ):

    grammarFileName = "SysY.g4"

    atn = ATNDeserializer().deserialize(serializedATN())

    decisionsToDFA = [ DFA(ds, i) for i, ds in enumerate(atn.decisionToState) ]

    sharedContextCache = PredictionContextCache()

    literalNames = [ "<INVALID>", "'int'", "'void'", "'if'", "'else'", "'while'", 
                     "'return'", "'='", "'+'", "'-'", "'*'", "'/'", "'%'", 
                     "'=='", "'!='", "'<'", "'<='", "'>'", "'>='", "'&&'", 
                     "'||'", "'!'", "'('", "')'", "'{'", "'}'", "';'", "','" ]

    symbolicNames = [ "<INVALID>", "INT", "VOID", "IF", "ELSE", "WHILE", 
                      "RETURN", "ASSIGN", "ADD", "SUB", "MUL", "DIV", "MOD", 
                      "EQ", "NE", "LT", "LE", "GT", "GE", "AND", "OR", "NOT", 
                      "LPAREN", "RPAREN", "LBRACE", "RBRACE", "SEMI", "COMMA", 
                      "IDENT", "INTEGER", "STRING", "WS", "COMMENT", "LINE_COMMENT" ]

    RULE_program = 0
    RULE_function = 1
    RULE_params = 2
    RULE_param = 3
    RULE_type = 4
    RULE_block = 5
    RULE_statement = 6
    RULE_declaration = 7
    RULE_assignment = 8
    RULE_if_statement = 9
    RULE_while_statement = 10
    RULE_return_statement = 11
    RULE_expression = 12
    RULE_assignment_expression = 13
    RULE_logical_or_expression = 14
    RULE_logical_and_expression = 15
    RULE_equality_expression = 16
    RULE_relational_expression = 17
    RULE_additive_expression = 18
    RULE_multiplicative_expression = 19
    RULE_unary_expression = 20
    RULE_primary_expression = 21
    RULE_arguments = 22

    ruleNames =  [ "program", "function", "params", "param", "type", "block", 
                   "statement", "declaration", "assignment", "if_statement", 
                   "while_statement", "return_statement", "expression", 
                   "assignment_expression", "logical_or_expression", "logical_and_expression", 
                   "equality_expression", "relational_expression", "additive_expression", 
                   "multiplicative_expression", "unary_expression", "primary_expression", 
                   "arguments" ]

    EOF = Token.EOF
    INT=1
    VOID=2
    IF=3
    ELSE=4
    WHILE=5
    RETURN=6
    ASSIGN=7
    ADD=8
    SUB=9
    MUL=10
    DIV=11
    MOD=12
    EQ=13
    NE=14
    LT=15
    LE=16
    GT=17
    GE=18
    AND=19
    OR=20
    NOT=21
    LPAREN=22
    RPAREN=23
    LBRACE=24
    RBRACE=25
    SEMI=26
    COMMA=27
    IDENT=28
    INTEGER=29
    STRING=30
    WS=31
    COMMENT=32
    LINE_COMMENT=33

    def __init__(self, input:TokenStream, output:TextIO = sys.stdout):
        super().__init__(input, output)
        self.checkVersion("4.13.1")
        self._interp = ParserATNSimulator(self, self.atn, self.decisionsToDFA, self.sharedContextCache)
        self._predicates = None




    class ProgramContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def function(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(SysYParser.FunctionContext)
            else:
                return self.getTypedRuleContext(SysYParser.FunctionContext,i)


        def getRuleIndex(self):
            return SysYParser.RULE_program

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterProgram" ):
                listener.enterProgram(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitProgram" ):
                listener.exitProgram(self)




    def program(self):

        localctx = SysYParser.ProgramContext(self, self._ctx, self.state)
        self.enterRule(localctx, 0, self.RULE_program)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 47 
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while True:
                self.state = 46
                self.function()
                self.state = 49 
                self._errHandler.sync(self)
                _la = self._input.LA(1)
                if not (_la==1 or _la==2):
                    break

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class FunctionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def type_(self):
            return self.getTypedRuleContext(SysYParser.TypeContext,0)


        def IDENT(self):
            return self.getToken(SysYParser.IDENT, 0)

        def LPAREN(self):
            return self.getToken(SysYParser.LPAREN, 0)

        def RPAREN(self):
            return self.getToken(SysYParser.RPAREN, 0)

        def block(self):
            return self.getTypedRuleContext(SysYParser.BlockContext,0)


        def params(self):
            return self.getTypedRuleContext(SysYParser.ParamsContext,0)


        def getRuleIndex(self):
            return SysYParser.RULE_function

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterFunction" ):
                listener.enterFunction(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitFunction" ):
                listener.exitFunction(self)




    def function(self):

        localctx = SysYParser.FunctionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 2, self.RULE_function)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 51
            self.type_()
            self.state = 52
            self.match(SysYParser.IDENT)
            self.state = 53
            self.match(SysYParser.LPAREN)
            self.state = 55
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==1 or _la==2:
                self.state = 54
                self.params()


            self.state = 57
            self.match(SysYParser.RPAREN)
            self.state = 58
            self.block()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ParamsContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def param(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(SysYParser.ParamContext)
            else:
                return self.getTypedRuleContext(SysYParser.ParamContext,i)


        def COMMA(self, i:int=None):
            if i is None:
                return self.getTokens(SysYParser.COMMA)
            else:
                return self.getToken(SysYParser.COMMA, i)

        def getRuleIndex(self):
            return SysYParser.RULE_params

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterParams" ):
                listener.enterParams(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitParams" ):
                listener.exitParams(self)




    def params(self):

        localctx = SysYParser.ParamsContext(self, self._ctx, self.state)
        self.enterRule(localctx, 4, self.RULE_params)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 60
            self.param()
            self.state = 65
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==27:
                self.state = 61
                self.match(SysYParser.COMMA)
                self.state = 62
                self.param()
                self.state = 67
                self._errHandler.sync(self)
                _la = self._input.LA(1)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ParamContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def type_(self):
            return self.getTypedRuleContext(SysYParser.TypeContext,0)


        def IDENT(self):
            return self.getToken(SysYParser.IDENT, 0)

        def getRuleIndex(self):
            return SysYParser.RULE_param

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterParam" ):
                listener.enterParam(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitParam" ):
                listener.exitParam(self)




    def param(self):

        localctx = SysYParser.ParamContext(self, self._ctx, self.state)
        self.enterRule(localctx, 6, self.RULE_param)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 68
            self.type_()
            self.state = 69
            self.match(SysYParser.IDENT)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class TypeContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def INT(self):
            return self.getToken(SysYParser.INT, 0)

        def VOID(self):
            return self.getToken(SysYParser.VOID, 0)

        def getRuleIndex(self):
            return SysYParser.RULE_type

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterType" ):
                listener.enterType(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitType" ):
                listener.exitType(self)




    def type_(self):

        localctx = SysYParser.TypeContext(self, self._ctx, self.state)
        self.enterRule(localctx, 8, self.RULE_type)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 71
            _la = self._input.LA(1)
            if not(_la==1 or _la==2):
                self._errHandler.recoverInline(self)
            else:
                self._errHandler.reportMatch(self)
                self.consume()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class BlockContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def LBRACE(self):
            return self.getToken(SysYParser.LBRACE, 0)

        def RBRACE(self):
            return self.getToken(SysYParser.RBRACE, 0)

        def statement(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(SysYParser.StatementContext)
            else:
                return self.getTypedRuleContext(SysYParser.StatementContext,i)


        def getRuleIndex(self):
            return SysYParser.RULE_block

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterBlock" ):
                listener.enterBlock(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitBlock" ):
                listener.exitBlock(self)




    def block(self):

        localctx = SysYParser.BlockContext(self, self._ctx, self.state)
        self.enterRule(localctx, 10, self.RULE_block)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 73
            self.match(SysYParser.LBRACE)
            self.state = 77
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while (((_la) & ~0x3f) == 0 and ((1 << _la) & 1900020590) != 0):
                self.state = 74
                self.statement()
                self.state = 79
                self._errHandler.sync(self)
                _la = self._input.LA(1)

            self.state = 80
            self.match(SysYParser.RBRACE)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class StatementContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def declaration(self):
            return self.getTypedRuleContext(SysYParser.DeclarationContext,0)


        def SEMI(self):
            return self.getToken(SysYParser.SEMI, 0)

        def assignment(self):
            return self.getTypedRuleContext(SysYParser.AssignmentContext,0)


        def expression(self):
            return self.getTypedRuleContext(SysYParser.ExpressionContext,0)


        def if_statement(self):
            return self.getTypedRuleContext(SysYParser.If_statementContext,0)


        def while_statement(self):
            return self.getTypedRuleContext(SysYParser.While_statementContext,0)


        def return_statement(self):
            return self.getTypedRuleContext(SysYParser.Return_statementContext,0)


        def block(self):
            return self.getTypedRuleContext(SysYParser.BlockContext,0)


        def getRuleIndex(self):
            return SysYParser.RULE_statement

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterStatement" ):
                listener.enterStatement(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitStatement" ):
                listener.exitStatement(self)




    def statement(self):

        localctx = SysYParser.StatementContext(self, self._ctx, self.state)
        self.enterRule(localctx, 12, self.RULE_statement)
        try:
            self.state = 97
            self._errHandler.sync(self)
            la_ = self._interp.adaptivePredict(self._input,4,self._ctx)
            if la_ == 1:
                self.enterOuterAlt(localctx, 1)
                self.state = 82
                self.declaration()
                self.state = 83
                self.match(SysYParser.SEMI)
                pass

            elif la_ == 2:
                self.enterOuterAlt(localctx, 2)
                self.state = 85
                self.assignment()
                self.state = 86
                self.match(SysYParser.SEMI)
                pass

            elif la_ == 3:
                self.enterOuterAlt(localctx, 3)
                self.state = 88
                self.expression()
                self.state = 89
                self.match(SysYParser.SEMI)
                pass

            elif la_ == 4:
                self.enterOuterAlt(localctx, 4)
                self.state = 91
                self.if_statement()
                pass

            elif la_ == 5:
                self.enterOuterAlt(localctx, 5)
                self.state = 92
                self.while_statement()
                pass

            elif la_ == 6:
                self.enterOuterAlt(localctx, 6)
                self.state = 93
                self.return_statement()
                self.state = 94
                self.match(SysYParser.SEMI)
                pass

            elif la_ == 7:
                self.enterOuterAlt(localctx, 7)
                self.state = 96
                self.block()
                pass


        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class DeclarationContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def type_(self):
            return self.getTypedRuleContext(SysYParser.TypeContext,0)


        def IDENT(self):
            return self.getToken(SysYParser.IDENT, 0)

        def ASSIGN(self):
            return self.getToken(SysYParser.ASSIGN, 0)

        def expression(self):
            return self.getTypedRuleContext(SysYParser.ExpressionContext,0)


        def getRuleIndex(self):
            return SysYParser.RULE_declaration

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterDeclaration" ):
                listener.enterDeclaration(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitDeclaration" ):
                listener.exitDeclaration(self)




    def declaration(self):

        localctx = SysYParser.DeclarationContext(self, self._ctx, self.state)
        self.enterRule(localctx, 14, self.RULE_declaration)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 99
            self.type_()
            self.state = 100
            self.match(SysYParser.IDENT)
            self.state = 103
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==7:
                self.state = 101
                self.match(SysYParser.ASSIGN)
                self.state = 102
                self.expression()


        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class AssignmentContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def IDENT(self):
            return self.getToken(SysYParser.IDENT, 0)

        def ASSIGN(self):
            return self.getToken(SysYParser.ASSIGN, 0)

        def expression(self):
            return self.getTypedRuleContext(SysYParser.ExpressionContext,0)


        def getRuleIndex(self):
            return SysYParser.RULE_assignment

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterAssignment" ):
                listener.enterAssignment(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitAssignment" ):
                listener.exitAssignment(self)




    def assignment(self):

        localctx = SysYParser.AssignmentContext(self, self._ctx, self.state)
        self.enterRule(localctx, 16, self.RULE_assignment)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 105
            self.match(SysYParser.IDENT)
            self.state = 106
            self.match(SysYParser.ASSIGN)
            self.state = 107
            self.expression()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class If_statementContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def IF(self):
            return self.getToken(SysYParser.IF, 0)

        def LPAREN(self):
            return self.getToken(SysYParser.LPAREN, 0)

        def expression(self):
            return self.getTypedRuleContext(SysYParser.ExpressionContext,0)


        def RPAREN(self):
            return self.getToken(SysYParser.RPAREN, 0)

        def statement(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(SysYParser.StatementContext)
            else:
                return self.getTypedRuleContext(SysYParser.StatementContext,i)


        def ELSE(self):
            return self.getToken(SysYParser.ELSE, 0)

        def getRuleIndex(self):
            return SysYParser.RULE_if_statement

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterIf_statement" ):
                listener.enterIf_statement(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitIf_statement" ):
                listener.exitIf_statement(self)




    def if_statement(self):

        localctx = SysYParser.If_statementContext(self, self._ctx, self.state)
        self.enterRule(localctx, 18, self.RULE_if_statement)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 109
            self.match(SysYParser.IF)
            self.state = 110
            self.match(SysYParser.LPAREN)
            self.state = 111
            self.expression()
            self.state = 112
            self.match(SysYParser.RPAREN)
            self.state = 113
            self.statement()
            self.state = 116
            self._errHandler.sync(self)
            la_ = self._interp.adaptivePredict(self._input,6,self._ctx)
            if la_ == 1:
                self.state = 114
                self.match(SysYParser.ELSE)
                self.state = 115
                self.statement()


        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class While_statementContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def WHILE(self):
            return self.getToken(SysYParser.WHILE, 0)

        def LPAREN(self):
            return self.getToken(SysYParser.LPAREN, 0)

        def expression(self):
            return self.getTypedRuleContext(SysYParser.ExpressionContext,0)


        def RPAREN(self):
            return self.getToken(SysYParser.RPAREN, 0)

        def statement(self):
            return self.getTypedRuleContext(SysYParser.StatementContext,0)


        def getRuleIndex(self):
            return SysYParser.RULE_while_statement

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterWhile_statement" ):
                listener.enterWhile_statement(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitWhile_statement" ):
                listener.exitWhile_statement(self)




    def while_statement(self):

        localctx = SysYParser.While_statementContext(self, self._ctx, self.state)
        self.enterRule(localctx, 20, self.RULE_while_statement)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 118
            self.match(SysYParser.WHILE)
            self.state = 119
            self.match(SysYParser.LPAREN)
            self.state = 120
            self.expression()
            self.state = 121
            self.match(SysYParser.RPAREN)
            self.state = 122
            self.statement()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class Return_statementContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def RETURN(self):
            return self.getToken(SysYParser.RETURN, 0)

        def expression(self):
            return self.getTypedRuleContext(SysYParser.ExpressionContext,0)


        def getRuleIndex(self):
            return SysYParser.RULE_return_statement

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterReturn_statement" ):
                listener.enterReturn_statement(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitReturn_statement" ):
                listener.exitReturn_statement(self)




    def return_statement(self):

        localctx = SysYParser.Return_statementContext(self, self._ctx, self.state)
        self.enterRule(localctx, 22, self.RULE_return_statement)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 124
            self.match(SysYParser.RETURN)
            self.state = 126
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if (((_la) & ~0x3f) == 0 and ((1 << _la) & 1883243264) != 0):
                self.state = 125
                self.expression()


        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ExpressionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def assignment_expression(self):
            return self.getTypedRuleContext(SysYParser.Assignment_expressionContext,0)


        def getRuleIndex(self):
            return SysYParser.RULE_expression

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterExpression" ):
                listener.enterExpression(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitExpression" ):
                listener.exitExpression(self)




    def expression(self):

        localctx = SysYParser.ExpressionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 24, self.RULE_expression)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 128
            self.assignment_expression()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class Assignment_expressionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def logical_or_expression(self):
            return self.getTypedRuleContext(SysYParser.Logical_or_expressionContext,0)


        def ASSIGN(self):
            return self.getToken(SysYParser.ASSIGN, 0)

        def assignment_expression(self):
            return self.getTypedRuleContext(SysYParser.Assignment_expressionContext,0)


        def getRuleIndex(self):
            return SysYParser.RULE_assignment_expression

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterAssignment_expression" ):
                listener.enterAssignment_expression(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitAssignment_expression" ):
                listener.exitAssignment_expression(self)




    def assignment_expression(self):

        localctx = SysYParser.Assignment_expressionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 26, self.RULE_assignment_expression)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 130
            self.logical_or_expression()
            self.state = 133
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==7:
                self.state = 131
                self.match(SysYParser.ASSIGN)
                self.state = 132
                self.assignment_expression()


        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class Logical_or_expressionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def logical_and_expression(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(SysYParser.Logical_and_expressionContext)
            else:
                return self.getTypedRuleContext(SysYParser.Logical_and_expressionContext,i)


        def OR(self, i:int=None):
            if i is None:
                return self.getTokens(SysYParser.OR)
            else:
                return self.getToken(SysYParser.OR, i)

        def getRuleIndex(self):
            return SysYParser.RULE_logical_or_expression

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterLogical_or_expression" ):
                listener.enterLogical_or_expression(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitLogical_or_expression" ):
                listener.exitLogical_or_expression(self)




    def logical_or_expression(self):

        localctx = SysYParser.Logical_or_expressionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 28, self.RULE_logical_or_expression)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 135
            self.logical_and_expression()
            self.state = 140
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==20:
                self.state = 136
                self.match(SysYParser.OR)
                self.state = 137
                self.logical_and_expression()
                self.state = 142
                self._errHandler.sync(self)
                _la = self._input.LA(1)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class Logical_and_expressionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def equality_expression(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(SysYParser.Equality_expressionContext)
            else:
                return self.getTypedRuleContext(SysYParser.Equality_expressionContext,i)


        def AND(self, i:int=None):
            if i is None:
                return self.getTokens(SysYParser.AND)
            else:
                return self.getToken(SysYParser.AND, i)

        def getRuleIndex(self):
            return SysYParser.RULE_logical_and_expression

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterLogical_and_expression" ):
                listener.enterLogical_and_expression(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitLogical_and_expression" ):
                listener.exitLogical_and_expression(self)




    def logical_and_expression(self):

        localctx = SysYParser.Logical_and_expressionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 30, self.RULE_logical_and_expression)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 143
            self.equality_expression()
            self.state = 148
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==19:
                self.state = 144
                self.match(SysYParser.AND)
                self.state = 145
                self.equality_expression()
                self.state = 150
                self._errHandler.sync(self)
                _la = self._input.LA(1)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class Equality_expressionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def relational_expression(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(SysYParser.Relational_expressionContext)
            else:
                return self.getTypedRuleContext(SysYParser.Relational_expressionContext,i)


        def EQ(self, i:int=None):
            if i is None:
                return self.getTokens(SysYParser.EQ)
            else:
                return self.getToken(SysYParser.EQ, i)

        def NE(self, i:int=None):
            if i is None:
                return self.getTokens(SysYParser.NE)
            else:
                return self.getToken(SysYParser.NE, i)

        def getRuleIndex(self):
            return SysYParser.RULE_equality_expression

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterEquality_expression" ):
                listener.enterEquality_expression(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitEquality_expression" ):
                listener.exitEquality_expression(self)




    def equality_expression(self):

        localctx = SysYParser.Equality_expressionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 32, self.RULE_equality_expression)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 151
            self.relational_expression()
            self.state = 156
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==13 or _la==14:
                self.state = 152
                _la = self._input.LA(1)
                if not(_la==13 or _la==14):
                    self._errHandler.recoverInline(self)
                else:
                    self._errHandler.reportMatch(self)
                    self.consume()
                self.state = 153
                self.relational_expression()
                self.state = 158
                self._errHandler.sync(self)
                _la = self._input.LA(1)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class Relational_expressionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def additive_expression(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(SysYParser.Additive_expressionContext)
            else:
                return self.getTypedRuleContext(SysYParser.Additive_expressionContext,i)


        def LT(self, i:int=None):
            if i is None:
                return self.getTokens(SysYParser.LT)
            else:
                return self.getToken(SysYParser.LT, i)

        def LE(self, i:int=None):
            if i is None:
                return self.getTokens(SysYParser.LE)
            else:
                return self.getToken(SysYParser.LE, i)

        def GT(self, i:int=None):
            if i is None:
                return self.getTokens(SysYParser.GT)
            else:
                return self.getToken(SysYParser.GT, i)

        def GE(self, i:int=None):
            if i is None:
                return self.getTokens(SysYParser.GE)
            else:
                return self.getToken(SysYParser.GE, i)

        def getRuleIndex(self):
            return SysYParser.RULE_relational_expression

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterRelational_expression" ):
                listener.enterRelational_expression(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitRelational_expression" ):
                listener.exitRelational_expression(self)




    def relational_expression(self):

        localctx = SysYParser.Relational_expressionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 34, self.RULE_relational_expression)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 159
            self.additive_expression()
            self.state = 164
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while (((_la) & ~0x3f) == 0 and ((1 << _la) & 491520) != 0):
                self.state = 160
                _la = self._input.LA(1)
                if not((((_la) & ~0x3f) == 0 and ((1 << _la) & 491520) != 0)):
                    self._errHandler.recoverInline(self)
                else:
                    self._errHandler.reportMatch(self)
                    self.consume()
                self.state = 161
                self.additive_expression()
                self.state = 166
                self._errHandler.sync(self)
                _la = self._input.LA(1)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class Additive_expressionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def multiplicative_expression(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(SysYParser.Multiplicative_expressionContext)
            else:
                return self.getTypedRuleContext(SysYParser.Multiplicative_expressionContext,i)


        def ADD(self, i:int=None):
            if i is None:
                return self.getTokens(SysYParser.ADD)
            else:
                return self.getToken(SysYParser.ADD, i)

        def SUB(self, i:int=None):
            if i is None:
                return self.getTokens(SysYParser.SUB)
            else:
                return self.getToken(SysYParser.SUB, i)

        def getRuleIndex(self):
            return SysYParser.RULE_additive_expression

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterAdditive_expression" ):
                listener.enterAdditive_expression(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitAdditive_expression" ):
                listener.exitAdditive_expression(self)




    def additive_expression(self):

        localctx = SysYParser.Additive_expressionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 36, self.RULE_additive_expression)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 167
            self.multiplicative_expression()
            self.state = 172
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==8 or _la==9:
                self.state = 168
                _la = self._input.LA(1)
                if not(_la==8 or _la==9):
                    self._errHandler.recoverInline(self)
                else:
                    self._errHandler.reportMatch(self)
                    self.consume()
                self.state = 169
                self.multiplicative_expression()
                self.state = 174
                self._errHandler.sync(self)
                _la = self._input.LA(1)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class Multiplicative_expressionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def unary_expression(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(SysYParser.Unary_expressionContext)
            else:
                return self.getTypedRuleContext(SysYParser.Unary_expressionContext,i)


        def MUL(self, i:int=None):
            if i is None:
                return self.getTokens(SysYParser.MUL)
            else:
                return self.getToken(SysYParser.MUL, i)

        def DIV(self, i:int=None):
            if i is None:
                return self.getTokens(SysYParser.DIV)
            else:
                return self.getToken(SysYParser.DIV, i)

        def MOD(self, i:int=None):
            if i is None:
                return self.getTokens(SysYParser.MOD)
            else:
                return self.getToken(SysYParser.MOD, i)

        def getRuleIndex(self):
            return SysYParser.RULE_multiplicative_expression

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterMultiplicative_expression" ):
                listener.enterMultiplicative_expression(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitMultiplicative_expression" ):
                listener.exitMultiplicative_expression(self)




    def multiplicative_expression(self):

        localctx = SysYParser.Multiplicative_expressionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 38, self.RULE_multiplicative_expression)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 175
            self.unary_expression()
            self.state = 180
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while (((_la) & ~0x3f) == 0 and ((1 << _la) & 7168) != 0):
                self.state = 176
                _la = self._input.LA(1)
                if not((((_la) & ~0x3f) == 0 and ((1 << _la) & 7168) != 0)):
                    self._errHandler.recoverInline(self)
                else:
                    self._errHandler.reportMatch(self)
                    self.consume()
                self.state = 177
                self.unary_expression()
                self.state = 182
                self._errHandler.sync(self)
                _la = self._input.LA(1)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class Unary_expressionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def unary_expression(self):
            return self.getTypedRuleContext(SysYParser.Unary_expressionContext,0)


        def ADD(self):
            return self.getToken(SysYParser.ADD, 0)

        def SUB(self):
            return self.getToken(SysYParser.SUB, 0)

        def primary_expression(self):
            return self.getTypedRuleContext(SysYParser.Primary_expressionContext,0)


        def getRuleIndex(self):
            return SysYParser.RULE_unary_expression

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterUnary_expression" ):
                listener.enterUnary_expression(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitUnary_expression" ):
                listener.exitUnary_expression(self)




    def unary_expression(self):

        localctx = SysYParser.Unary_expressionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 40, self.RULE_unary_expression)
        self._la = 0 # Token type
        try:
            self.state = 186
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [8, 9]:
                self.enterOuterAlt(localctx, 1)
                self.state = 183
                _la = self._input.LA(1)
                if not(_la==8 or _la==9):
                    self._errHandler.recoverInline(self)
                else:
                    self._errHandler.reportMatch(self)
                    self.consume()
                self.state = 184
                self.unary_expression()
                pass
            elif token in [22, 28, 29, 30]:
                self.enterOuterAlt(localctx, 2)
                self.state = 185
                self.primary_expression()
                pass
            else:
                raise NoViableAltException(self)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class Primary_expressionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def IDENT(self):
            return self.getToken(SysYParser.IDENT, 0)

        def LPAREN(self):
            return self.getToken(SysYParser.LPAREN, 0)

        def RPAREN(self):
            return self.getToken(SysYParser.RPAREN, 0)

        def arguments(self):
            return self.getTypedRuleContext(SysYParser.ArgumentsContext,0)


        def INTEGER(self):
            return self.getToken(SysYParser.INTEGER, 0)

        def STRING(self):
            return self.getToken(SysYParser.STRING, 0)

        def expression(self):
            return self.getTypedRuleContext(SysYParser.ExpressionContext,0)


        def getRuleIndex(self):
            return SysYParser.RULE_primary_expression

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterPrimary_expression" ):
                listener.enterPrimary_expression(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitPrimary_expression" ):
                listener.exitPrimary_expression(self)




    def primary_expression(self):

        localctx = SysYParser.Primary_expressionContext(self, self._ctx, self.state)
        self.enterRule(localctx, 42, self.RULE_primary_expression)
        self._la = 0 # Token type
        try:
            self.state = 202
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [28]:
                self.enterOuterAlt(localctx, 1)
                self.state = 188
                self.match(SysYParser.IDENT)
                self.state = 194
                self._errHandler.sync(self)
                _la = self._input.LA(1)
                if _la==22:
                    self.state = 189
                    self.match(SysYParser.LPAREN)
                    self.state = 191
                    self._errHandler.sync(self)
                    _la = self._input.LA(1)
                    if (((_la) & ~0x3f) == 0 and ((1 << _la) & 1883243264) != 0):
                        self.state = 190
                        self.arguments()


                    self.state = 193
                    self.match(SysYParser.RPAREN)


                pass
            elif token in [29]:
                self.enterOuterAlt(localctx, 2)
                self.state = 196
                self.match(SysYParser.INTEGER)
                pass
            elif token in [30]:
                self.enterOuterAlt(localctx, 3)
                self.state = 197
                self.match(SysYParser.STRING)
                pass
            elif token in [22]:
                self.enterOuterAlt(localctx, 4)
                self.state = 198
                self.match(SysYParser.LPAREN)
                self.state = 199
                self.expression()
                self.state = 200
                self.match(SysYParser.RPAREN)
                pass
            else:
                raise NoViableAltException(self)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ArgumentsContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def expression(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(SysYParser.ExpressionContext)
            else:
                return self.getTypedRuleContext(SysYParser.ExpressionContext,i)


        def COMMA(self, i:int=None):
            if i is None:
                return self.getTokens(SysYParser.COMMA)
            else:
                return self.getToken(SysYParser.COMMA, i)

        def getRuleIndex(self):
            return SysYParser.RULE_arguments

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterArguments" ):
                listener.enterArguments(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitArguments" ):
                listener.exitArguments(self)




    def arguments(self):

        localctx = SysYParser.ArgumentsContext(self, self._ctx, self.state)
        self.enterRule(localctx, 44, self.RULE_arguments)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 204
            self.expression()
            self.state = 209
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==27:
                self.state = 205
                self.match(SysYParser.COMMA)
                self.state = 206
                self.expression()
                self.state = 211
                self._errHandler.sync(self)
                _la = self._input.LA(1)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx





