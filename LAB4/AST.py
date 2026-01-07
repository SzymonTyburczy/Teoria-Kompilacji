class Node:
    def __init__(self):
        self.lineno = None


class Program(Node):
    def __init__(self, statements):
        self.statements = statements


class BinOp(Node):
    def __init__(self, op, left, right):
        self.op = op
        self.left = left
        self.right = right


class UnaryOp(Node):
    def __init__(self, op, expr):
        self.op = op
        self.expr = expr


class Assign(Node):
    def __init__(self, op, lvalue, expr):
        self.op = op
        self.lvalue = lvalue
        self.expr = expr


class If(Node):
    def __init__(self, condition, then_stmt, else_stmt=None):
        self.condition = condition
        self.then_stmt = then_stmt
        self.else_stmt = else_stmt


class While(Node):
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body


class For(Node):
    def __init__(self, var, range_expr, body):
        self.var = var
        self.range_expr = range_expr
        self.body = body


class Range(Node):
    def __init__(self, start, end):
        self.start = start
        self.end = end


class Break(Node):
    pass


class Continue(Node):
    pass


class Return(Node):
    def __init__(self, expr=None):
        self.expr = expr


class Print(Node):
    def __init__(self, expressions):
        self.expressions = expressions


class Compound(Node):
    def __init__(self, statements):
        self.statements = statements


class Variable(Node):
    def __init__(self, name):
        self.name = name


class IntNum(Node):
    def __init__(self, value):
        self.value = value


class FloatNum(Node):
    def __init__(self, value):
        self.value = value


class String(Node):
    def __init__(self, value):
        self.value = value


class ArrayRef(Node):
    def __init__(self, name, row_index, col_index=None):
        self.name = name
        self.row_index = row_index
        self.col_index = col_index


class Matrix(Node):
    def __init__(self, rows):
        self.rows = rows


class MatrixFunction(Node):
    def __init__(self, func_name, arg1, arg2=None):
        self.func_name = func_name
        self.arg1 = arg1
        self.arg2 = arg2


class ExpressionStmt(Node):
    def __init__(self, expr):
        self.expr = expr