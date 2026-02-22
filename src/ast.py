from dataclasses import dataclass
from typing import Union, List

@dataclass
class Var:
    name: str

@dataclass
class Lambda:
    param: str
    body: 'Expr'

@dataclass
class Apply:
    func: 'Expr'
    arg: 'Expr'

@dataclass
class Number:
    value: int

@dataclass
class Boolean:
    value: bool

@dataclass
class Add:
    left: 'Expr'
    right: 'Expr'

@dataclass
class Multiply:
    left: 'Expr'
    right: 'Expr'

@dataclass
class If:
    condition: 'Expr'
    then_branch: 'Expr'
    else_branch: 'Expr'

@dataclass
class Let:
    var: str
    value: 'Expr'
    body: 'Expr'

@dataclass
class LetRec:
    var: str
    value: 'Expr'
    body: 'Expr'

@dataclass
class Primitive:
    name: str

Expr = Union[Var, Lambda, Apply, Number, Boolean, Add, Multiply, If, Let, LetRec, Primitive]