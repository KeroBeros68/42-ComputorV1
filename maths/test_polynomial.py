"""Unit tests of Polynomial: python3 -m unittest from the project root."""


###############################################################################
#                                   IMPORTS                                   #
###############################################################################

import unittest
from maths.fraction import Fraction
from maths.polynomial import Polynomial


###############################################################################
#                                   HELPERS                                   #
###############################################################################

def poly(coefficients: dict[int, int | Fraction]) -> Polynomial:
    """
    Builds a polynomial from readable coefficients: an int c is turned
    into Fraction(c, 1), a Fraction is kept as it is.
    poly({0: 1, 2: 3}) is 1 + 3X^2.

    @param coefficients  {exponent: coefficient}
    @return              the polynomial
    """
    return Polynomial({
        exponent: (value if isinstance(value, Fraction)
                   else Fraction(value, 1))
        for exponent, value in coefficients.items()
    })


# 1 + X, X - 1 and X, used by several tests
X_PLUS_1 = {0: 1, 1: 1}
X_MINUS_1 = {0: -1, 1: 1}
X = {1: 1}


###############################################################################
#                                    TESTS                                    #
###############################################################################

######################### CONSTRUCTION #########################

class TestConstruction(unittest.TestCase):
    """The constructor keeps the coefficients and drops the zero ones."""

    def test_zero_coefficients_are_dropped(self):
        # equality compares the stored dicts: a kept zero would differ
        self.assertEqual(poly({0: 1, 1: 0, 2: 3}), poly({0: 1, 2: 3}))

    def test_zero_fraction_is_dropped(self):
        self.assertEqual(poly({1: Fraction(0, 5)}), poly({}))

    def test_all_zero_is_the_zero_polynomial(self):
        self.assertEqual(poly({0: 0, 1: 0}), poly({}))

    def test_empty_is_allowed(self):
        self.assertEqual(Polynomial({}), poly({}))

    def test_later_change_of_the_input_dict_has_no_effect(self):
        coefficients = {0: Fraction(1, 1)}
        polynomial = Polynomial(coefficients)
        coefficients[0] = Fraction(9, 1)
        coefficients[5] = Fraction(1, 1)
        self.assertEqual(polynomial, poly({0: 1}))


########################### EQUALITY ###########################

class TestEquality(unittest.TestCase):
    """== compares coefficients and never raises on another type."""

    def test_same_coefficients(self):
        self.assertEqual(poly(X_PLUS_1), poly(X_PLUS_1))

    def test_order_of_the_dict_does_not_matter(self):
        self.assertEqual(poly({0: 1, 1: 2}), poly({1: 2, 0: 1}))

    def test_same_value_written_as_different_fractions(self):
        self.assertEqual(poly({1: Fraction(1, 2)}), poly({1: Fraction(2, 4)}))

    def test_different_coefficient(self):
        self.assertNotEqual(poly({0: 1, 1: 2}), poly({0: 1, 1: 3}))

    def test_different_exponent(self):
        self.assertNotEqual(poly({1: 1}), poly({2: 1}))

    def test_other_types_are_not_equal(self):
        self.assertFalse(poly(X) == 1)
        self.assertFalse(poly(X) == {1: 1})
        self.assertFalse(poly(X) == None)  # noqa: E711

    def test_membership_does_not_raise(self):
        self.assertIn(poly(X), [None, 3, poly(X)])


########################### ADDITION ###########################

class TestAddition(unittest.TestCase):
    """+ adds the coefficients of the same exponent."""

    def test_disjoint_exponents(self):
        self.assertEqual(poly({0: 1}) + poly({2: 3}), poly({0: 1, 2: 3}))

    def test_common_exponents_are_summed(self):
        self.assertEqual(poly({0: 1, 1: 2}) + poly({1: 3, 2: 1}),
                         poly({0: 1, 1: 5, 2: 1}))

    def test_fraction_coefficients(self):
        self.assertEqual(poly({1: Fraction(1, 2)}) + poly({1: Fraction(1, 3)}),
                         poly({1: Fraction(5, 6)}))

    def test_cancelling_term_is_dropped(self):
        # (1 + X) + (-X) is 1, with no 0 * X left behind
        self.assertEqual(poly(X_PLUS_1) + poly({1: -1}), poly({0: 1}))

    def test_everything_cancels(self):
        self.assertEqual(poly(X_PLUS_1) + poly({0: -1, 1: -1}), poly({}))

    def test_adding_zero_polynomial_changes_nothing(self):
        self.assertEqual(poly(X_PLUS_1) + poly({}), poly(X_PLUS_1))

    def test_returns_a_polynomial(self):
        self.assertIsInstance(poly(X) + poly(X), Polynomial)

    def test_can_be_chained(self):
        # the reducer adds term after term: 1 + 2X + X^2
        self.assertEqual(poly({0: 1}) + poly({1: 2}) + poly({2: 1}),
                         poly({0: 1, 1: 2, 2: 1}))

    def test_is_commutative(self):
        a, b = poly({0: 1, 1: 2}), poly({1: -5, 3: 4})
        self.assertEqual(a + b, b + a)

    def test_operands_are_unchanged(self):
        a, b = poly(X_PLUS_1), poly({1: 2})
        a + b
        self.assertEqual(a, poly(X_PLUS_1))
        self.assertEqual(b, poly({1: 2}))


########################### NEGATION ###########################

class TestNegation(unittest.TestCase):
    """Unary minus negates every coefficient."""

    def test_every_coefficient_is_negated(self):
        self.assertEqual(-poly({0: 1, 1: -2, 2: 3}),
                         poly({0: -1, 1: 2, 2: -3}))

    def test_zero_polynomial_stays_zero(self):
        self.assertEqual(-poly({}), poly({}))

    def test_double_negation_is_identity(self):
        self.assertEqual(-(-poly(X_PLUS_1)), poly(X_PLUS_1))

    def test_returns_a_polynomial(self):
        self.assertIsInstance(-poly(X), Polynomial)

    def test_original_is_unchanged(self):
        polynomial = poly(X_PLUS_1)
        -polynomial
        self.assertEqual(polynomial, poly(X_PLUS_1))


######################### SUBTRACTION ##########################

class TestSubtraction(unittest.TestCase):
    """- subtracts the coefficients of the same exponent."""

    def test_simple_subtraction(self):
        self.assertEqual(poly({0: 5, 1: 2}) - poly({0: 1, 2: 3}),
                         poly({0: 4, 1: 2, 2: -3}))

    def test_value_minus_itself_is_zero(self):
        polynomial = poly({0: 1, 1: 2, 2: 3})
        self.assertEqual(polynomial - polynomial, poly({}))

    def test_cancelling_term_is_dropped(self):
        self.assertEqual(poly(X_PLUS_1) - poly(X), poly({0: 1}))

    def test_is_not_commutative(self):
        a, b = poly({0: 3}), poly({1: 1})
        self.assertEqual(a - b, -(b - a))
        self.assertNotEqual(a - b, b - a)

    def test_equation_sides(self):
        # the reducer moves everything to the left: left - right = 0
        left = poly({0: 5, 1: 4, 2: Fraction(-93, 10)})
        right = poly({0: 1})
        self.assertEqual(left - right,
                         poly({0: 4, 1: 4, 2: Fraction(-93, 10)}))


######################## MULTIPLICATION ########################

class TestMultiplication(unittest.TestCase):
    """* follows the formula of the subject: exponents are added."""

    def test_by_constant(self):
        self.assertEqual(poly({0: 3}) * poly(X_PLUS_1), poly({0: 3, 1: 3}))

    def test_monomials_add_exponents(self):
        # 2X^2 * 3X^3 is 6X^5
        self.assertEqual(poly({2: 2}) * poly({3: 3}), poly({5: 6}))

    def test_square(self):
        # (X + 1)^2 is X^2 + 2X + 1
        self.assertEqual(poly(X_PLUS_1) * poly(X_PLUS_1),
                         poly({0: 1, 1: 2, 2: 1}))

    def test_middle_terms_cancel(self):
        # (X + 1)(X - 1) is X^2 - 1, with no 0 * X left behind
        self.assertEqual(poly(X_PLUS_1) * poly(X_MINUS_1), poly({0: -1, 2: 1}))

    def test_by_zero_polynomial(self):
        self.assertEqual(poly(X_PLUS_1) * poly({}), poly({}))

    def test_by_one_changes_nothing(self):
        self.assertEqual(poly(X_PLUS_1) * poly({0: 1}), poly(X_PLUS_1))

    def test_fraction_coefficients(self):
        self.assertEqual(poly({1: Fraction(1, 2)}) * poly({1: Fraction(2, 3)}),
                         poly({2: Fraction(1, 3)}))

    def test_is_commutative(self):
        a, b = poly({0: 1, 1: 2}), poly({0: -3, 2: 1})
        self.assertEqual(a * b, b * a)

    def test_returns_a_polynomial(self):
        self.assertIsInstance(poly(X) * poly(X), Polynomial)

    def test_operands_are_unchanged(self):
        a, b = poly(X_PLUS_1), poly(X_MINUS_1)
        a * b
        self.assertEqual(a, poly(X_PLUS_1))
        self.assertEqual(b, poly(X_MINUS_1))


######################## OPERAND TYPES #########################

class TestOperandTypes(unittest.TestCase):
    """An int or a Fraction is a constant polynomial, on either side."""

    def test_equal_to_constant(self):
        self.assertTrue(poly({0: 3}) == 3)
        self.assertTrue(poly({0: Fraction(1, 2)}) == Fraction(1, 2))

    def test_zero_polynomial_equals_zero(self):
        self.assertTrue(poly({}) == 0)

    def test_int_on_either_side_of_plus(self):
        self.assertEqual(poly(X) + 1, poly(X_PLUS_1))
        self.assertEqual(1 + poly(X), poly(X_PLUS_1))

    def test_int_on_either_side_of_minus(self):
        self.assertEqual(poly(X) - 1, poly(X_MINUS_1))
        # self is the right operand: 1 - X, not X - 1
        self.assertEqual(1 - poly(X), poly({0: 1, 1: -1}))

    def test_int_on_either_side_of_times(self):
        self.assertEqual(poly(X_PLUS_1) * 2, poly({0: 2, 1: 2}))
        self.assertEqual(2 * poly(X_PLUS_1), poly({0: 2, 1: 2}))

    def test_fraction_on_either_side(self):
        half = Fraction(1, 2)
        self.assertEqual(poly({1: 2}) * half, poly(X))
        self.assertEqual(half * poly({1: 2}), poly(X))
        self.assertEqual(half - poly(X), poly({0: half, 1: -1}))

    def test_unsupported_types_raise_type_error(self):
        for operand in ("a", 0.5, {1: 1}):
            with self.subTest(operand=operand):
                with self.assertRaises(TypeError):
                    poly(X) + operand
                with self.assertRaises(TypeError):
                    operand - poly(X)
                with self.assertRaises(TypeError):
                    poly(X) * operand


############################ DEGREE ############################

class TestDegree(unittest.TestCase):
    """degree() is the highest exponent with a non-zero coefficient."""

    def test_subject_degree_2(self):
        # reduced form of the first example of the subject
        reduced = poly({0: 4, 1: 4, 2: Fraction(-93, 10)})
        self.assertEqual(reduced.degree(), 2)

    def test_degree_1(self):
        self.assertEqual(poly({0: 1, 1: 4}).degree(), 1)

    def test_degree_3_with_a_zero_term_in_the_input(self):
        # "+ 0 * X^2" is written by the user but does not count
        self.assertEqual(poly({0: 5, 1: -6, 2: 0, 3: 1}).degree(), 3)

    def test_constant_has_degree_0(self):
        self.assertEqual(poly({0: -5}).degree(), 0)

    def test_zero_polynomial_has_degree_0(self):
        # 6 = 6 reduces to nothing; the subject writes it "0 * X^0"
        self.assertEqual(poly({}).degree(), 0)

    def test_order_of_the_dict_does_not_matter(self):
        self.assertEqual(poly({3: 1, 0: 2, 1: 5}).degree(), 3)

    def test_gaps_between_exponents(self):
        self.assertEqual(poly({0: 1, 5: 2}).degree(), 5)

    def test_highest_term_cancelled_by_addition(self):
        # X^2 - X^2 + X has degree 1, not 2
        result = poly({2: 1, 1: 1}) + poly({2: -1})
        self.assertEqual(result.degree(), 1)

    def test_highest_term_cancelled_by_subtraction(self):
        # left - right of "5 + 4X + X^2 = X^2", the free form example
        left = poly({0: 5, 1: 4, 2: 1})
        right = poly({2: 1})
        self.assertEqual((left - right).degree(), 1)

    def test_everything_cancelled(self):
        polynomial = poly({0: 3, 2: 1})
        self.assertEqual((polynomial - polynomial).degree(), 0)

    def test_product_adds_degrees(self):
        self.assertEqual((poly({0: 1, 2: 1}) * poly({0: 1, 3: 1})).degree(),
                         5)


if __name__ == "__main__":
    unittest.main()
