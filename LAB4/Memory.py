# Memory.py

class Memory:
    def __init__(self, name):
        self.name = name
        self.symbols = {}

    def has_key(self, name):
        return name in self.symbols

    def get(self, name):
        return self.symbols.get(name)

    def put(self, name, value):
        self.symbols[name] = value

class MemoryStack:
    def __init__(self, memory=None):
        self.stack = []
        if memory:
            self.stack.append(memory)
        else:
            self.stack.append(Memory("global"))

    def get(self, name):            

        for memory in reversed(self.stack):
            if memory.has_key(name):
                return memory.get(name)
        return None

    def insert(self, name, value):

        self.stack[-1].put(name, value)

    def set(self, name, value):
        for memory in reversed(self.stack):
            if memory.has_key(name):
                memory.put(name, value)
                return
        self.stack[-1].put(name, value)

    def push(self, memory):
        self.stack.append(memory)

    def pop(self):
        return self.stack.pop()