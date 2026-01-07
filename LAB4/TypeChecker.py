#!/usr/bin/python
import AST
from SymbolTable import SymbolTable, VariableSymbol


class NodeVisitor(object):
    def visit(self, node):
        method = 'visit_' + node.__class__.__name__
        visitor = getattr(self, method, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        if isinstance(node, list):
            for elem in node:
                self.visit(elem)
        else:
            if hasattr(node, '__dict__'):
                for attr_name, attr_value in node.__dict__.items():
                    if isinstance(attr_value, AST.Node):
                        self.visit(attr_value)
                    elif isinstance(attr_value, list):
                        for item in attr_value:
                            if isinstance(item, AST.Node):
                                self.visit(item)


class TypeChecker(NodeVisitor):
    def __init__(self):
        self.symbol_table = SymbolTable(None, "root")
        self.loop_depth = 0
        self.errors = []
        
        # Type compatibility for binary operations
        self.ttype = {
            # Arithmetic operations
            '+': {
                ('int', 'int'): 'int',
                ('int', 'float'): 'float',
                ('float', 'int'): 'float',
                ('float', 'float'): 'float',
                ('vector', 'vector'): 'vector',
                ('matrix', 'matrix'): 'matrix',
            },
            '-': {
                ('int', 'int'): 'int',
                ('int', 'float'): 'float',
                ('float', 'int'): 'float',
                ('float', 'float'): 'float',
                ('vector', 'vector'): 'vector',
                ('matrix', 'matrix'): 'matrix',
            },
            '*': {
                ('int', 'int'): 'int',
                ('int', 'float'): 'float',
                ('float', 'int'): 'float',
                ('float', 'float'): 'float',
                ('matrix', 'matrix'): 'matrix',
                ('vector', 'vector'): 'int',  # dot product
            },
            '/': {
                ('int', 'int'): 'int',
                ('int', 'float'): 'float',
                ('float', 'int'): 'float',
                ('float', 'float'): 'float',
                ('matrix', 'matrix'): 'matrix',
            },
            # Element-wise operations
            '.+': {
                ('vector', 'vector'): 'vector',
                ('matrix', 'matrix'): 'matrix',
            },
            '.-': {
                ('vector', 'vector'): 'vector',
                ('matrix', 'matrix'): 'matrix',
            },
            '.*': {
                ('vector', 'vector'): 'vector',
                ('matrix', 'matrix'): 'matrix',
            },
            './': {
                ('vector', 'vector'): 'vector',
                ('matrix', 'matrix'): 'matrix',
            },
            # Comparison operations
            '<': {
                ('int', 'int'): 'int',
                ('int', 'float'): 'int',
                ('float', 'int'): 'int',
                ('float', 'float'): 'int',
            },
            '>': {
                ('int', 'int'): 'int',
                ('int', 'float'): 'int',
                ('float', 'int'): 'int',
                ('float', 'float'): 'int',
            },
            '<=': {
                ('int', 'int'): 'int',
                ('int', 'float'): 'int',
                ('float', 'int'): 'int',
                ('float', 'float'): 'int',
            },
            '>=': {
                ('int', 'int'): 'int',
                ('int', 'float'): 'int',
                ('float', 'int'): 'int',
                ('float', 'float'): 'int',
            },
            '==': {
                ('int', 'int'): 'int',
                ('int', 'float'): 'int',
                ('float', 'int'): 'int',
                ('float', 'float'): 'int',
                ('string', 'string'): 'int',
            },
            '!=': {
                ('int', 'int'): 'int',
                ('int', 'float'): 'int',
                ('float', 'int'): 'int',
                ('float', 'float'): 'int',
                ('string', 'string'): 'int',
            },
        }

    def error(self, msg, lineno=None):
        if lineno:
            error_msg = f"Line {lineno}: {msg}"
        else:
            error_msg = msg
        self.errors.append(error_msg)
        print(error_msg)

    def visit_Program(self, node):
        for stmt in node.statements:
            self.visit(stmt)

    def visit_BinOp(self, node):
        type1 = self.visit(node.left)
        type2 = self.visit(node.right)
        op = node.op
        
        if type1 is None or type2 is None:
            return None
            
        lineno = getattr(node, 'lineno', None)
        
        # Check if operation is valid
        if op in self.ttype:
            key = (type1[0] if isinstance(type1, tuple) else type1, 
                   type2[0] if isinstance(type2, tuple) else type2)
            
            if key not in self.ttype[op]:
                self.error(f"Type mismatch: cannot perform '{op}' on {type1} and {type2}", lineno)
                return None
            
            # Check dimensions for matrix/vector operations
            if isinstance(type1, tuple) and isinstance(type2, tuple):
                if type1[0] in ['vector', 'matrix'] and type2[0] in ['vector', 'matrix']:
                    if op in ['+', '-', '.+', '.-', '.*', './']:
                        # Element-wise operations require same dimensions
                        if type1[1] != type2[1]:
                            self.error(f"Incompatible dimensions for '{op}': {type1[1]} and {type2[1]}", lineno)
                            return None
                        return (type1[0], type1[1])
                    elif op == '*':
                        # Matrix multiplication: (m,n) * (n,p) = (m,p)
                        if type1[0] == 'matrix' and type2[0] == 'matrix':
                            if type1[1][1] != type2[1][0]:
                                self.error(f"Incompatible dimensions for matrix multiplication: {type1[1]} and {type2[1]}", lineno)
                                return None
                            return ('matrix', (type1[1][0], type2[1][1]))
                        elif type1[0] == 'vector' and type2[0] == 'vector':
                            if type1[1][0] != type2[1][0]:
                                self.error(f"Incompatible dimensions for vector dot product: {type1[1]} and {type2[1]}", lineno)
                                return None
                            return 'int'
            
            result_type = self.ttype[op].get(key)
            if isinstance(type1, tuple) and result_type == type1[0]:
                return type1
            if isinstance(type2, tuple) and result_type == type2[0]:
                return type2
            return result_type
        
        self.error(f"Unknown operator: {op}", lineno)
        return None

    def visit_UnaryOp(self, node):
        expr_type = self.visit(node.expr)
        lineno = getattr(node, 'lineno', None)
        
        if node.op == '-':
            if expr_type in ['int', 'float'] or (isinstance(expr_type, tuple) and expr_type[0] in ['vector', 'matrix']):
                return expr_type
            self.error(f"Cannot apply unary minus to {expr_type}", lineno)
            return None
        elif node.op == 'TRANSPOSE':
            if isinstance(expr_type, tuple):
                if expr_type[0] == 'matrix':
                    # Transpose (m,n) -> (n,m)
                    return ('matrix', (expr_type[1][1], expr_type[1][0]))
                elif expr_type[0] == 'vector':
                    # Vector transpose
                    return expr_type
            self.error(f"Cannot transpose {expr_type}", lineno)
            return None
        
        return expr_type

    def visit_Assign(self, node):
        expr_type = self.visit(node.expr)
        lineno = getattr(node, 'lineno', None)
        
        if isinstance(node.lvalue, AST.Variable):
            var_name = node.lvalue.name
            
            if node.op == '=':
                # Simple assignment
                if expr_type:
                    self.symbol_table.put(var_name, VariableSymbol(var_name, expr_type[0] if isinstance(expr_type, tuple) else expr_type, 
                                                                   expr_type[1] if isinstance(expr_type, tuple) else None))
            else:
                # Compound assignment (+=, -=, *=, /=)
                var_symbol = self.symbol_table.get(var_name)
                if var_symbol is None:
                    self.error(f"Variable '{var_name}' not defined", lineno)
                    return None
                
                var_type = (var_symbol.type, var_symbol.shape) if var_symbol.shape else var_symbol.type
                
                # Convert compound assignment to binary operation
                op = node.op[0]  # Get '+', '-', '*', '/' from '+=', etc.
                result_type = self.check_binary_op(op, var_type, expr_type, lineno)
                
                if result_type and var_type != result_type:
                    self.error(f"Type mismatch in compound assignment", lineno)
        
        elif isinstance(node.lvalue, AST.ArrayRef):
            self.visit(node.lvalue)
        
        return expr_type

    def check_binary_op(self, op, type1, type2, lineno):
        if op not in self.ttype:
            return None
        
        key = (type1[0] if isinstance(type1, tuple) else type1,
               type2[0] if isinstance(type2, tuple) else type2)
        
        if key not in self.ttype[op]:
            self.error(f"Type mismatch in operation '{op}': {type1} and {type2}", lineno)
            return None
        
        return self.ttype[op][key]

    def visit_If(self, node):
        self.visit(node.condition)
        self.visit(node.then_stmt)
        if node.else_stmt:
            self.visit(node.else_stmt)

    def visit_While(self, node):
        self.visit(node.condition)
        self.loop_depth += 1
        self.visit(node.body)
        self.loop_depth -= 1

    def visit_For(self, node):
        self.visit(node.range_expr)
        
        # Add loop variable to symbol table
        self.symbol_table.put(node.var, VariableSymbol(node.var, 'int'))
        
        self.loop_depth += 1
        self.visit(node.body)
        self.loop_depth -= 1

    def visit_Range(self, node):
        start_type = self.visit(node.start)
        end_type = self.visit(node.end)
        
        lineno = getattr(node, 'lineno', None)
        
        if start_type not in ['int', 'float']:
            self.error(f"Range start must be numeric, got {start_type}", lineno)
        if end_type not in ['int', 'float']:
            self.error(f"Range end must be numeric, got {end_type}", lineno)
        
        return 'range'

    def visit_Break(self, node):
        lineno = getattr(node, 'lineno', None)
        if self.loop_depth == 0:
            self.error("break statement outside loop", lineno)

    def visit_Continue(self, node):
        lineno = getattr(node, 'lineno', None)
        if self.loop_depth == 0:
            self.error("continue statement outside loop", lineno)

    def visit_Return(self, node):
        if node.expr:
            self.visit(node.expr)

    def visit_Print(self, node):
        for expr in node.expressions:
            self.visit(expr)

    def visit_Compound(self, node):
        self.symbol_table = self.symbol_table.pushScope("compound")
        for stmt in node.statements:
            self.visit(stmt)
        self.symbol_table = self.symbol_table.popScope()

    def visit_Variable(self, node):
        var_symbol = self.symbol_table.get(node.name)
        lineno = getattr(node, 'lineno', None)
        
        if var_symbol is None:
            self.error(f"Variable '{node.name}' not defined", lineno)
            return None
        
        if var_symbol.shape:
            return (var_symbol.type, var_symbol.shape)
        return var_symbol.type

    def visit_IntNum(self, node):
        return 'int'

    def visit_FloatNum(self, node):
        return 'float'

    def visit_String(self, node):
        return 'string'

    def visit_ArrayRef(self, node):
        var_symbol = self.symbol_table.get(node.name)
        lineno = getattr(node, 'lineno', None)
        
        if var_symbol is None:
            self.error(f"Variable '{node.name}' not defined", lineno)
            return None
        
        row_type = self.visit(node.row_index)
        
        if row_type not in ['int', 'float']:
            self.error(f"Array index must be numeric, got {row_type}", lineno)
        
        # Check if it's a matrix reference or vector reference
        if node.col_index:
            # Matrix reference: array[row, col]
            col_type = self.visit(node.col_index)
            if col_type not in ['int', 'float']:
                self.error(f"Array index must be numeric, got {col_type}", lineno)
            
            if var_symbol.type != 'matrix':
                self.error(f"Variable '{node.name}' is not a matrix", lineno)
                return None
            
            # Check bounds if indices are constants
            if isinstance(node.row_index, AST.IntNum) and isinstance(node.col_index, AST.IntNum):
                if var_symbol.shape:
                    rows, cols = var_symbol.shape
                    if node.row_index.value < 0 or node.row_index.value >= rows:
                        self.error(f"Row index {node.row_index.value} out of bounds for matrix of shape {var_symbol.shape}", lineno)
                    if node.col_index.value < 0 or node.col_index.value >= cols:
                        self.error(f"Column index {node.col_index.value} out of bounds for matrix of shape {var_symbol.shape}", lineno)
            
            return 'int'  # Single element
        else:
            # Vector reference: array[index]
            if var_symbol.type == 'vector':
                # Check bounds if index is constant
                if isinstance(node.row_index, AST.IntNum):
                    if var_symbol.shape:
                        size = var_symbol.shape[0]
                        if node.row_index.value < 0 or node.row_index.value >= size:
                            self.error(f"Index {node.row_index.value} out of bounds for vector of size {size}", lineno)
                return 'int'  # Single element
            elif var_symbol.type == 'matrix':
                # Accessing a row of a matrix
                if isinstance(node.row_index, AST.IntNum):
                    if var_symbol.shape:
                        rows = var_symbol.shape[0]
                        if node.row_index.value < 0 or node.row_index.value >= rows:
                            self.error(f"Row index {node.row_index.value} out of bounds for matrix of shape {var_symbol.shape}", lineno)
                if var_symbol.shape:
                    return ('vector', (var_symbol.shape[1],))
                return 'vector'
            else:
                self.error(f"Cannot index non-array type {var_symbol.type}", lineno)
                return None

    def visit_Matrix(self, node):
        lineno = getattr(node, 'lineno', None)
        
        if not node.rows:
            return ('matrix', (0, 0))
        
        # First, evaluate all row types
        row_types = []
        for row in node.rows:
            row_elements = []
            for elem in row:
                elem_type = self.visit(elem)
                row_elements.append(elem_type)
            row_types.append(row_elements)
        
        # Check if this is a matrix of vectors (nested structure)
        # If first element of first row is a vector/matrix, we have nested structure
        if row_types and row_types[0] and isinstance(row_types[0][0], tuple):
            # This is like [[1,2,3], [4,5,6]] - matrix built from vectors
            first_elem_type = row_types[0][0]
            
            if first_elem_type[0] == 'vector':
                # Check all elements are vectors of same length
                expected_len = first_elem_type[1][0]
                
                for i, row in enumerate(row_types):
                    for j, elem_type in enumerate(row):
                        if not isinstance(elem_type, tuple) or elem_type[0] != 'vector':
                            self.error(f"Inconsistent matrix structure: mixing vectors and scalars", lineno)
                            return None
                        if elem_type[1][0] != expected_len:
                            self.error(f"Matrix initialized with vectors of different sizes: {expected_len} vs {elem_type[1][0]}", lineno)
                
                # Return matrix dimensions: (number of vectors, vector length)
                num_rows = len(row_types)
                return ('matrix', (num_rows, expected_len))
            elif first_elem_type[0] == 'matrix':
                self.error(f"Cannot create matrix from matrix elements", lineno)
                return None
        
        # Standard case: matrix of scalars
        first_row_len = len(node.rows[0])
        for i, row in enumerate(node.rows):
            if len(row) != first_row_len:
                self.error(f"Matrix row {i} has different length ({len(row)}) than first row ({first_row_len})", lineno)
                return None
            
            # Check types in row - only scalars allowed
            for j, elem_type in enumerate(row_types[i]):
                if elem_type not in ['int', 'float']:
                    if isinstance(elem_type, tuple):
                        self.error(f"Matrix elements must be scalar values, got {elem_type[0]}", lineno)
                    else:
                        self.error(f"Matrix elements must be numeric, got {elem_type}", lineno)
        
        num_rows = len(node.rows)
        num_cols = first_row_len
        
        if num_rows == 1:
            return ('vector', (num_cols,))
        
        return ('matrix', (num_rows, num_cols))

    def visit_MatrixFunction(self, node):
        arg1_type = self.visit(node.arg1)
        lineno = getattr(node, 'lineno', None)
        
        if arg1_type not in ['int', 'float']:
            self.error(f"Function '{node.func_name}' requires integer argument, got {arg1_type}", lineno)
            return None
        
        # Check if it's a single argument (square matrix) or two arguments (rectangular)
        if node.arg2 is None:
            # Single argument: eye(n), zeros(n), ones(n) - creates nxn matrix
            if isinstance(node.arg1, AST.IntNum):
                size = node.arg1.value
                if size <= 0:
                    self.error(f"Function '{node.func_name}' requires positive integer argument", lineno)
                    return None
                return ('matrix', (size, size))
            return ('matrix', (None, None))
        else:
            # Two arguments: zeros(m, n), ones(m, n) - creates mxn matrix
            arg2_type = self.visit(node.arg2)
            
            if arg2_type not in ['int', 'float']:
                self.error(f"Function '{node.func_name}' requires integer arguments, got {arg2_type}", lineno)
                return None
            
            # eye() doesn't support two arguments in MATLAB
            if node.func_name == 'eye' and node.arg2 is not None:
                if isinstance(node.arg1, AST.IntNum) and isinstance(node.arg2, AST.IntNum):
                    rows = node.arg1.value
                    cols = node.arg2.value
                    if rows <= 0 or cols <= 0:
                        self.error(f"Function '{node.func_name}' requires positive integer arguments", lineno)
                        return None
                    return ('matrix', (rows, cols))
                return ('matrix', (None, None))
            
            if isinstance(node.arg1, AST.IntNum) and isinstance(node.arg2, AST.IntNum):
                rows = node.arg1.value
                cols = node.arg2.value
                if rows <= 0 or cols <= 0:
                    self.error(f"Function '{node.func_name}' requires positive integer arguments", lineno)
                    return None
                return ('matrix', (rows, cols))
            
            return ('matrix', (None, None))

    def visit_ExpressionStmt(self, node):
        self.visit(node.expr)