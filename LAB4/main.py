import sys
from scanner import Scanner
from parser import MatrixParser
import TreePrinter
from TypeChecker import TypeChecker


if __name__ == '__main__':
    filename = sys.argv[1] if len(sys.argv) > 1 else "example1.m"

    try:
        with open(filename, "r") as file:
            text = file.read()

        scanner = Scanner()
        parser = MatrixParser()

        ast = parser.parse(scanner.tokenize(text))

        if ast and not parser.errors:
            # Print AST
            # ast.printTree()
            
            # Type checking
            typeChecker = TypeChecker()
            typeChecker.visit(ast)
            
            if not typeChecker.errors:
                print("No semantic errors found.")
        elif parser.errors:
            print(f"Parsing failed with {len(parser.errors)} error(s)")

    except FileNotFoundError:
        print(f"Error: File '{filename}' not found")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()