from __future__ import print_function
import AST


def addToClass(cls):
    def decorator(func):
        setattr(cls, func.__name__, func)
        return func
    return decorator


class TreePrinter:
    @addToClass(AST.Node)
    def printTree(self, indent=0):
        raise Exception("printTree not defined in class " + self.__class__.__name__)

    @addToClass(AST.Program)
    def printTree(self, indent=0):
        for stmt in self.statements:
            stmt.printTree(indent)

    @addToClass(AST.BinOp)
    def printTree(self, indent=0):
        print("| " * indent + self.op)
        self.left.printTree(indent + 1)
        self.right.printTree(indent + 1)

    @addToClass(AST.UnaryOp)
    def printTree(self, indent=0):
        print("| " * indent + self.op)
        self.expr.printTree(indent + 1)

    @addToClass(AST.Assign)
    def printTree(self, indent=0):
        print("| " * indent + self.op)
        self.lvalue.printTree(indent + 1)
        self.expr.printTree(indent + 1)

    @addToClass(AST.If)
    def printTree(self, indent=0):
        print("| " * indent + "IF")
        self.condition.printTree(indent + 1)
        print("| " * indent + "THEN")
        self.then_stmt.printTree(indent + 1)
        if self.else_stmt:
            print("| " * indent + "ELSE")
            self.else_stmt.printTree(indent + 1)

    @addToClass(AST.While)
    def printTree(self, indent=0):
        print("| " * indent + "WHILE")
        self.condition.printTree(indent + 1)
        self.body.printTree(indent + 1)

    @addToClass(AST.For)
    def printTree(self, indent=0):
        print("| " * indent + "FOR")
        print("| " * (indent + 1) + self.var)
        self.range_expr.printTree(indent + 1)
        self.body.printTree(indent + 1)

    @addToClass(AST.Range)
    def printTree(self, indent=0):
        print("| " * indent + "RANGE")
        self.start.printTree(indent + 1)
        self.end.printTree(indent + 1)

    @addToClass(AST.Break)
    def printTree(self, indent=0):
        print("| " * indent + "BREAK")

    @addToClass(AST.Continue)
    def printTree(self, indent=0):
        print("| " * indent + "CONTINUE")

    @addToClass(AST.Return)
    def printTree(self, indent=0):
        print("| " * indent + "RETURN")
        if self.expr:
            self.expr.printTree(indent + 1)

    @addToClass(AST.Print)
    def printTree(self, indent=0):
        print("| " * indent + "PRINT")
        for expr in self.expressions:
            expr.printTree(indent + 1)

    @addToClass(AST.Compound)
    def printTree(self, indent=0):
        for stmt in self.statements:
            stmt.printTree(indent)

    @addToClass(AST.Variable)
    def printTree(self, indent=0):
        print("| " * indent + self.name)

    @addToClass(AST.IntNum)
    def printTree(self, indent=0):
        print("| " * indent + str(self.value))

    @addToClass(AST.FloatNum)
    def printTree(self, indent=0):
        print("| " * indent + str(self.value))

    @addToClass(AST.String)
    def printTree(self, indent=0):
        print("| " * indent + self.value)

    @addToClass(AST.ArrayRef)
    def printTree(self, indent=0):
        print("| " * indent + "REF")
        print("| " * (indent + 1) + self.name)
        self.row_index.printTree(indent + 1)
        if self.col_index:
            self.col_index.printTree(indent + 1)

    @addToClass(AST.Matrix)
    def printTree(self, indent=0):
        print("| " * indent + "VECTOR")
        for row in self.rows:
            for elem in row:
                elem.printTree(indent + 1)

    @addToClass(AST.MatrixFunction)
    def printTree(self, indent=0):
        print("| " * indent + self.func_name.upper())
        self.arg1.printTree(indent + 1)
        if self.arg2:
            self.arg2.printTree(indent + 1)

    @addToClass(AST.ExpressionStmt)
    def printTree(self, indent=0):
        self.expr.printTree(indent)