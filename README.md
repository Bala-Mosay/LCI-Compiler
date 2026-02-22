# LCI-Compiler (Lambda Calculus Interpreter/Compiler)

A high-performance Lambda Calculus Interpreter and Compiler engine built in Python, featuring support for multiple evaluation strategies, recursion via the Y-combinator, and a robust recursive descent parser.


## 🚀 Features

- **Lambda Calculus**: Full support for abstractions (`λx.x`) and applications.
- **Rich Syntax**:
  - Integer arithmetic (`+`, `*`).
  - Booleans and `if-then-else` conditionals.
  - `let` bindings for local variables.
  - `let rec` for recursive function definitions.
- **Evaluation Strategies**: Switch between **Call-by-Value** (Eager) and **Call-by-Name** (Lazy).
- **Environment**: Built-in support for Church encodings (numbers, booleans) and the **Y-combinator**.
- **Interactive REPL**: A user-friendly shell to evaluate expressions instantly.

## 📂 Project Structure

- `main.py`: The main entry point for the CLI and REPL.
- `src/`:
  - `parser.py`: Lexer and Recursive Descent Parser.
  - `interpreter.py`: Evaluation logic and substitution rules.
  - `ast.py`: Abstract Syntax Tree definitions.
  - `environment.py`: Scoping and primitive definitions.
  - `pretty_printer.py`: AST-to-string conversion for readable output.

## 🛠️ Installation

1. Ensure you have Python 3.7+ installed.
2. Clone this repository:
   ```bash
   git clone https://github.com/your-username/compiler-project.git
   cd compiler-project
   ```

## 🎮 Usage

### Interactive REPL
Start the interactive shell:
```bash
python main.py
```
You can then type expressions like:
```text
λ> let x = 5 in x * 2
Result: 10

λ> (λx. x + 1) 10
Result: 11
```

### Command Line Options
Evaluate a single expression:
```bash
python main.py --expr "1 + 2"
```

Run a file:
```bash
python main.py --file examples/test.lambda
```

Change evaluation strategy:
```bash
python main.py --strategy call_by_name
```

Run internal tests:
```bash
python main.py --test
```

## 📝 Examples

**Higher Order Functions:**
```text
(λf.λx. f (f x)) (λn. n + 1) 5
# Result: 7
```

**Recursion with let rec:**
```text
let rec fact = λn. if n = 0 then 1 else n * fact (n + -1) in fact 5
# Result: 120
```

## ⚙️ Evaluation Strategies

- **Call-by-Value**: Arguments are evaluated before being passed to functions. This is the default.
- **Call-by-Name**: Arguments are passed unevaluated and reduced only when needed. This allows for certain types of lazy evaluation.

## 📄 License
MIT License. Feel free to use and modify for educational purposes.
