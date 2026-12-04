"""Unit tests of the solver: python3 -m unittest from the project root."""


###############################################################################
#                                   IMPORTS                                   #
###############################################################################

import unittest
from lexer import tokenize
from maths.fraction import Fraction
from parsing import parse
from reducer import reduce
from solver import (
    ComplexRoot,
    SolutionKind,
    SolverResult,
    compute_discriminant,
    solve,
)


###############################################################################
#                                   HELPERS                                   #
###############################################################################


def solved(source: str) -> SolverResult:
    """
    Runs the four stages, as computor does.

    @param source  the equation as a string
    @return        the solver's result
    """
    return solve(reduce(parse(tokenize(source))))


def F(numerator: int, denominator: int = 1) -> Fraction:
    """Short name for a Fraction, to keep the expected values readable."""
    return Fraction(numerator, denominator)


class SolverTestCase(unittest.TestCase):
    """Base class with a check for float roots."""

    def assertFloatClose(self, value, expected: float):
        """
        Checks that a root is a float, close to the expected value at
        the precision the subject prints (6 significant digits).

        @param value     the computed root
        @param expected  the expected value
        """
        self.assertIsInstance(value, float)
        difference = value - expected
        if difference < 0:
            difference = -difference
        self.assertLess(difference, 1e-6, f"{value} != {expected}")


###############################################################################
#                                    TESTS                                    #
###############################################################################

######################### DISCRIMINANT #########################


class TestDiscriminant(SolverTestCase):
    """compute_discriminant(a, b, c) is b^2 - 4ac."""

    def test_positive(self):
        self.assertEqual(compute_discriminant(F(1), F(-5), F(6)), F(1))

    def test_zero(self):
        self.assertEqual(compute_discriminant(F(1), F(-2), F(1)), F(0))

    def test_negative(self):
        self.assertEqual(compute_discriminant(F(5), F(2), F(1)), F(-16))

    def test_a_and_c_are_not_swapped(self):
        # b^2 - 4ac is symmetric in a and c: this checks b is the middle
        self.assertEqual(compute_discriminant(F(1), F(3), F(2)), F(1))

    def test_fractions_stay_exact(self):
        self.assertEqual(
            compute_discriminant(F(-93, 10), F(4), F(4)), F(824, 5))


########################### DEGREE 0 ###########################


class TestDegreeZero(SolverTestCase):
    """A constant equation: every real, or none."""

    def test_zero_polynomial_is_all_reals(self):
        result = solved("X + 1 = X + 1")
        self.assertEqual(result.kind, SolutionKind.ALL_REALS)
        self.assertEqual(result.degree, 0)
        self.assertEqual(result.solutions, [])

    def test_non_zero_constant_has_no_solution(self):
        result = solved("3 = 0")
        self.assertEqual(result.kind, SolutionKind.NO_SOLUTION)
        self.assertEqual(result.degree, 0)
        self.assertEqual(result.solutions, [])

    def test_no_discriminant(self):
        self.assertIsNone(solved("3 = 0").discriminant)


########################### DEGREE 1 ###########################


class TestDegreeOne(SolverTestCase):
    """bX + c = 0 has the single root -c / b, always exact."""

    def test_integer_root(self):
        result = solved("2X - 6 = 0")
        self.assertEqual(result.kind, SolutionKind.ONE_SOLUTION)
        self.assertEqual(result.solutions, [F(3)])

    def test_fraction_root(self):
        self.assertEqual(solved("3X + 1 = 0").solutions, [F(-1, 3)])

    def test_root_is_exact(self):
        self.assertIsInstance(solved("3X + 1 = 0").solutions[0], Fraction)

    def test_no_constant(self):
        self.assertEqual(solved("4X = 0").solutions, [F(0)])

    def test_degree_and_no_discriminant(self):
        result = solved("2X - 6 = 0")
        self.assertEqual(result.degree, 1)
        self.assertIsNone(result.discriminant)


######################## TWO REAL ROOTS ########################


class TestTwoRealRoots(SolverTestCase):
    """delta > 0: exact roots if delta is a perfect square."""

    def test_integer_roots(self):
        result = solved("X^2 - 5X + 6 = 0")
        self.assertEqual(result.kind, SolutionKind.TWO_REAL)
        self.assertEqual(result.discriminant, F(1))
        self.assertEqual(sorted(result.solutions, key=float), [F(2), F(3)])

    def test_a_is_not_one(self):
        # a wrong "/ 2 * a" gives the right answer only when a = 1
        self.assertEqual(sorted(solved("2X^2 - 8 = 0").solutions, key=float),
                         [F(-2), F(2)])

    def test_negative_a(self):
        self.assertEqual(sorted(solved("-X^2 + 4 = 0").solutions, key=float),
                         [F(-2), F(2)])

    def test_fraction_roots(self):
        # 4X^2 - 1: roots -1/2 and 1/2
        self.assertEqual(sorted(solved("4X^2 - 1 = 0").solutions, key=float),
                         [F(-1, 2), F(1, 2)])

    def test_perfect_square_roots_are_exact(self):
        for root in solved("X^2 - 5X + 6 = 0").solutions:
            self.assertIsInstance(root, Fraction)

    def test_irrational_roots_are_floats(self):
        # X^2 - 2: roots -1.414213... and 1.414213...
        roots = sorted(solved("X^2 - 2 = 0").solutions)
        self.assertFloatClose(roots[0], -1.414214)
        self.assertFloatClose(roots[1], 1.414214)


####################### ONE DOUBLE ROOT ########################


class TestOneDoubleRoot(SolverTestCase):
    """delta = 0: the single root -b / 2a."""

    def test_integer_root(self):
        result = solved("X^2 - 2X + 1 = 0")
        self.assertEqual(result.kind, SolutionKind.ONE_SOLUTION)
        self.assertEqual(result.discriminant, F(0))
        self.assertEqual(result.solutions, [F(1)])

    def test_fraction_root(self):
        self.assertEqual(solved("4X^2 - 4X + 1 = 0").solutions, [F(1, 2)])

    def test_degree_is_two(self):
        self.assertEqual(solved("X^2 - 2X + 1 = 0").degree, 2)


###################### TWO COMPLEX ROOTS #######################


class TestTwoComplexRoots(SolverTestCase):
    """delta < 0: conjugate roots -b/2a +- sqrt(-delta)/2a * i."""

    def test_roots_are_complex(self):
        result = solved("X^2 + 4 = 0")
        self.assertEqual(result.kind, SolutionKind.TWO_COMPLEX)
        self.assertEqual(result.discriminant, F(-16))
        for root in result.solutions:
            self.assertIsInstance(root, ComplexRoot)

    def test_roots_are_conjugate(self):
        first, second = solved("X^2 + 4 = 0").solutions
        self.assertEqual(first.real, second.real)
        self.assertEqual(first.imaginary, -second.imaginary)

    def test_pure_imaginary(self):
        self.assertEqual(solved("X^2 + 4 = 0").solutions,
                         [ComplexRoot(F(0), F(2)), ComplexRoot(F(0), F(-2))])

    def test_negative_a(self):
        # a list, not a set: a Fraction defines __eq__, so it has no hash
        imaginary_parts = sorted(
            (root.imaginary for root in solved("-X^2 - 4 = 0").solutions),
            key=float)
        self.assertEqual(imaginary_parts, [F(-2), F(2)])

    def test_real_part_exact_imaginary_part_float(self):
        # X^2 + X + 1: -1/2 +- (sqrt(3)/2) i
        first, second = solved("X^2 + X + 1 = 0").solutions
        self.assertEqual(first.real, F(-1, 2))
        self.assertIsInstance(first.real, Fraction)
        self.assertFloatClose(first.imaginary, 0.866025)
        self.assertFloatClose(second.imaginary, -0.866025)


####################### DEGREE TOO HIGH ########################


class TestDegreeTooHigh(SolverTestCase):
    """Degree > 2 is a normal answer, not an error."""

    def test_degree_three(self):
        result = solved("X^3 = 0")
        self.assertEqual(result.kind, SolutionKind.DEGREE_TOO_HIGH)
        self.assertEqual(result.degree, 3)
        self.assertEqual(result.solutions, [])

    def test_degree_is_kept(self):
        self.assertEqual(solved("X^7 + X = 0").degree, 7)

    def test_cancelled_high_term_is_solved(self):
        # X^3 - X^3 + X = 0 is degree 1, so it is solved
        result = solved("X^3 + X = X^3")
        self.assertEqual(result.kind, SolutionKind.ONE_SOLUTION)
        self.assertEqual(result.solutions, [F(0)])


####################### SUBJECT EXAMPLES #######################


class TestSubjectExamples(SolverTestCase):
    """The six examples of the subject, and its free form example."""

    def test_degree_2_positive_discriminant(self):
        result = solved("5 * X^0 + 4 * X^1 - 9.3 * X^2 = 1 * X^0")
        self.assertEqual(result.kind, SolutionKind.TWO_REAL)
        self.assertEqual(result.degree, 2)
        roots = sorted(result.solutions)
        self.assertFloatClose(roots[0], -0.475131)
        self.assertFloatClose(roots[1], 0.905239)

    def test_degree_1(self):
        result = solved("5 * X^0 + 4 * X^1 = 4 * X^0")
        self.assertEqual(result.kind, SolutionKind.ONE_SOLUTION)
        self.assertEqual(result.solutions, [F(-1, 4)])

    def test_degree_3(self):
        result = solved("8 * X^0 - 6 * X^1 + 0 * X^2 - 5.6 * X^3 = 3 * X^0")
        self.assertEqual(result.kind, SolutionKind.DEGREE_TOO_HIGH)
        self.assertEqual(result.degree, 3)

    def test_any_real_number(self):
        self.assertEqual(solved("6 * X^0 = 6 * X^0").kind,
                         SolutionKind.ALL_REALS)

    def test_no_solution(self):
        self.assertEqual(solved("10 * X^0 = 15 * X^0").kind,
                         SolutionKind.NO_SOLUTION)

    def test_negative_discriminant(self):
        # the subject prints -1/5 + 2i/5 and -1/5 - 2i/5
        result = solved("1 * X^0 + 2 * X^1 + 5 * X^2 = 0")
        self.assertEqual(result.kind, SolutionKind.TWO_COMPLEX)
        self.assertEqual(result.solutions,
                         [ComplexRoot(F(-1, 5), F(2, 5)),
                          ComplexRoot(F(-1, 5), F(-2, 5))])

    def test_free_form(self):
        # 5 + 4X + X^2 = X^2 reduces to 5 + 4X: degree 1, root -1.25
        result = solved("5 + 4 * X + X^2= X^2")
        self.assertEqual(result.degree, 1)
        self.assertEqual(result.solutions, [F(-5, 4)])


if __name__ == "__main__":
    unittest.main()
