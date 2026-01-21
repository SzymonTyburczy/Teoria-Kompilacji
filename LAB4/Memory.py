# Memory.py

class Memory:
    def __init__(self, name): # memory name
        self.name = name
        self.symbols = {}

    def has_key(self, name):  # variable name
        return name in self.symbols

    def get(self, name):      # gets from memory current value of variable <name>
        return self.symbols.get(name)

    def put(self, name, value):  # puts into memory current value of variable <name>
        self.symbols[name] = value

class MemoryStack:
    def __init__(self, memory=None): # initialize memory stack with memory <memory>
        self.stack = []
        if memory:
            self.stack.append(memory)
        else:
            self.stack.append(Memory("global"))

    def get(self, name):             # gets from memory stack current value of variable <name>
        # Look for the variable starting from the top of the stack (most local)
        for memory in reversed(self.stack):
            if memory.has_key(name):
                return memory.get(name)
        return None

    def insert(self, name, value): # inserts into memory stack variable <name> with value <value>
        # Insert into the current (top) scope
        self.stack[-1].put(name, value)

    def set(self, name, value): # sets variable <name> to value <value>
        # Update variable in the scope where it is defined
        for memory in reversed(self.stack):
            if memory.has_key(name):
                memory.put(name, value)
                return
        # If not found, insert into current scope (or global, depending on language semantics)
        self.stack[-1].put(name, value)

    def push(self, memory): # pushes memory <memory> onto the stack
        self.stack.append(memory)

    def pop(self):          # pops the top memory from the stack
        return self.stack.pop()