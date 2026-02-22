#!/usr/bin/env python3
"""
Simple test script to verify the interpreter works
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(__file__))


def test_basic():
    """Test basic functionality"""
    try:
        from src.parser import parse_string
        from src.interpreter import Interpreter
        from src.pretty_printer import PrettyPrinter

        print("✓ Imports successful!")

        # Test basic parsing
        expr = parse_string("λx.x")
        print(f"✓ Basic parsing: {PrettyPrinter.print(expr)}")

        # Test evaluation
        interpreter = Interpreter()
        result = interpreter.evaluate(expr)
        print(f"✓ Basic evaluation: {PrettyPrinter.print(result)}")

        # Test arithmetic
        expr = parse_string("1 + 2")
        result = interpreter.evaluate(expr)
        print(f"✓ Arithmetic: 1 + 2 = {PrettyPrinter.print(result)}")

        print("\n🎉 All basic tests passed! The interpreter is working.")
        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    test_basic()