"""Square roots computed with Heron's method, without any math library."""


###############################################################################
#                                   IMPORTS                                   #
###############################################################################

from maths.fraction import Fraction


###############################################################################
#                                SQUARE ROOTS                                 #
###############################################################################


def isqrt(n: int) -> int:
    """
    Integer square root: the largest r such that r * r <= n, so
    isqrt(16) is 4 and isqrt(15) is 3. Used to test whether a number is
    a perfect square: r * r == n. Exact for any size, ints having no
    limit in Python.
    Raises ValueError if n is negative.

    Heron's method on integers: x <- (x + n // x) // 2. Started above
    the root, the sequence only goes down until it reaches it. Near the
    end, it can bounce between r and r + 1 (for n = 8: 3, 2, 3, 2...),
    so it stops as soon as a step does not go down any more, instead of
    waiting for two equal values.

    @param n  a non-negative integer
    @return   the integer square root of n
    """
    if n < 0:
        raise ValueError(f"Cannot take the square root of {n}")
    if n < 2:
        return n

    # n >= 2 is above its root, so the sequence starts going down
    x = n
    following = (x + n // x) // 2
    while following < x:
        x = following
        following = (x + n // x) // 2
    return x


def sqrt(s: float) -> float:
    """
    Approximate square root, as precise as a float allows.
    Raises ValueError if s is negative.

    Heron's method: x <- (x + s / x) / 2. If x is too big, s / x is
    too small, and their mean is closer to the root; the number of
    correct digits doubles at each step. Started above the root, the
    sequence only goes down, so it stops as soon as a step does not go
    down any more: no tolerance to choose, and no risk of looping
    between two neighbour floats.

    @param s  a non-negative number
    @return   its square root, as a float
    """
    if s < 0:
        raise ValueError(f"Cannot take the square root of {s}")
    if s == 0:
        return 0.0

    # the root of s >= 1 is below s, and the root of s < 1 is below 1
    x = float(s) if s >= 1 else 1.0
    following = (x + s / x) / 2
    while following < x:
        x = following
        following = (x + s / x) / 2
    return x


##################### FRACTION SQUARE ROOT #####################


def fraction_sqrt(value: Fraction) -> Fraction | float:
    """
    Square root of a fraction, exact when it can be.
    An irreducible p/q is the square of a fraction only if p and q are
    both perfect squares: 16/9 gives 4/3, kept exact. Otherwise the
    root is not rational, and the fraction is turned into a float for
    sqrt(): 824/5 gives 12.837445228704970.
    The type of the result tells the caller which case it got, so it
    can print an exact fraction or a decimal.
    Raises ValueError if value is negative.

    @param value  a non-negative fraction, such as a discriminant
    @return       the exact root as a Fraction, or an approximate float
    """
    if value.numerator < 0:
        raise ValueError(f"Cannot take the square root of {value}")

    numerator_root = isqrt(value.numerator)
    denominator_root = isqrt(value.denominator)
    if (numerator_root * numerator_root == value.numerator
            and denominator_root * denominator_root == value.denominator):
        return Fraction(numerator_root, denominator_root)
    return sqrt(float(value))
