"""Unit tests of the reducer: python3 -m unittest from the project root."""


###############################################################################
#                                   IMPORTS                                   #
###############################################################################

import unittest
from lexer import tokenize
from maths.fraction import Fraction
from maths.polynomial import Polynomial
from parsing import parse, Node
from reducer import reduce, ReductionError


###############################################################################
#                                   HELPERS                                   #
###############################################################################


def reduced(source: str) -> Polynomial:
    """
    Runs the three stages, as computor does.

    @param source  the equation as a string
    @return        its reduced polynomial
    """
    return reduce(parse(tokenize(source)))


def poly(coefficients: dict[int, int | Fraction]) -> Polynomial:
    """
    Builds a polynomial from readable coefficients: an int c is turned
    into Fraction(c, 1). poly({0: 1, 2: 3}) is 1 + 3X^2.

    @param coefficients  {exponent: coefficient}
    @return              the polynomial
    """
    return Polynomial({
        exponent: (value if isinstance(value, Fraction)
                   else Fraction(value, 1))
        for exponent, value in coefficients.items()
    })


###############################################################################
#                                    TESTS                                    #
###############################################################################

############################ LEAVES ############################


class TestLeaves(unittest.TestCase):
    """A number is a constant polynomial, X is the polynomial X."""

    def test_number(self):
        self.assertEqual(reduced("5"), poly({0: 5}))

    def test_decimal_stays_exact(self):
        self.assertEqual(reduced("0.1"), poly({0: Fraction(1, 10)}))

    def test_var(self):
        self.assertEqual(reduced("X"), poly({1: 1}))

    def test_zero(self):
        self.assertEqual(reduced("0"), poly({}))


########################## OPERATIONS ##########################


class TestOperations(unittest.TestCase):
    """Each operator combines the polynomials of its operands."""

    def test_addition(self):
        self.assertEqual(reduced("X + 2"), poly({0: 2, 1: 1}))

    def test_subtraction(self):
        self.assertEqual(reduced("X - 2"), poly({0: -2, 1: 1}))

    def test_negation(self):
        self.assertEqual(reduced("-(X + 2)"), poly({0: -2, 1: -1}))

    def test_multiplication(self):
        self.assertEqual(reduced("2(X + 1)"), poly({0: 2, 1: 2}))

    def test_terms_of_the_same_degree_are_merged(self):
        self.assertEqual(reduced("X + 2X + 3X"), poly({1: 6}))

    def test_middle_terms_cancel(self):
        # (X + 1)(X - 1) is X^2 - 1, with no 0 * X left behind
        self.assertEqual(reduced("(X + 1)(X - 1)"), poly({0: -1, 2: 1}))

    def test_priorities_come_from_the_tree(self):
        # 2 + 3X is not (2 + 3)X
        self.assertEqual(reduced("2 + 3X"), poly({0: 2, 1: 3}))


########################## EQUATIONS ###########################


class TestEquations(unittest.TestCase):
    """An equation is reduced to left - right, with "= 0" implied."""

    def test_right_side_moves_to_the_left(self):
        self.assertEqual(reduced("2X = X"), poly({1: 1}))

    def test_same_sides_give_zero_polynomial(self):
        self.assertEqual(reduced("X^2 + 1 = X^2 + 1"), poly({}))

    def test_missing_equal_means_equal_zero(self):
        self.assertEqual(reduced("X + 1"), reduced("X + 1 = 0"))

    def test_complex_equation(self):
        # -(X+1)^2 = 3X  gives  -X^2 - 5X - 1 = 0
        self.assertEqual(reduced("-(X+1)^2 = 3X"),
                         poly({0: -1, 1: -5, 2: -1}))


####################### SUBJECT EXAMPLES #######################


class TestSubjectExamples(unittest.TestCase):
    """The reduced forms printed by the subject."""

    def test_degree_2(self):
        # Reduced form: 4 * X^0 + 4 * X^1 - 9.3 * X^2 = 0
        self.assertEqual(
            reduced("5 * X^0 + 4 * X^1 - 9.3 * X^2 = 1 * X^0"),
            poly({0: 4, 1: 4, 2: Fraction(-93, 10)}))

    def test_degree_1(self):
        # Reduced form: 1 * X^0 + 4 * X^1 = 0
        self.assertEqual(reduced("5 * X^0 + 4 * X^1 = 4 * X^0"),
                         poly({0: 1, 1: 4}))

    def test_degree_3_drops_zero_term(self):
        # Reduced form: 5 * X^0 - 6 * X^1 + 0 * X^2 - 5.6 * X^3 = 0
        result = reduced("8 * X^0 - 6 * X^1 + 0 * X^2 - 5.6 * X^3 "
                         "= 3 * X^0")
        self.assertEqual(result, poly({0: 5, 1: -6, 3: Fraction(-28, 5)}))
        self.assertEqual(result.degree(), 3)

    def test_any_real_is_a_solution(self):
        # Reduced form: 0 * X^0 = 0
        self.assertEqual(reduced("6 * X^0 = 6 * X^0"), poly({}))

    def test_no_solution(self):
        # Reduced form: -5 * X^0 = 0
        self.assertEqual(reduced("10 * X^0 = 15 * X^0"), poly({0: -5}))

    def test_negative_discriminant(self):
        # Reduced form: 1 * X^0 + 2 * X^1 + 5 * X^2 = 0
        self.assertEqual(reduced("1 * X^0 + 2 * X^1 + 5 * X^2 = 0"),
                         poly({0: 1, 1: 2, 2: 5}))

    def test_free_form(self):
        # Reduced form: 5 + 4 * X = 0, degree 1
        result = reduced("5 + 4 * X + X^2= X^2")
        self.assertEqual(result, poly({0: 5, 1: 4}))
        self.assertEqual(result.degree(), 1)


############################ POWER #############################


class TestPower(unittest.TestCase):
    """base^n is base multiplied n times, starting from 1."""

    def test_power_of_x(self):
        self.assertEqual(reduced("X^3"), poly({3: 1}))

    def test_power_of_a_sum(self):
        self.assertEqual(reduced("(X + 1)^2"), poly({0: 1, 1: 2, 2: 1}))

    def test_power_zero_is_one(self):
        self.assertEqual(reduced("X^0"), poly({0: 1}))

    def test_zero_to_the_power_zero_is_one(self):
        self.assertEqual(reduced("0^0"), poly({0: 1}))

    def test_power_one_changes_nothing(self):
        self.assertEqual(reduced("(X + 1)^1"), poly({0: 1, 1: 1}))

    def test_exponent_is_computed_first(self):
        self.assertEqual(reduced("X^(1 + 1)"), poly({2: 1}))

    def test_exponent_reducing_to_zero(self):
        # X - X is the empty polynomial, so the exponent is 0
        self.assertEqual(reduced("X^(X - X)"), poly({0: 1}))

    def test_chained_powers_are_right_associative(self):
        # X^2^3 is X^(2^3) = X^8, not (X^2)^3 = X^6
        self.assertEqual(reduced("X^2^3"), poly({8: 1}))

    def test_power_of_a_number(self):
        self.assertEqual(reduced("2^3"), poly({0: 8}))

    def test_power_of_a_fraction(self):
        self.assertEqual(reduced("0.5^2"), poly({0: Fraction(1, 4)}))

    def test_high_degree_is_kept(self):
        self.assertEqual(reduced("X^5").degree(), 5)


###################### INVALID EXPONENTS #######################


class TestInvalidExponents(unittest.TestCase):
    """The parser accepts any exponent; the reducer refuses the bad ones."""

    def assertReductionError(self, source: str, message: str):
        """
        Checks that reducing fails with this exact message.

        @param source   the equation
        @param message  the expected message, position included
        """
        with self.assertRaises(ReductionError) as ctx:
            reduced(source)
        self.assertEqual(str(ctx.exception), message)

    def test_exponent_with_x(self):
        self.assertReductionError(
            "2^X = 0",
            "The exponent must be a number, it cannot contain X "
            "at position 1")

    def test_exponent_with_x_and_constant(self):
        # the constant 2 must not hide the X
        self.assertReductionError(
            "X^(X + 2) = 0",
            "The exponent must be a number, it cannot contain X "
            "at position 1")

    def test_negative_exponent(self):
        self.assertReductionError(
            "X^-1 = 0",
            "The exponent must be a non-negative integer, found -1 "
            "at position 1")

    def test_decimal_exponent(self):
        self.assertReductionError(
            "X^1.5 = 0",
            "The exponent must be a non-negative integer, found 3/2 "
            "at position 1")

    def test_negative_exponent_after_reduction(self):
        self.assertReductionError(
            "X^(1 - 3) = 0",
            "The exponent must be a non-negative integer, found -2 "
            "at position 1")

    def test_position_points_at_the_faulty_caret(self):
        with self.assertRaises(ReductionError) as ctx:
            reduced("X^2 + 3X^-1 = 0")
        self.assertEqual(ctx.exception.pos, 8)

    def test_error_in_a_nested_power(self):
        # X^2^-1: the inner power 2^-1 is the faulty one
        with self.assertRaises(ReductionError) as ctx:
            reduced("X^2^-1 = 0")
        self.assertEqual(ctx.exception.pos, 3)


######################### UNKNOWN NODE #########################


class TestUnknownNode(unittest.TestCase):
    """A node type the reducer does not know is a bug, not a user error."""

    def test_raises_type_error(self):
        with self.assertRaises(TypeError) as ctx:
            reduce(Node())
        self.assertIn("Node", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
