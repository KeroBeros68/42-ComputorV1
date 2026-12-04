"""Unit tests of Fraction: python3 -m unittest from the project root."""


###############################################################################
#                                   IMPORTS                                   #
###############################################################################

import unittest
from maths.fraction import Fraction


###############################################################################
#                                   HELPERS                                   #
###############################################################################

class FractionTestCase(unittest.TestCase):
    """Base class giving a one-line check of a fraction's two terms."""

    def assertFraction(self, fraction: Fraction,
                       numerator: int, denominator: int):
        """
        Checks both terms of a fraction, and that they are exact ints.

        @param fraction     the fraction to check
        @param numerator    the expected numerator
        @param denominator  the expected denominator
        """
        self.assertEqual((fraction.numerator, fraction.denominator),
                         (numerator, denominator))
        self.assertIs(type(fraction.numerator), int)
        self.assertIs(type(fraction.denominator), int)


###############################################################################
#                                    TESTS                                    #
###############################################################################

######################### CONSTRUCTOR ##########################

class TestConstructor(FractionTestCase):
    """Fraction(num, denom) stores the terms of an irreducible fraction."""

    def test_already_irreducible(self):
        self.assertFraction(Fraction(3, 4), 3, 4)

    def test_integer(self):
        self.assertFraction(Fraction(7, 1), 7, 1)

    def test_zero_denominator_is_refused(self):
        with self.assertRaises(ZeroDivisionError) as ctx:
            Fraction(1, 0)
        # the error must be raised on purpose, not by an accident
        # such as "integer modulo by zero" inside the gcd
        self.assertIn("denominator", str(ctx.exception))


######################## NORMALIZATION #########################

class TestNormalization(FractionTestCase):
    """The constructor simplifies and puts the sign on the numerator."""

    def test_simplified_by_gcd(self):
        self.assertFraction(Fraction(5, 10), 1, 2)

    def test_negative_denominator_moves_sign_up(self):
        self.assertFraction(Fraction(3, -4), -3, 4)

    def test_two_negatives_give_positive(self):
        self.assertFraction(Fraction(-3, -4), 3, 4)

    def test_negative_numerator_simplified(self):
        self.assertFraction(Fraction(-6, 4), -3, 2)

    def test_negative_denominator_simplified(self):
        # gcd(4, -6) must not be negative, or the signs flip
        self.assertFraction(Fraction(4, -6), -2, 3)

    def test_zero_becomes_zero_over_one(self):
        self.assertFraction(Fraction(0, 5), 0, 1)

    def test_negative_zero_is_zero(self):
        self.assertFraction(Fraction(0, -5), 0, 1)

    def test_large_values_stay_exact(self):
        # the division by the gcd must stay in integers: a float
        # division loses precision above 2**53
        self.assertFraction(Fraction(10**20 + 2, 2), 5 * 10**19 + 1, 1)


######################### FROM STRING ##########################

class TestFromString(FractionTestCase):
    """Fraction.from_string() reads the exact value of a decimal text."""

    def test_one_decimal(self):
        self.assertFraction(Fraction.from_string("9.7"), 97, 10)

    def test_simplified(self):
        self.assertFraction(Fraction.from_string("0.25"), 1, 4)

    def test_value_that_floats_cannot_represent(self):
        # float("0.29") * 100 is 28.999999999999996
        self.assertFraction(Fraction.from_string("0.29"), 29, 100)

    def test_integer(self):
        self.assertFraction(Fraction.from_string("42"), 42, 1)

    def test_no_digit_after_dot(self):
        self.assertFraction(Fraction.from_string("4."), 4, 1)

    def test_no_digit_before_dot(self):
        self.assertFraction(Fraction.from_string(".5"), 1, 2)

    def test_leading_zeros(self):
        self.assertFraction(Fraction.from_string("007"), 7, 1)

    def test_zero(self):
        self.assertFraction(Fraction.from_string("0.000"), 0, 1)

    def test_subject_coefficient(self):
        self.assertFraction(Fraction.from_string("9.3"), 93, 10)


########################### EQUALITY ###########################

class TestEquality(FractionTestCase):
    """== compares values, also against an int, and never raises."""

    def test_same_terms(self):
        self.assertTrue(Fraction(1, 2) == Fraction(1, 2))

    def test_same_value_different_terms(self):
        self.assertTrue(Fraction(1, 2) == Fraction(2, 4))

    def test_different_values(self):
        self.assertFalse(Fraction(1, 2) == Fraction(1, 3))

    def test_not_equal_operator(self):
        # Python derives != from __eq__
        self.assertTrue(Fraction(1, 2) != Fraction(1, 3))
        self.assertFalse(Fraction(1, 2) != Fraction(2, 4))

    def test_opposite_values_differ(self):
        self.assertNotEqual(Fraction(1, 2), Fraction(-1, 2))

    def test_equal_to_int(self):
        self.assertTrue(Fraction(4, 2) == 2)

    def test_zero_equal_to_int_zero(self):
        # lets the polynomial write "coefficient == 0"
        self.assertTrue(Fraction(0, 5) == 0)

    def test_int_on_the_left(self):
        # int.__eq__ returns NotImplemented, then Python tries Fraction
        self.assertTrue(0 == Fraction(0, 5))
        self.assertTrue(2 == Fraction(4, 2))

    def test_not_equal_to_int(self):
        self.assertFalse(Fraction(1, 2) == 0)

    def test_other_types_are_not_equal(self):
        self.assertFalse(Fraction(1, 2) == "1/2")
        self.assertFalse(Fraction(1, 2) == None)  # noqa: E711

    def test_membership_does_not_raise(self):
        # "in" compares with every element, whatever its type
        self.assertIn(Fraction(1, 2), [None, "x", 3, Fraction(2, 4)])
        self.assertNotIn(Fraction(1, 2), [None, "x", 3])


########################### NEGATION ###########################

class TestNegation(FractionTestCase):
    """Unary minus gives the opposite, still normalized."""

    def test_positive_becomes_negative(self):
        self.assertFraction(-Fraction(1, 2), -1, 2)

    def test_negative_becomes_positive(self):
        self.assertFraction(-Fraction(-3, 4), 3, 4)

    def test_zero_stays_zero(self):
        self.assertFraction(-Fraction(0, 1), 0, 1)

    def test_double_negation_is_identity(self):
        self.assertEqual(-(-Fraction(2, 3)), Fraction(2, 3))

    def test_original_is_unchanged(self):
        fraction = Fraction(1, 2)
        -fraction
        self.assertFraction(fraction, 1, 2)

    def test_returns_a_fraction(self):
        self.assertIsInstance(-Fraction(1, 2), Fraction)


########################### ADDITION ###########################

class TestAddition(FractionTestCase):
    """+ between fractions, and with an int on either side."""

    def test_different_denominators(self):
        self.assertFraction(Fraction(1, 2) + Fraction(1, 3), 5, 6)

    def test_result_is_simplified(self):
        self.assertFraction(Fraction(1, 6) + Fraction(1, 3), 1, 2)

    def test_result_is_an_integer(self):
        self.assertFraction(Fraction(1, 2) + Fraction(1, 2), 1, 1)

    def test_opposites_cancel_to_zero(self):
        self.assertFraction(Fraction(1, 2) + Fraction(-1, 2), 0, 1)

    def test_negative_operands(self):
        self.assertFraction(Fraction(-1, 2) + Fraction(-1, 3), -5, 6)

    def test_adding_zero_changes_nothing(self):
        self.assertFraction(Fraction(2, 3) + Fraction(0, 1), 2, 3)

    def test_is_commutative(self):
        a, b = Fraction(2, 7), Fraction(-3, 5)
        self.assertEqual(a + b, b + a)

    def test_int_on_the_right(self):
        self.assertFraction(Fraction(1, 2) + 1, 3, 2)

    def test_int_on_the_left(self):
        # int.__add__ returns NotImplemented, then Fraction.__radd__ runs
        self.assertFraction(1 + Fraction(1, 2), 3, 2)

    def test_operands_are_unchanged(self):
        a, b = Fraction(1, 2), Fraction(1, 3)
        a + b
        self.assertFraction(a, 1, 2)
        self.assertFraction(b, 1, 3)

    def test_unsupported_type_raises_type_error(self):
        # NotImplemented on both sides: Python raises TypeError itself
        with self.assertRaises(TypeError):
            Fraction(1, 2) + "a"
        with self.assertRaises(TypeError):
            "a" + Fraction(1, 2)

    def test_float_is_not_supported(self):
        # mixing in a float would break exactness
        with self.assertRaises(TypeError):
            Fraction(1, 2) + 0.5


######################### SUBTRACTION ##########################

class TestSubtraction(FractionTestCase):
    """- between fractions, and with an int on either side."""

    def test_positive_result(self):
        self.assertFraction(Fraction(1, 2) - Fraction(1, 3), 1, 6)

    def test_negative_result(self):
        self.assertFraction(Fraction(1, 3) - Fraction(1, 2), -1, 6)

    def test_value_minus_itself_is_zero(self):
        fraction = Fraction(3, 7)
        self.assertFraction(fraction - fraction, 0, 1)

    def test_subtracting_a_negative(self):
        self.assertFraction(Fraction(1, 2) - Fraction(-1, 2), 1, 1)

    def test_is_not_commutative(self):
        a, b = Fraction(1, 2), Fraction(1, 3)
        self.assertEqual(a - b, -(b - a))
        self.assertNotEqual(a - b, b - a)

    def test_int_on_the_right(self):
        self.assertFraction(Fraction(1, 2) - 1, -1, 2)

    def test_int_on_the_left(self):
        # Fraction.__rsub__ must compute other - self, not self - other
        self.assertFraction(1 - Fraction(1, 2), 1, 2)

    def test_zero_minus_fraction(self):
        self.assertFraction(0 - Fraction(1, 2), -1, 2)

    def test_operands_are_unchanged(self):
        a, b = Fraction(1, 2), Fraction(1, 3)
        a - b
        self.assertFraction(a, 1, 2)
        self.assertFraction(b, 1, 3)

    def test_unsupported_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            Fraction(1, 2) - "a"
        with self.assertRaises(TypeError):
            "a" - Fraction(1, 2)


######################## MULTIPLICATION ########################

class TestMultiplication(FractionTestCase):
    """* between fractions, and with an int on either side."""

    def test_simple_product(self):
        self.assertFraction(Fraction(1, 2) * Fraction(1, 3), 1, 6)

    def test_result_is_simplified(self):
        self.assertFraction(Fraction(2, 3) * Fraction(3, 4), 1, 2)

    def test_result_is_an_integer(self):
        self.assertFraction(Fraction(3, 2) * Fraction(4, 3), 2, 1)

    def test_one_negative_operand(self):
        self.assertFraction(Fraction(-1, 2) * Fraction(1, 3), -1, 6)

    def test_two_negative_operands(self):
        self.assertFraction(Fraction(-1, 2) * Fraction(-1, 3), 1, 6)

    def test_by_zero_gives_zero(self):
        self.assertFraction(Fraction(5, 7) * Fraction(0, 1), 0, 1)

    def test_by_one_changes_nothing(self):
        self.assertFraction(Fraction(5, 7) * Fraction(1, 1), 5, 7)

    def test_by_inverse_gives_one(self):
        self.assertFraction(Fraction(5, 7) * Fraction(7, 5), 1, 1)

    def test_is_commutative(self):
        a, b = Fraction(2, 7), Fraction(-3, 5)
        self.assertEqual(a * b, b * a)

    def test_int_on_the_right(self):
        self.assertFraction(Fraction(1, 2) * 3, 3, 2)

    def test_int_on_the_left(self):
        # the discriminant b*b - 4*a*c has its int on the left
        self.assertFraction(3 * Fraction(1, 2), 3, 2)

    def test_int_zero_on_either_side(self):
        self.assertFraction(Fraction(1, 2) * 0, 0, 1)
        self.assertFraction(0 * Fraction(1, 2), 0, 1)

    def test_operands_are_unchanged(self):
        a, b = Fraction(1, 2), Fraction(2, 3)
        a * b
        self.assertFraction(a, 1, 2)
        self.assertFraction(b, 2, 3)

    def test_unsupported_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            Fraction(1, 2) * "a"
        with self.assertRaises(TypeError):
            "a" * Fraction(1, 2)
        with self.assertRaises(TypeError):
            Fraction(1, 2) * 0.5


########################### DIVISION ###########################

class TestDivision(FractionTestCase):
    """/ between fractions, with an int on either side, and by zero."""

    def assertDivisionByZero(self, operation):
        """
        Checks that a division by zero raises a ZeroDivisionError whose
        message describes the division, not an internal x/0 fraction.

        @param operation  a function that performs the division
        """
        with self.assertRaises(ZeroDivisionError) as ctx:
            operation()
        self.assertIn("division by zero", str(ctx.exception).lower())

    def test_simple_quotient(self):
        self.assertFraction(Fraction(1, 2) / Fraction(1, 3), 3, 2)

    def test_result_is_simplified(self):
        self.assertFraction(Fraction(1, 2) / Fraction(1, 4), 2, 1)

    def test_by_itself_gives_one(self):
        fraction = Fraction(3, 7)
        self.assertFraction(fraction / fraction, 1, 1)

    def test_by_one_changes_nothing(self):
        self.assertFraction(Fraction(5, 7) / Fraction(1, 1), 5, 7)

    def test_by_negative_keeps_denominator_positive(self):
        # 1/2 / -1/4 is computed as (1*4) / (2*-1): the constructor
        # must move the sign up
        self.assertFraction(Fraction(1, 2) / Fraction(-1, 4), -2, 1)

    def test_two_negative_operands(self):
        self.assertFraction(Fraction(-1, 2) / Fraction(-1, 4), 2, 1)

    def test_zero_divided_gives_zero(self):
        self.assertFraction(Fraction(0, 1) / Fraction(3, 4), 0, 1)

    def test_is_not_commutative(self):
        a, b = Fraction(1, 2), Fraction(1, 3)
        self.assertNotEqual(a / b, b / a)
        self.assertEqual((a / b) * (b / a), Fraction(1, 1))

    def test_int_on_the_right(self):
        self.assertFraction(Fraction(1, 2) / 2, 1, 4)

    def test_int_on_the_left(self):
        # Fraction.__rtruediv__ must compute other / self
        self.assertFraction(1 / Fraction(1, 2), 2, 1)
        self.assertFraction(3 / Fraction(3, 4), 4, 1)

    def test_by_zero_fraction(self):
        self.assertDivisionByZero(lambda: Fraction(1, 2) / Fraction(0, 1))

    def test_by_int_zero(self):
        self.assertDivisionByZero(lambda: Fraction(1, 2) / 0)

    def test_int_by_zero_fraction(self):
        self.assertDivisionByZero(lambda: 1 / Fraction(0, 1))

    def test_operands_are_unchanged(self):
        a, b = Fraction(1, 2), Fraction(2, 3)
        a / b
        self.assertFraction(a, 1, 2)
        self.assertFraction(b, 2, 3)

    def test_unsupported_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            Fraction(1, 2) / "a"
        with self.assertRaises(TypeError):
            "a" / Fraction(1, 2)
        with self.assertRaises(TypeError):
            Fraction(1, 2) / 0.5

    def test_float_on_the_left_is_refused(self):
        # __rtruediv__ once built Fraction(0.5, 1): a fraction of floats
        with self.assertRaises(TypeError):
            0.5 / Fraction(1, 2)


########################## CONVERSION ##########################


class TestConversion(unittest.TestCase):
    """float() gives the decimal value, the only lossy step."""

    def test_integer(self):
        self.assertEqual(float(Fraction(4, 2)), 2.0)

    def test_decimal(self):
        self.assertEqual(float(Fraction(1, 4)), 0.25)

    def test_negative(self):
        self.assertEqual(float(Fraction(-93, 10)), -9.3)

    def test_zero(self):
        self.assertEqual(float(Fraction(0, 1)), 0.0)

    def test_returns_a_float(self):
        self.assertIs(type(float(Fraction(1, 3))), float)


if __name__ == "__main__":
    unittest.main()
