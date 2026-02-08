# example.py - initial version
def greet(name):
    if not name:
        return "Hello, Stranger"
    return f"Hello, {name}"

def add(a, b):
    return a + b

def multiply(a, b):
    # Added error check for non-numbers
    if not isinstance(a,(int, float)) or not isinstance(b,(int, float)):
        return None
    return a * b
