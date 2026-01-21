import sys
import numpy as np
import AST
from Memory import *
from Exceptions import *
from visit import *

sys.setrecursionlimit(10000)


class Interpreter(Visitor):

    def __init__(self):
        self.memory = MemoryStack()

    @on('Program')
    def visit_Program(self, node):
        try:
            for stmt in node.statements:
                self.visit(stmt)
        except ReturnValueException as e:
            pass

    @on('Compound')
    def visit_Compound(self, node):
        self.memory.push(Memory("compound"))
        try:
            for stmt in node.statements:
                self.visit(stmt)
        finally:
            self.memory.pop()

    @on('BinOp')
    def visit_BinOp(self, node):
        r1 = self.visit(node.left)
        r2 = self.visit(node.right)

        is_matrix_op = isinstance(r1, np.ndarray) or isinstance(r2, np.ndarray)

        if node.op == '+':
            return r1 + r2
        elif node.op == '-':
            return r1 - r2
        elif node.op == '*':
            if is_matrix_op:
                return r1 @ r2
            # Obsługa mnożenia stringa przez int (dla triangle.m)
            if isinstance(r1, str) and isinstance(r2, int):
                return r1 * r2
            return r1 * r2
        elif node.op == '/':
            if is_matrix_op:
                return np.divide(r1, r2)
            if r2 == 0:
                raise RuntimeError("Division by zero")
            return r1 / r2

        elif node.op == '.+':
            return np.add(r1, r2)
        elif node.op == '.-':
            return np.subtract(r1, r2)
        elif node.op == '.*':
            return np.multiply(r1, r2)
        elif node.op == './':
            return np.divide(r1, r2)

        elif node.op == '<':
            return r1 < r2
        elif node.op == '>':
            return r1 > r2
        elif node.op == '<=':
            return r1 <= r2
        elif node.op == '>=':
            return r1 >= r2
        elif node.op == '==':
            return r1 == r2
        elif node.op == '!=':
            return r1 != r2

    @on('UnaryOp')
    def visit_UnaryOp(self, node):
        val = self.visit(node.expr)
        if node.op == '-':
            return -val
        elif node.op == 'TRANSPOSE':
            return np.transpose(val)

    @on('Assign')
    def visit_Assign(self, node):
        val = self.visit(node.expr)

        if isinstance(node.lvalue, AST.Variable):
            name = node.lvalue.name
            if node.op == '=':
                self.memory.set(name, val)
            else:
                old_val = self.memory.get(name)
                if node.op == '+=':
                    self.memory.set(name, old_val + val)
                elif node.op == '-=':
                    self.memory.set(name, old_val - val)
                elif node.op == '*=':
                    self.memory.set(name, old_val * val)
                elif node.op == '/=':
                    self.memory.set(name, old_val / val)

        elif isinstance(node.lvalue, AST.ArrayRef):
            name = node.lvalue.name
            matrix = self.memory.get(name)

            row = self.visit(node.lvalue.row_index)

            if node.lvalue.col_index:
                col = self.visit(node.lvalue.col_index)
                if node.op == '=':
                    matrix[row, col] = val
                elif node.op == '+=':
                    matrix[row, col] += val
                elif node.op == '-=':
                    matrix[row, col] -= val
                elif node.op == '*=':
                    matrix[row, col] *= val
                elif node.op == '/=':
                    matrix[row, col] /= val
            else:
                if node.op == '=':
                    matrix[row] = val
                elif node.op == '+=':
                    matrix[row] += val
                elif node.op == '-=':
                    matrix[row] -= val
                elif node.op == '*=':
                    matrix[row] *= val
                elif node.op == '/=':
                    matrix[row] /= val

    @on('If')
    def visit_If(self, node):
        condition = self.visit(node.condition)
        if condition:
            self.memory.push(Memory("if_scope"))
            try:
                self.visit(node.then_stmt)
            finally:
                self.memory.pop()
        elif node.else_stmt:
            self.memory.push(Memory("else_scope"))
            try:
                self.visit(node.else_stmt)
            finally:
                self.memory.pop()

    @on('While')
    def visit_While(self, node):
        while self.visit(node.condition):
            self.memory.push(Memory("while_scope"))
            try:
                self.visit(node.body)
            except BreakException:
                self.memory.pop()
                break
            except ContinueException:
                self.memory.pop()
                continue
            except Exception as e:
                self.memory.pop()
                raise e
            else:
                self.memory.pop()

    @on('For')
    def visit_For(self, node):
        # Zakładamy inclusive range z AST.Range
        start = self.visit(node.range_expr.start)
        end = self.visit(node.range_expr.end)

        # Tworzymy iterator (plus 1 bo range w pythonie jest exclusive na końcu)
        iterator_values = range(int(start), int(end) + 1)

        self.memory.push(Memory("for_scope"))
        try:
            for i in iterator_values:
                self.memory.insert(node.var, i)
                try:
                    self.visit(node.body)
                except BreakException:
                    break
                except ContinueException:
                    continue
        finally:
            self.memory.pop()

    @on('Range')
    def visit_Range(self, node):
        start = self.visit(node.start)
        end = self.visit(node.end)
        return range(int(start), int(end) + 1)

    @on('Break')
    def visit_Break(self, node):
        raise BreakException()

    @on('Continue')
    def visit_Continue(self, node):
        raise ContinueException()

    @on('Return')
    def visit_Return(self, node):
        val = None
        if node.expr:
            val = self.visit(node.expr)
        raise ReturnValueException(val)

    @on('Print')
    def visit_Print(self, node):
        values = [self.visit(expr) for expr in node.expressions]
        print(*values)

    @on('Variable')
    def visit_Variable(self, node):
        val = self.memory.get(node.name)
        return val

    @on('IntNum')
    def visit_IntNum(self, node):
        return int(node.value)

    @on('FloatNum')
    def visit_FloatNum(self, node):
        return float(node.value)

    @on('String')
    def visit_String(self, node):
        return node.value[1:-1]

    @on('ArrayRef')
    def visit_ArrayRef(self, node):
        val = self.memory.get(node.name)
        row = self.visit(node.row_index)

        if node.col_index:
            col = self.visit(node.col_index)
            return val[row, col]
        else:
            return val[row]

    @on('Matrix')
    def visit_Matrix(self, node):
        rows = []
        for row_node in node.rows:
            row_vals = [self.visit(elem) for elem in row_node]
            rows.append(row_vals)
        return np.array(rows)

    @on('MatrixFunction')
    def visit_MatrixFunction(self, node):
        arg1 = self.visit(node.arg1)

        if node.func_name == 'eye':
            return np.eye(arg1)
        elif node.func_name == 'zeros':
            if node.arg2:
                arg2 = self.visit(node.arg2)
                return np.zeros((arg1, arg2))
            return np.zeros((arg1, arg1))
        elif node.func_name == 'ones':
            if node.arg2:
                arg2 = self.visit(node.arg2)
                return np.ones((arg1, arg2))
            return np.ones((arg1, arg1))

    @on('ExpressionStmt')
    def visit_ExpressionStmt(self, node):
        self.visit(node.expr)