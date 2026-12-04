"""Reducer: third stage of computor, turns the AST into a Polynomial."""


###############################################################################
#                                   IMPORTS                                   #
###############################################################################

from maths.fraction import Fraction
from maths.polynomial import Polynomial
from parsing.nodes import Node, Number, Var, Pow, Add, Sub, Mul, Neg, Equation


###############################################################################
#                                   ERRORS                                    #
###############################################################################


class ReductionError(Exception):
    """Raised when a valid tree is not a polynomial, as X^-1 or 2^X."""

    def __init__(self, message: str, pos: int) -> None:
        """
        Adds the position to the message and keeps it.

        @param message  what is wrong with the expression
        @param pos      index of the faulty '^' in the source string
        """
        self.pos = pos
        super().__init__(f"{message} at position {pos}")


###############################################################################
#                                   REDUCER                                   #
###############################################################################


def reduce(node: Node) -> Polynomial:
    """
    Computes the polynomial of a tree, from the leaves up: each node
    combines the polynomials of its children. An equation gives
    left - right, so the result is the reduced form "... = 0".
    Raises ReductionError on an exponent that is not a constant
    non-negative integer.

    @param node  the root of the tree, or any subtree
    @return      its polynomial
    """
    match node:

        case Number(value):
            return Polynomial({0: value})

        case Var():
            return Polynomial({1: Fraction(1, 1)})

        case Pow():
            base = reduce(node.left_child)
            exponent = reduce(node.right_child)

            # a constant has no term in X: its only key can be 0
            if any(key != 0 for key in exponent.coefficients):
                raise ReductionError(
                    "The exponent must be a number, it cannot contain X",
                    node.pos)

            # the empty polynomial is 0, so X^(X-X) is X^0
            power = exponent.coefficients.get(0, Fraction(0, 1))
            if power.numerator < 0 or power.denominator != 1:
                raise ReductionError(
                    "The exponent must be a non-negative integer, "
                    f"found {power}",
                    node.pos)

            result = Polynomial({0: Fraction(1, 1)})
            for _ in range(power.numerator):
                result *= base
            return result

        case Add():
            return (reduce(node.left_child) + reduce(node.right_child))

        case Sub():
            return (reduce(node.left_child) - reduce(node.right_child))

        case Mul():
            return (reduce(node.left_child) * reduce(node.right_child))

        case Neg():
            return -reduce(node.operand)

        case Equation():
            return (reduce(node.left_child) - reduce(node.right_child))

        case _:
            raise TypeError(
                f"Cannot reduce a node of type {type(node).__name__}")
