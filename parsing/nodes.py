"""
Nodes of the abstract syntax tree (AST) built by the parser.

Each node is a dataclass: two trees are equal when their content is
equal, and they print in a readable way.
"""


###############################################################################
#                                   IMPORTS                                   #
###############################################################################

from dataclasses import dataclass, field

from maths.fraction import Fraction


###############################################################################
#                                    BASE                                     #
###############################################################################

class Node:
    """Common type of every node. It is never instantiated directly."""


###############################################################################
#                                   LEAVES                                    #
###############################################################################

@dataclass
class Number(Node):
    """
    A constant, with its exact value: 9.3 is stored as 93/10.

    @param value  the number read by the lexer, as a Fraction
    """

    value: Fraction


@dataclass
class Var(Node):
    """The unknown X. It holds nothing: there is only one variable."""


###############################################################################
#                                 OPERATIONS                                  #
###############################################################################

@dataclass
class Neg(Node):
    """
    The negation of a subtree, written with a unary minus: -X.

    @param operand  the negated subtree
    """

    operand: Node


@dataclass
class BinOp(Node):
    """
    Common structure of the operations with two operands.
    The order matters for Sub and Pow: 1 - X is not X - 1.

    @param left_child   the left operand
    @param right_child  the right operand
    """

    left_child: Node
    right_child: Node


class Add(BinOp):
    """Addition: left + right."""


class Sub(BinOp):
    """Subtraction: left - right."""


class Mul(BinOp):
    """Multiplication: left * right, explicit or implicit (4X)."""


@dataclass
class Pow(BinOp):
    """Power: left ^ right, where left is the base and right the exponent."""
    pos: int = field(default=0, compare=False, repr=False)


###############################################################################
#                                  EQUATION                                   #
###############################################################################

@dataclass
class Equation(Node):
    """
    Root of the tree. It is not a BinOp: an equation is not computed,
    its two sides are compared.

    @param left_child   the left side of '='
    @param right_child  the right side of '=', Number(Fraction(0, 1)) when
                        omitted
    """

    left_child: Node
    right_child: Node
