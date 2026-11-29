from dataclasses import dataclass


class Node:
    pass


@dataclass
class Number(Node):
    value: float


@dataclass
class Var(Node):
    pass


@dataclass
class Neg(Node):
    operand: Node


@dataclass
class BinOp(Node):
    left_child: Node
    right_child: Node


class Add(BinOp):
    pass


class Sub(BinOp):
    pass


class Mul(BinOp):
    pass


class Pow(BinOp):
    pass


@dataclass
class Equation(Node):
    left_child: Node
    right_child: Node
