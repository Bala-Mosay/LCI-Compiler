import re
from typing import List, Optional

# Use absolute import
from src.ast import *


class Lexer:
    @staticmethod
    def tokenize(text: str) -> List[str]:
        text = text.replace('λ', '\\')
        pattern = r'\\|[a-zA-Z_][a-zA-Z0-9_]*|\d+|->|\.|\(|\)|\+|\*|if|then|else|true|false|let|rec|in|='
        tokens = re.findall(pattern, text)
        return [t for t in tokens if t.strip()]


class Parser:
    def __init__(self, tokens: List[str]):
        self.tokens = tokens
        self.pos = 0

    def current_token(self) -> Optional[str]:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def eat(self, expected: Optional[str] = None) -> str:
        if expected and self.current_token() != expected:
            raise SyntaxError(f"Expected '{expected}', got '{self.current_token()}'")
        token = self.current_token()
        self.pos += 1
        return token

    def peek(self, *tokens: str) -> bool:
        current = self.current_token()
        return current in tokens if current else False

    def parse(self) -> Expr:
        return self.parse_let()

    def parse_let(self) -> Expr:
        if self.peek('let'):
            self.eat('let')

            if self.peek('rec'):
                self.eat('rec')
                var = self.eat()
                if not re.match(r'[a-zA-Z_]', var):
                    raise SyntaxError(f"Expected variable name, got '{var}'")
                self.eat('=')
                value = self.parse_let()
                self.eat('in')
                body = self.parse_let()
                return LetRec(var, value, body)
            else:
                var = self.eat()
                if not re.match(r'[a-zA-Z_]', var):
                    raise SyntaxError(f"Expected variable name, got '{var}'")
                self.eat('=')
                value = self.parse_let()
                self.eat('in')
                body = self.parse_let()
                return Let(var, value, body)
        return self.parse_if()

    def parse_if(self) -> Expr:
        if self.peek('if'):
            self.eat('if')
            condition = self.parse_add()
            self.eat('then')
            then_branch = self.parse_add()
            self.eat('else')
            else_branch = self.parse_add()
            return If(condition, then_branch, else_branch)
        return self.parse_add()

    def parse_add(self) -> Expr:
        expr = self.parse_multiply()

        while self.peek('+'):
            self.eat('+')
            right = self.parse_multiply()
            expr = Add(expr, right)

        return expr

    def parse_multiply(self) -> Expr:
        expr = self.parse_application()

        while self.peek('*'):
            self.eat('*')
            right = self.parse_application()
            expr = Multiply(expr, right)

        return expr

    def parse_application(self) -> Expr:
        expr = self.parse_atom()

        while self.current_token() and self.current_token() not in (')', 'then', 'else', 'in', '+', '*'):
            next_atom = self.parse_atom()
            expr = Apply(expr, next_atom)

        return expr

    def parse_atom(self) -> Expr:
        token = self.current_token()
        if not token:
            raise SyntaxError("Unexpected end of input")

        if token == '\\':
            return self.parse_lambda()
        elif token == '(':
            self.eat('(')
            expr = self.parse()
            self.eat(')')
            return expr
        elif token == 'true':
            self.eat('true')
            return Boolean(True)
        elif token == 'false':
            self.eat('false')
            return Boolean(False)
        elif token.isdigit():
            self.eat(token)
            return Number(int(token))
        elif re.match(r'[a-zA-Z_]', token):
            self.eat(token)
            return Var(token)
        else:
            raise SyntaxError(f"Unexpected token: '{token}'")

    def parse_lambda(self) -> Lambda:
        self.eat('\\')
        params = []

        while self.current_token() and self.current_token() not in ('.', '->'):
            param = self.current_token()
            if not re.match(r'[a-zA-Z_]', param):
                raise SyntaxError(f"Expected parameter name, got '{param}'")
            params.append(param)
            self.eat(param)

        if self.peek('->'):
            self.eat('->')
        else:
            self.eat('.')

        body = self.parse()

        for param in reversed(params):
            body = Lambda(param, body)

        return body


def parse_string(text: str) -> Expr:
    tokens = Lexer.tokenize(text)
    parser = Parser(tokens)
    return parser.parse()