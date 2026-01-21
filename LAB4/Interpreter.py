# Interpreter.py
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
    def visit(self, node):
        try:
            for stmt in node.statements:
                self.visit(stmt)
        except ReturnValueException as e:
            # If return happens at top level (not inside a function definition which we don't strictly have),
            # we might want to exit or print.
            pass

    @on('Compound')
    def visit(self, node):
        # Push new scope
        self.memory.push(Memory("compound"))
        try:
            for stmt in node.statements:
                self.visit(stmt)
        finally:
            # Pop scope
            self.memory.pop()

    @on('BinOp')
    def visit(self, node):
        r1 = self.visit(node.left)
        r2 = self.visit(node.right)

        # Helper to check if operands are numpy arrays
        is_matrix_op = isinstance(r1, np.ndarray) or isinstance(r2, np.ndarray)

        if node.op == '+':
            return r1 + r2
        elif node.op == '-':
            return r1 - r2
        elif node.op == '*':
            if is_matrix_op:
                return r1 @ r2  # Matrix multiplication
            return r1 * r2
        elif node.op == '/':
            if is_matrix_op:
                # Assuming element-wise division or some other defined behavior for matrices in this language
                # Standard matrix division isn't straightforward, but TypeChecker allows it.
                # Usually ./ is element-wise. '/' might be undefined or inverse in some contexts.
                # For this lab, treating as element-wise if simple division, or maybe inverse?
                # Let's assume standard division for scalars, and maybe not used for matrices unless element-wise.
                # However, Python numpy / is element-wise.
                return np.divide(r1, r2)
            if r2 == 0:
                raise RuntimeError("Division by zero")
            return r1 / r2

        # Dot operators (Element-wise)
        elif node.op == '.+':
            return np.add(r1, r2)
        elif node.op == '.-':
            return np.subtract(r1, r2)
        elif node.op == '.*':
            return np.multiply(r1, r2)
        elif node.op == './':
            return np.divide(r1, r2)

        # Relational operators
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
    def visit(self, node):
        val = self.visit(node.expr)
        if node.op == '-':
            return -val
        elif node.op == 'TRANSPOSE':
            return np.transpose(val)

    @on('Assign')
    def visit(self, node):
        val = self.visit(node.expr)

        if isinstance(node.lvalue, AST.Variable):
            name = node.lvalue.name
            if node.op == '=':
                self.memory.set(name, val)  # Insert or update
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
            # Assignment to array element: A[i,j] = val
            name = node.lvalue.name
            matrix = self.memory.get(name)

            row = self.visit(node.lvalue.row_index)

            if node.lvalue.col_index:
                col = self.visit(node.lvalue.col_index)
                if node.op == '=':
                    matrix[row, col] = val
                else:
                    # Handle +=, -= etc for array ref
                    current = matrix[row, col]
                    if node.op == '+=':
                        matrix[row, col] = current + val
                    elif node.op == '-=':
                        matrix[row, col] = current - val
                    elif node.op == '*=':
                        matrix[row, col] = current * val
                    elif node.op == '/=':
                        matrix[row, col] = current / val
            else:
                # Vector or 1D access
                if node.op == '=':
                    matrix[row] = val
                else:
                    current = matrix[row]
                    if node.op == '+=':
                        matrix[row] = current + val
                    elif node.op == '-=':
                        matrix[row] = current - val
                    elif node.op == '*=':
                        matrix[row] = current * val
                    elif node.op == '/=':
                        matrix[row] = current / val

            # Since numpy arrays are mutable references, we don't necessarily need to 'put' back,
            # but it's safe to do nothing if it's the same object reference.

    @on('If')
    def visit(self, node):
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
    def visit(self, node):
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
    def visit(self, node):
        # Range in AST: Range(start, end)
        # Assuming inclusive range [start, end] typical of MATLAB-like languages
        start = self.visit(node.range_expr.start)
        end = self.visit(node.range_expr.end)

        # Create iterator. +1 for inclusive end.
        iterator_values = range(int(start), int(end) + 1)

        self.memory.push(Memory("for_scope"))
        try:
            for i in iterator_values:
                self.memory.insert(node.var, i)  # Set loop variable in current scope
                try:
                    self.visit(node.body)
                except BreakException:
                    break
                except ContinueException:
                    continue
        finally:
            self.memory.pop()

    @on('Range')
    def visit(self, node):
        # This might not be visited directly if handled in 'For',
        # but good to have if ranges are expressions.
        start = self.visit(node.start)
        end = self.visit(node.end)
        return range(int(start), int(end) + 1)

    @on('Break')
    def visit(self, node):
        raise BreakException()

    @on('Continue')
    def visit(self, node):
        raise ContinueException()

    @on('Return')
    def visit(self, node):
        val = None
        if node.expr:
            val = self.visit(node.expr)
        raise ReturnValueException(val)

    @on('Print')
    def visit(self, node):
        # Evaluate all expressions in the print list
        values = [self.visit(expr) for expr in node.expressions]
        print(*values)

    @on('Variable')
    def visit(self, node):
        val = self.memory.get(node.name)
        if val is None:
            # Should be caught by TypeChecker, but runtime safety:
            print(f"Runtime Error: Variable {node.name} not found")
        return val

    @on('IntNum')
    def visit(self, node):
        return int(node.value)

    @on('FloatNum')
    def visit(self, node):
        return float(node.value)

    @on('String')
    def visit(self, node):
        # Remove quotes
        return node.value[1:-1]

    @on('ArrayRef')
    def visit(self, node):
        val = self.memory.get(node.name)
        row = self.visit(node.row_index)

        if node.col_index:
            col = self.visit(node.col_index)
            return val[row, col]
        else:
            return val[row]

    @on('Matrix')
    def visit(self, node):
        # Evaluate elements
        rows = []
        for row_node in node.rows:
            row_vals = [self.visit(elem) for elem in row_node]
            rows.append(row_vals)
        return np.array(rows)

    @on('MatrixFunction')
    def visit(self, node):
        arg1 = self.visit(node.arg1)

        if node.func_name == 'eye':
            return np.eye(arg1)
        elif node.func_name == 'zeros':
            if node.arg2:
                arg2 = self.visit(node.arg2)
                return np.zeros((arg1, arg2))
            return np.zeros((arg1, arg1))  # Default square if one arg? Check syntax
        elif node.func_name == 'ones':
            if node.arg2:
                arg2 = self.visit(node.arg2)
                return np.ones((arg1, arg2))
            return np.ones((arg1, arg1))

    @on('ExpressionStmt')
    def visit(self, node):
        self.visit(node.expr)