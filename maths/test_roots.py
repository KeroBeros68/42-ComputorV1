"""Unit tests of isqrt and sqrt: python3 -m unittest from the project root."""


###############################################################################
#                                   IMPORTS                                   #
###############################################################################

import unittest
from maths.fraction import Fraction
from maths.roots import isqrt, sqrt, fraction_sqrt


###############################################################################
#                                   HELPERS                                   #
###############################################################################


def relative_error(value: float, expected: float) -> float:
    """
    Gives how far a value is from the expected one, compared to its
    size: an error of 1e-6 is huge for 1e-10 but tiny for 1e10.

    @param value     the computed value
    @param expected  the exact value, not zero
    @return          |value - expected| / |expected|
    """
    difference = value - expected
    if difference < 0:
        difference = -difference
    size = expected if expected > 0 else -expected
    return difference / size


###############################################################################
#                                    TESTS                                    #
###############################################################################

##################### INTEGER SQUARE ROOT ######################


class TestIsqrt(unittest.TestCase):
    """isqrt(n) is the largest r with r * r <= n."""

    def test_zero_and_one(self):
        self.assertEqual(isqrt(0), 0)
        self.assertEqual(isqrt(1), 1)

    def test_perfect_squares(self):
        for root in (2, 3, 4, 10, 12):
            with self.subTest(n=root * root):
                self.assertEqual(isqrt(root * root), root)

    def test_rounds_down(self):
        self.assertEqual(isqrt(2), 1)
        self.assertEqual(isqrt(10), 3)

    def test_just_below_a_square_does_not_loop(self):
        # k^2 - 1 makes Heron bounce between k - 1 and k
        for n in (3, 8, 15, 24, 99):
            with self.subTest(n=n):
                root = isqrt(n)
                self.assertTrue(root * root <= n < (root + 1) ** 2)

    def test_definition_holds_for_many_values(self):
        for n in range(10000):
            root = isqrt(n)
            self.assertTrue(root * root <= n < (root + 1) * (root + 1),
                            f"isqrt({n}) gave {root}")

    def test_huge_perfect_square_stays_exact(self):
        # far beyond what a float can hold exactly
        root = 10**30 + 7
        self.assertEqual(isqrt(root * root), root)
        self.assertEqual(isqrt(root * root - 1), root - 1)

    def test_detects_perfect_squares(self):
        # the use made by the solver: 16 is a square, 824 is not
        self.assertEqual(isqrt(16) ** 2, 16)
        self.assertNotEqual(isqrt(824) ** 2, 824)

    def test_returns_an_int(self):
        self.assertIs(type(isqrt(50)), int)

    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            isqrt(-4)


######################### SQUARE ROOT ##########################


class TestSqrt(unittest.TestCase):
    """sqrt(s) is the float square root, to the last digit or so."""

    def assertCloseTo(self, value: float, expected: float):
        """
        Checks a float result up to the precision of floats.

        @param value     the computed value
        @param expected  the exact value, not zero
        """
        self.assertLess(relative_error(value, expected), 1e-12,
                        f"{value} is not close to {expected}")

    def test_zero(self):
        self.assertEqual(sqrt(0), 0.0)

    def test_perfect_squares_are_exact(self):
        self.assertEqual(sqrt(1), 1.0)
        self.assertEqual(sqrt(4), 2.0)
        self.assertEqual(sqrt(16), 4.0)

    def test_value_below_one(self):
        self.assertEqual(sqrt(0.25), 0.5)

    def test_square_root_of_two(self):
        self.assertCloseTo(sqrt(2), 1.4142135623730951)

    def test_subject_discriminant(self):
        # first example of the subject: delta = 164.8
        self.assertCloseTo(sqrt(164.8), 12.837445228704970)

    def test_very_small_value(self):
        # an absolute tolerance would stop at 0 here
        self.assertCloseTo(sqrt(1e-10), 1e-5)

    def test_very_large_value(self):
        self.assertCloseTo(sqrt(1e300), 1e150)

    def test_square_of_the_result_gives_back_the_value(self):
        for s in (0.001, 0.5, 2, 3, 7, 10, 123.456, 1e6, 98765.4321):
            with self.subTest(s=s):
                root = sqrt(s)
                self.assertCloseTo(root * root, s)

    def test_never_loops(self):
        # stopping when a step does not go down always ends
        for i in range(1, 5000):
            sqrt(i / 7)

    def test_returns_a_float(self):
        self.assertIs(type(sqrt(1)), float)
        self.assertIs(type(sqrt(9)), float)

    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            sqrt(-1)


##################### FRACTION SQUARE ROOT #####################


class TestFractionSqrt(unittest.TestCase):
    """Exact Fraction when the root is rational, float otherwise."""

    def test_perfect_square_integer(self):
        root = fraction_sqrt(Fraction(16, 1))
        self.assertIsInstance(root, Fraction)
        self.assertEqual(root, Fraction(4, 1))

    def test_both_terms_must_be_perfect_squares(self):
        # 16/9 is not an integer, but its root 4/3 is exact
        root = fraction_sqrt(Fraction(16, 9))
        self.assertIsInstance(root, Fraction)
        self.assertEqual(root, Fraction(4, 3))

    def test_square_below_one(self):
        self.assertEqual(fraction_sqrt(Fraction(1, 4)), Fraction(1, 2))

    def test_zero(self):
        root = fraction_sqrt(Fraction(0, 1))
        self.assertIsInstance(root, Fraction)
        self.assertEqual(root, Fraction(0, 1))

    def test_subject_complex_example(self):
        # 1 + 2X + 5X^2: delta = -16, so the root of 16 is exact,
        # which gives the subject's -1/5 + 2i/5
        self.assertEqual(fraction_sqrt(Fraction(16, 1)), Fraction(4, 1))

    def test_non_square_numerator_gives_a_float(self):
        root = fraction_sqrt(Fraction(2, 1))
        self.assertIsInstance(root, float)
        self.assertLess(relative_error(root, 1.4142135623730951), 1e-12)

    def test_non_square_denominator_gives_a_float(self):
        # 4 is a square but 3 is not: the root of 4/3 is irrational
        self.assertIsInstance(fraction_sqrt(Fraction(4, 3)), float)

    def test_subject_real_example(self):
        # 5 + 4X - 9.3X^2 = 1: delta = 824/5 has no exact root
        root = fraction_sqrt(Fraction(824, 5))
        self.assertIsInstance(root, float)
        self.assertLess(relative_error(root, 12.837445228704970), 1e-12)

    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            fraction_sqrt(Fraction(-16, 1))


if __name__ == "__main__":
    unittest.main()
