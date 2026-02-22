import cmd
import sys
from src.parser import parse_string
from src.interpreter import Interpreter
from src.pretty_printer import PrettyPrinter


class REPL(cmd.Cmd):
    def __init__(self):
        super().__init__()
        self.interpreter = Interpreter()
        self.prompt = "λ> "
        self.intro = "Functional Language Interpreter. Type 'help' for commands."

    def do_eval(self, arg):
        """Evaluate an expression: eval <expression>"""
        if not arg:
            print("Usage: eval <expression>")
            return

        try:
            expr = parse_string(arg)
            result = self.interpreter.evaluate(expr)
            print(PrettyPrinter.print(result))
        except Exception as e:
            print(f"Error: {e}")

    def do_strategy(self, arg):
        """Change evaluation strategy: strategy <call_by_value|call_by_name>"""
        strategies = ['call_by_value', 'call_by_name']
        if not arg or arg not in strategies:
            print(f"Available strategies: {', '.join(strategies)}")
            return

        self.interpreter.change_strategy(arg)
        print(f"Strategy changed to: {arg}")

    def do_env(self, arg):
        """Show current environment"""
        # Simple environment display - in a real implementation,
        # you'd want to traverse the environment chain
        print("Environment (simplified):")
        for name in ['true', 'false', 'Y', 'zero', 'one', 'two']:
            try:
                value = self.interpreter.environment.get(name)
                print(f"  {name} = {PrettyPrinter.print(value)}")
            except:
                pass

    def do_load(self, arg):
        """Load and execute a file: load <filename>"""
        if not arg:
            print("Usage: load <filename>")
            return

        try:
            with open(arg, 'r') as f:
                content = f.read()

            # Split by lines and execute each
            for line in content.split('\n'):
                line = line.strip()
                if line and not line.startswith('#'):
                    print(f"λ> {line}")
                    try:
                        expr = parse_string(line)
                        result = self.interpreter.evaluate(expr)
                        print(PrettyPrinter.print(result))
                    except Exception as e:
                        print(f"Error: {e}")
                    print()

        except FileNotFoundError:
            print(f"File not found: {arg}")
        except Exception as e:
            print(f"Error loading file: {e}")

    def do_quit(self, arg):
        """Exit the interpreter"""
        print("Goodbye!")
        return True

    def default(self, line):
        """Handle direct expression input"""
        if line.strip() in ('quit', 'exit', 'q'):
            return self.do_quit(line)

        try:
            expr = parse_string(line)
            result = self.interpreter.evaluate(expr)
            print(PrettyPrinter.print(result))
        except Exception as e:
            print(f"Error: {e}")

    def emptyline(self):
        pass


def start_repl():
    repl = REPL()
    repl.cmdloop()