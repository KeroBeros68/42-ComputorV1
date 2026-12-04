"""Solver: fourth stage of computor, finds the roots of the polynomial."""


###############################################################################
#                                   IMPORTS                                   #
###############################################################################

from dataclasses import dataclass
from enum import Enum, auto

from maths.fraction import Fraction
from maths.polynomial import Polynomial
from maths.roots import fraction_sqrt


###############################################################################
#                                   RESULTS                                   #
###############################################################################


class SolutionKind(Enum):
    """
    Which of the subject's cases an equation falls into. The display
    stage picks its message from it.
    """

    ALL_REALS = auto()  # 6 = 6: every real number is a solution
    NO_SOLUTION = auto()  # 10 = 15: a non-zero constant equals 0
    ONE_SOLUTION = auto()  # degree 1, or degree 2 with delta = 0
    TWO_REAL = auto()  # degree 2, delta > 0
    TWO_COMPLEX = auto()  # degree 2, delta < 0
    DEGREE_TOO_HIGH = auto()  # degree > 2: the subject does not solve it


@dataclass
class ComplexRoot:
    """
    A complex root: real + imaginary * i. The real part is always an
    exact Fraction; the imaginary part is a float when the square root
    of the discriminant is not rational.

    @param real       the real part
    @param imaginary  the imaginary part, never zero
    """

    real: Fraction
    imaginary: Fraction | float


@dataclass
class SolverResult:
    """
    Everything the display stage needs to print the answer.

    @param kind          which case of the subject it is
    @param degree        the degree of the reduced polynomial
    @param discriminant  b^2 - 4ac for degree 2, None otherwise
    @param solutions     the roots: Fraction (exact) or float for real
                         roots, ComplexRoot for complex ones
    """

    kind: SolutionKind
    degree: int
    discriminant: Fraction | None
    solutions: list[Fraction | float | ComplexRoot]


###############################################################################
#                                   SOLVER                                    #
###############################################################################


def solve(polynomial: Polynomial) -> SolverResult:
    """
    Solves polynomial = 0, the reduced form given by the reducer.

    @param polynomial  the reduced polynomial
    @return            the case, the degree and the solutions
    """
    degree = polynomial.degree()
    a = polynomial.coefficients.get(2, Fraction(0, 1))
    b = polynomial.coefficients.get(1, Fraction(0, 1))
    c = polynomial.coefficients.get(0, Fraction(0, 1))

    match degree:
        case 0:
            if polynomial == 0:
                return SolverResult(SolutionKind.ALL_REALS, 0, None, [])
            return SolverResult(SolutionKind.NO_SOLUTION, 0, None, [])

        case 1:
            return SolverResult(SolutionKind.ONE_SOLUTION, 1, None, [-c / b])

        case 2:
            return _solve_quadratic(a, b, c)

        case _:
            return SolverResult(SolutionKind.DEGREE_TOO_HIGH, degree, None,
                                [])


def compute_discriminant(a: Fraction, b: Fraction, c: Fraction) -> Fraction:
    """
    The discriminant of aX^2 + bX + c, whose sign gives the number of
    real roots.

    @param a  the coefficient of X^2
    @param b  the coefficient of X
    @param c  the constant
    @return   b^2 - 4ac
    """
    return b * b - 4 * a * c


def _solve_quadratic(a: Fraction, b: Fraction, c: Fraction) -> SolverResult:
    """
    Solves aX^2 + bX + c = 0, with a not zero. The roots are written
    (-b +- sqrt(delta)) / 2a = center +- offset, with center = -b / 2a,
    always exact, and offset = sqrt(|delta|) / 2a, exact only when
    |delta| is a perfect square. Real roots are center +- offset,
    complex roots center +- offset * i.

    @param a  the coefficient of X^2, not zero
    @param b  the coefficient of X
    @param c  the constant
    @return   the case, the discriminant and the roots
    """
    discriminant = compute_discriminant(a, b, c)
    center = -b / (2 * a)

    # the denominator of a Fraction is always positive, so the sign of
    # the numerator is the sign of the discriminant
    if discriminant.numerator == 0:
        return SolverResult(SolutionKind.ONE_SOLUTION, 2, discriminant,
                            [center])

    if discriminant.numerator > 0:
        offset = _divide(fraction_sqrt(discriminant), 2 * a)
        return SolverResult(SolutionKind.TWO_REAL, 2, discriminant,
                            [_add(center, offset), _add(center, -offset)])

    offset = _divide(fraction_sqrt(-discriminant), 2 * a)
    return SolverResult(SolutionKind.TWO_COMPLEX, 2, discriminant,
                        [ComplexRoot(center, offset),
                         ComplexRoot(center, -offset)])


###############################################################################
#                                   HELPERS                                   #
###############################################################################


def _divide(value: Fraction | float, divisor: Fraction) -> Fraction | float:
    """
    Divides, staying exact when value is exact. A float value means an
    irrational square root: the divisor is then turned into a float too,
    since a Fraction refuses to mix with a float.

    @param value    an exact Fraction, or a float
    @param divisor  an exact Fraction, not zero
    @return         value / divisor, a Fraction only if value is one
    """
    if isinstance(value, Fraction):
        return value / divisor
    return value / float(divisor)


def _add(exact: Fraction, value: Fraction | float) -> Fraction | float:
    """
    Adds, staying exact when both values are exact.

    @param exact  an exact Fraction
    @param value  an exact Fraction, or a float
    @return       exact + value, a Fraction only if value is one
    """
    if isinstance(value, Fraction):
        return exact + value
    return float(exact) + value
