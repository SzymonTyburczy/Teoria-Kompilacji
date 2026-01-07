import sys
from sly import Parser
from scanner import Scanner
import AST

class MatrixParser(Parser):
    tokens = Scanner.tokens

    precedence = (
        ('nonassoc', 'IFX'),
        ('nonassoc', 'ELSE'),
        ('right', '=', 'ADDASSIGN', 'SUBASSIGN', 'MULASSIGN', 'DIVASSIGN'),
        ('left', 'EQ', 'NEQ'),
        ('left', '<', '>', 'LEQ', 'GEQ'),
        ('left', '+', '-', 'DOTADD', 'DOTSUB'),
        ('left', '*', '/', 'DOTMUL', 'DOTDIV'),
        ('right', 'UMINUS'),
        ('left', "'"),
        ('left', '['),
    )

    def __init__(self):
        self.errors = []

    @_('statements')
    def program(self, p):
        return AST.Program(p.statements)

    @_('statements statement')
    def statements(self, p):
        return p.statements + [p.statement]

    @_('')
    def statements(self, p):
        return []

    @_('"{" statements "}"')
    def statement(self, p):
        return AST.Compound(p.statements)

    @_('simple_statement ";"')
    def statement(self, p):
        return p.simple_statement

    @_('if_statement')
    def statement(self, p):
        return p.if_statement

    @_('while_statement')
    def statement(self, p):
        return p.while_statement

    @_('for_statement')
    def statement(self, p):
        return p.for_statement

    @_('assignment')
    def simple_statement(self, p):
        return p.assignment

    # @_('expression')
    # def simple_statement(self, p):
    #     return AST.ExpressionStmt(p.expression)

    @_('BREAK')
    def simple_statement(self, p):
        node = AST.Break()
        node.lineno = p.lineno
        return node

    @_('CONTINUE')
    def simple_statement(self, p):
        node = AST.Continue()
        node.lineno = p.lineno
        return node

    @_('RETURN expression')
    def simple_statement(self, p):
        return AST.Return(p.expression)

    @_('RETURN')
    def simple_statement(self, p):
        return AST.Return()

    @_('PRINT print_list')
    def simple_statement(self, p):
        return AST.Print(p.print_list)

    @_('print_list "," expression')
    def print_list(self, p):
        return p.print_list + [p.expression]

    @_('expression')
    def print_list(self, p):
        return [p.expression]

    @_('IF "(" expression ")" statement ELSE statement')
    def if_statement(self, p):
        return AST.If(p.expression, p.statement0, p.statement1)

    @_('IF "(" expression ")" statement %prec IFX')
    def if_statement(self, p):
        return AST.If(p.expression, p.statement)

    @_('WHILE "(" expression ")" statement')
    def while_statement(self, p):
        return AST.While(p.expression, p.statement)

    @_('FOR ID "=" range statement')
    def for_statement(self, p):
        return AST.For(p.ID, p.range, p.statement)

    @_('expression ":" expression')
    def range(self, p):
        node = AST.Range(p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('lvalue "=" expression')
    def assignment(self, p):
        node = AST.Assign('=', p.lvalue, p.expression)
        node.lineno = p.lineno
        return node

    @_('lvalue ADDASSIGN expression')
    def assignment(self, p):
        node = AST.Assign('+=', p.lvalue, p.expression)
        node.lineno = p.lineno
        return node

    @_('lvalue SUBASSIGN expression')
    def assignment(self, p):
        node = AST.Assign('-=', p.lvalue, p.expression)
        node.lineno = p.lineno
        return node

    @_('lvalue MULASSIGN expression')
    def assignment(self, p):
        node = AST.Assign('*=', p.lvalue, p.expression)
        node.lineno = p.lineno
        return node

    @_('lvalue DIVASSIGN expression')
    def assignment(self, p):
        node = AST.Assign('/=', p.lvalue, p.expression)
        node.lineno = p.lineno
        return node

    @_('ID')
    def lvalue(self, p):
        node = AST.Variable(p.ID)
        node.lineno = p.lineno
        return node

    @_('ID "[" expression "," expression "]"')
    def lvalue(self, p):
        node = AST.ArrayRef(p.ID, p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('ID "[" expression "]"')
    def lvalue(self, p):
        node = AST.ArrayRef(p.ID, p.expression)
        node.lineno = p.lineno
        return node

    @_('expression "+" expression')
    def expression(self, p):
        node = AST.BinOp('+', p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('expression "-" expression')
    def expression(self, p):
        node = AST.BinOp('-', p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('expression "*" expression')
    def expression(self, p):
        node = AST.BinOp('*', p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('expression "/" expression')
    def expression(self, p):
        node = AST.BinOp('/', p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('expression DOTADD expression')
    def expression(self, p):
        node = AST.BinOp('.+', p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('expression DOTSUB expression')
    def expression(self, p):
        node = AST.BinOp('.-', p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('expression DOTMUL expression')
    def expression(self, p):
        node = AST.BinOp('.*', p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('expression DOTDIV expression')
    def expression(self, p):
        node = AST.BinOp('./', p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('expression EQ expression')
    def expression(self, p):
        node = AST.BinOp('==', p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('expression NEQ expression')
    def expression(self, p):
        node = AST.BinOp('!=', p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('expression "<" expression')
    def expression(self, p):
        node = AST.BinOp('<', p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('expression ">" expression')
    def expression(self, p):
        node = AST.BinOp('>', p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('expression LEQ expression')
    def expression(self, p):
        node = AST.BinOp('<=', p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('expression GEQ expression')
    def expression(self, p):
        node = AST.BinOp('>=', p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('"-" expression %prec UMINUS')
    def expression(self, p):
        node = AST.UnaryOp('-', p.expression)
        node.lineno = p.lineno
        return node

    @_('expression "\'"')
    def expression(self, p):
        node = AST.UnaryOp('TRANSPOSE', p.expression)
        node.lineno = p.lineno
        return node

    @_('"(" expression ")"')
    def expression(self, p):
        return p.expression

    @_('ID "[" expression "," expression "]"')
    def expression(self, p):
        node = AST.ArrayRef(p.ID, p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('ID "[" expression "]"')
    def expression(self, p):
        node = AST.ArrayRef(p.ID, p.expression)
        node.lineno = p.lineno
        return node

    @_('EYE "(" expression ")"')
    def expression(self, p):
        node = AST.MatrixFunction('eye', p.expression)
        node.lineno = p.lineno
        return node

    @_('EYE "(" expression "," expression ")"')
    def expression(self, p):
        node = AST.MatrixFunction('eye', p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('ZEROS "(" expression ")"')
    def expression(self, p):
        node = AST.MatrixFunction('zeros', p.expression)
        node.lineno = p.lineno
        return node

    @_('ZEROS "(" expression "," expression ")"')
    def expression(self, p):
        node = AST.MatrixFunction('zeros', p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('ONES "(" expression ")"')
    def expression(self, p):
        node = AST.MatrixFunction('ones', p.expression)
        node.lineno = p.lineno
        return node

    @_('ONES "(" expression "," expression ")"')
    def expression(self, p):
        node = AST.MatrixFunction('ones', p.expression0, p.expression1)
        node.lineno = p.lineno
        return node

    @_('"[" matrix_rows "]"')
    def expression(self, p):
        node = AST.Matrix(p.matrix_rows)
        node.lineno = p.lineno
        return node

    @_('matrix_rows ";" matrix_row')
    def matrix_rows(self, p):
        return p.matrix_rows + [p.matrix_row]

    @_('matrix_row')
    def matrix_rows(self, p):
        return [p.matrix_row]

    @_('matrix_row "," expression')
    def matrix_row(self, p):
        return p.matrix_row + [p.expression]

    @_('expression')
    def matrix_row(self, p):
        return [p.expression]

    @_('ID')
    def expression(self, p):
        node = AST.Variable(p.ID)
        node.lineno = p.lineno
        return node

    @_('INTNUM')
    def expression(self, p):
        return AST.IntNum(p.INTNUM)

    @_('FLOATNUM')
    def expression(self, p):
        return AST.FloatNum(p.FLOATNUM)

    @_('STRING')
    def expression(self, p):
        return AST.String(p.STRING)

    def error(self, p):
        if p:
            print(f"Syntax error at line {p.lineno}: Unexpected token '{p.value}'")
            self.errors.append(p.lineno)
        else:
            print("Syntax error at EOF")