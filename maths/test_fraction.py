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


if __name__ == "__main__":
    unittest.main()
