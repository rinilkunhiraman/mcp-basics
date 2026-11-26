# Register our first tool
def add(a: int, b: int) -> int:
    """Add two integers and return their sum"""
    return a + b


def subtract(a: int, b: int) -> int:
    """Subtract two integers and return their difference"""
    return a - b


def multiply(a: int, b: int) -> int:
    """Multiply two integers and return their product"""
    return a * b


def divide(a: float, b: float) -> float:
    """Divide two integers and return their quotient"""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


def word_count(text: str) -> int:
    """Count the number of words in a text string."""
    return len(text.split())
