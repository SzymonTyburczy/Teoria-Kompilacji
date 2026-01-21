# visit.py
import inspect

def on(param_name):
    def f(fn):
        dispatcher = getattr(fn, '_dispatcher', [])
        dispatcher.append(param_name)
        fn._dispatcher = dispatcher
        return fn
    return f

class Visitor(object):
    def __init__(self):
        self.node = None

    def visit(self, node):
        if node is None:
            return None
        self.node = node
        method = self._d.get(node.__class__.__name__, None)
        if method:
            return method(self, node)
        else:
            return self.default(node)

    def default(self, node):
        raise Exception("No visit method for " + node.__class__.__name__)

    @classmethod
    def __init_subclass__(cls):
        cls._d = {}
        for name, method in inspect.getmembers(cls):
            if hasattr(method, '_dispatcher'):
                for param in method._dispatcher:
                    cls._d[param] = method