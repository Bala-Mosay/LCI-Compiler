#!/usr/bin/env python3
"""
Functional Language Interpreter - Working Version
"""

import argparse
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

from src.parser import parse_string
from src.interpreter import Interpreter
from src.pretty_printer import PrettyPrinter


def simple_repl():
    """A simple REPL that doesn't use the cmd module"""
    interpreter = Interpreter()

    print("Functional Language Interpreter - Simple REPL")
    print("Type 'quit' to exit, 'help' for commands")
    print("Examples: λx.x, 1 + 2, let x = 5 in x * 2")

    while True:
        try:
            text = input("λ> ").strip()

            if text.lower() in ('quit', 'exit', 'q'):
                break
            elif text.lower() == 'help':
                print("Commands: quit, help, strategy <cbv|cbn>")
                continue
            elif text.startswith('strategy '):
                strategy = text.split()[1]
                if strategy in ('cbv', 'cbn'):
                    interpreter.change_strategy('call_by_value' if strategy == 'cbv' else 'call_by_name')
                    print(f"Strategy set to: {strategy}")
                else:
                    print("Unknown strategy. Use 'cbv' or 'cbn'")
                continue

            if not text:
                continue

            expr = parse_string(text)
            print("Parsed:  ", PrettyPrinter.print(expr))

            result = interpreter.evaluate(expr)
            print("Result:  ", PrettyPrinter.print(result))
            print()

        except KeyboardInterrupt:
            print("\nUse 'quit' to exit")
        except Exception as e:
            print(f"Error: {e}")


def run_tests():
    """Run basic tests"""
    interpreter = Interpreter()
    tests = [
        ("λx.x", "λx.x"),
        ("(λx.x) 5", "5"),
        ("1 + 2", "3"),
        ("3 * 4", "12"),
        ("if true then 1 else 2", "1"),
        ("let x = 5 in x * 2", "10"),
    ]

    print("Running tests...")
    print("=" * 40)

    all_passed = True
    for code, expected in tests:
        try:
            expr = parse_string(code)
            result = interpreter.evaluate(expr)
            result_str = PrettyPrinter.print(result)
            status = "PASS" if result_str == expected else "FAIL"
            print(f"{status}: {code} -> {result_str} (expected: {expected})")
            if status == "FAIL":
                all_passed = False
        except Exception as e:
            print(f"ERROR: {code} -> {e}")
            all_passed = False

    print("=" * 40)
    if all_passed:
        print("All tests passed!")
    else:
        print("Some tests failed!")

    return all_passed


def execute_file(filename: str, strategy: str = 'call_by_value'):
    """Execute a file containing lambda expressions"""
    try:
        with open(filename, 'r') as f:
            content = f.read()

        interpreter = Interpreter(strategy)

        for line in content.split('\n'):
            line = line.strip()
            if line and not line.startswith('#'):
                try:
                    expr = parse_string(line)
                    result = interpreter.evaluate(expr)
                    print(f"{line} -> {PrettyPrinter.print(result)}")
                except Exception as e:
                    print(f"Error in '{line}': {e}")

    except FileNotFoundError:
        print(f"File not found: {filename}")
    except Exception as e:
        print(f"Error: {e}")


def main():
    parser = argparse.ArgumentParser(description='Functional Language Interpreter')
    parser.add_argument('--file', '-f', help='Execute a file')
    parser.add_argument('--strategy', '-s', choices=['call_by_value', 'call_by_name'],
                        default='call_by_value', help='Evaluation strategy')
    parser.add_argument('--test', '-t', action='store_true', help='Run tests')
    parser.add_argument('--expr', '-e', help='Evaluate a single expression')

    args = parser.parse_args()

    if args.test:
        run_tests()
    elif args.file:
        execute_file(args.file, args.strategy)
    elif args.expr:
        try:
            interpreter = Interpreter(args.strategy)
            expr = parse_string(args.expr)
            result = interpreter.evaluate(expr)
            print(PrettyPrinter.print(result))
        except Exception as e:
            print(f"Error: {e}")
    else:
        simple_repl()


if __name__ == '__main__':
    main()