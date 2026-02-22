import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from parser import parse_string
from ast import *


def test_basic_parsing():
    # Test variables
    assert parse_string("x") == Var("x")

    # Test lambdas
    assert parse_string("λx.x") == Lambda("x", Var("x"))

    # Test applications
    assert parse_string("f x") == Apply(Var("f"), Var("x"))

    # Test numbers
    assert parse_string("123") == Number(123)

    print("All parser tests passed!")


if __name__ == '__main__':
    test_basic_parsing()