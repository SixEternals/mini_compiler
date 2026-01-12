grammar SysY;

// 词法分析器规则
INT: 'int';
VOID: 'void';
IF: 'if';
ELSE: 'else';
WHILE: 'while';
RETURN: 'return';

ASSIGN: '=';
ADD: '+';
SUB: '-';
MUL: '*';
DIV: '/';
MOD: '%';

EQ: '==';
NE: '!=';
LT: '<';
LE: '<=';
GT: '>';
GE: '>=';
AND: '&&';
OR: '||';
NOT: '!';


LPAREN: '(';
RPAREN: ')';
LBRACE: '{';
RBRACE: '}';
SEMI: ';';
COMMA: ',';

IDENT: [a-zA-Z_][a-zA-Z0-9_]*;
INTEGER: [0-9]+;
STRING: '"' (ESC | ~["\\])* '"';
fragment ESC: '\\' [abtnfrv\\"];

WS: [ \t\n\r]+ -> skip;
COMMENT: '/*' .*? '*/' -> skip;
LINE_COMMENT: '//' ~[\r\n]* -> skip;

// 语法分析器规则
program: function+;

function: type IDENT LPAREN params? RPAREN block;

params: param (COMMA param)*;
param: type IDENT;

type: INT | VOID;

block: LBRACE statement* RBRACE;

statement: declaration SEMI
         | assignment SEMI
         | expression SEMI
         | if_statement
         | while_statement
         | return_statement SEMI
         | block;

declaration: type IDENT (ASSIGN expression)?;

assignment: IDENT ASSIGN expression;

if_statement: IF LPAREN expression RPAREN statement (ELSE statement)?;

while_statement: WHILE LPAREN expression RPAREN statement;

return_statement: RETURN expression?;

expression: assignment_expression;
assignment_expression: logical_or_expression (ASSIGN assignment_expression)?;
logical_or_expression: logical_and_expression (OR logical_and_expression)*;
logical_and_expression: equality_expression (AND equality_expression)*;
equality_expression: relational_expression ((EQ | NE) relational_expression)*;
relational_expression: additive_expression ((LT | LE | GT | GE) additive_expression)*;
additive_expression: multiplicative_expression ((ADD | SUB) multiplicative_expression)*;
multiplicative_expression: unary_expression ((MUL | DIV | MOD) unary_expression)*;
unary_expression: (ADD | SUB) unary_expression
                | primary_expression;
primary_expression: IDENT (LPAREN arguments? RPAREN)?
                  | INTEGER
                  | STRING
                  | LPAREN expression RPAREN;

arguments: expression (COMMA expression)*;

