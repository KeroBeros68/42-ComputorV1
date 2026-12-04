"""Exact rational numbers, used as coefficients instead of floats."""


###############################################################################
#                                   ERRORS                                    #
###############################################################################


class ZeroDenominatorError(ZeroDivisionError):
    """
    Raised when a fraction is built with a denominator of zero.
    It is a ZeroDivisionError, so the standard exception catches it too.
    """

    def __init__(self, numerator: int) -> None:
        """
        Builds the message and keeps the numerator of the refused fraction.

        @param numerator  the top term of the refused fraction
        """
        self.numerator = numerator
        super().__init__(
            f"Invalid fraction {numerator}/0: "
            "the denominator must not be zero"
        )


class DivisionByZeroError(ZeroDivisionError):
    """
    Raised when a fraction is divided by zero. The message shows the
    division the caller asked for, not the internal x/0 fraction that
    computing it would build.
    """

    def __init__(self, dividend: "Fraction") -> None:
        """
        Builds the message and keeps the value that was divided.

        @param dividend  the fraction divided by zero
        """
        self.dividend = dividend
        super().__init__(f"Division by zero: {dividend} / 0")


###############################################################################
#                                  FRACTION                                   #
###############################################################################


class Fraction:
    """
    An irreducible fraction. The sign is carried by the numerator, and
    the denominator is always positive.

    The operators accept another Fraction or an int (used as int/1), on
    either side. Any other type, float included, is refused: mixing in
    a float would silently break exactness.

    @param numerator    the top term
    @param denominator  the bottom term, never zero
    """

    ######################### CONSTRUCTORS #########################

    def __init__(self, numerator: int, denominator: int) -> None:
        """
        Builds the fraction and simplifies it.
        Raises ZeroDenominatorError if the denominator is zero.

        @param numerator    the top term
        @param denominator  the bottom term
        """
        if denominator == 0:
            raise ZeroDenominatorError(numerator)

        # the sign is carried by the numerator: the denominator stays
        # positive, so 3/-4 becomes -3/4 and -3/-4 becomes 3/4
        if denominator < 0:
            numerator = -numerator
            denominator = -denominator

        # the gcd works on non-negative values only
        magnitude = numerator if numerator >= 0 else -numerator
        gcd: int = self._gcd(magnitude, denominator)
        self.numerator: int = numerator // gcd
        self.denominator: int = denominator // gcd

    @classmethod
    def from_string(cls, text: str) -> "Fraction":
        """
        Reads the exact value of a decimal written as text: "9.3" gives
        93/10, without going through a float.

        @param text  digits with at most one '.', as read by the lexer
        @return      the fraction
        """
        decimals = 0
        if text.find(".") != -1:
            decimals = len(text.split(".")[1])

        return cls(int(text.replace(".", "")), 10**decimals)

    ########################### HELPERS ############################

    @staticmethod
    def _gcd(a: int, b: int) -> int:
        """
        Greatest common divisor, by Euclid's algorithm: gcd(a, b) is
        gcd(b, a mod b), until the second value reaches 0.
        Both values are non-negative, so a % b behaves the same in every
        language (in C++, % takes the sign of a; in Python, of b).

        @param a  a non-negative number
        @param b  a non-negative number; a and b are not both zero
        @return   their greatest common divisor, always positive
        """
        if b == 0:
            return a
        return Fraction._gcd(b, a % b)

    @staticmethod
    def _coerce(value: object) -> "Fraction | None":
        """
        Converts an operand to a Fraction, in one place for every
        operator. An operator that gets None must return NotImplemented,
        so Python tries the other operand, then raises its usual
        TypeError naming the right operator and types.

        @param value  the other operand of an operator
        @return       the value as a Fraction, or None if its type is not
                      supported (float, str...)
        """
        if isinstance(value, Fraction):
            return value
        if isinstance(value, int):
            return Fraction(value, 1)
        return None

    ########################## COMPARISON ##########################

    def __eq__(self, other: object) -> bool:
        """
        Compares the values: Fraction(1, 2) == Fraction(2, 4).
        An int is compared as int/1, so a coefficient can be tested with
        == 0. Any other type is not comparable: NotImplemented lets
        Python fall back to its default answer (False), instead of
        raising an error in the middle of a comparison.

        @param other  the value to compare with
        @return       True if both values are equal
        """
        operand = self._coerce(other)
        if operand is None:
            return NotImplemented
        return (
            self.numerator * operand.denominator
            == operand.numerator * self.denominator
        )

    ########################## ARITHMETIC ##########################

    def __neg__(self) -> "Fraction":
        """
        Gives the opposite, as a new fraction: the original is unchanged.

        @return  -self
        """
        return Fraction(-self.numerator, self.denominator)

    def __add__(self, other: object) -> "Fraction":
        """
        Adds two fractions: a/b + c/d = (a*d + c*b) / (b*d), simplified
        by the constructor.

        @param other  the right operand, a Fraction or an int
        @return       self + other
        """
        operand = self._coerce(other)
        if operand is None:
            return NotImplemented

        numerator = (
            self.numerator * operand.denominator
            + operand.numerator * self.denominator
        )
        denominator = operand.denominator * self.denominator
        return Fraction(numerator, denominator)

    def __radd__(self, other: object) -> "Fraction":
        """
        Called for int + Fraction, when the int cannot do the addition.
        The addition is commutative, so it is the same as self + other.

        @param other  the left operand
        @return       other + self
        """
        return self.__add__(other)

    def __sub__(self, other: object) -> "Fraction":
        """
        Subtracts by adding the opposite: a - b = a + (-b).

        @param other  the right operand, a Fraction or an int
        @return       self - other
        """
        operand = self._coerce(other)
        if operand is None:
            return NotImplemented
        return self + (-operand)

    def __rsub__(self, other: object) -> "Fraction":
        """
        Called for int - Fraction, when the int cannot do the
        subtraction. Here self is the RIGHT operand: the result is
        other - self, not self - other. The int is converted first, so
        the subtraction runs on two fractions and cannot loop back here.

        @param other  the left operand
        @return       other - self
        """
        operand = self._coerce(other)
        if operand is None:
            return NotImplemented
        return operand - self

    def __mul__(self, other: object) -> "Fraction":
        """
        Multiplies two fractions: a/b * c/d = (a*c) / (b*d), simplified
        by the constructor.

        @param other  the right operand, a Fraction or an int
        @return       self * other
        """
        operand = self._coerce(other)
        if operand is None:
            return NotImplemented

        return Fraction(
            self.numerator * operand.numerator,
            self.denominator * operand.denominator,
        )

    def __rmul__(self, other: object) -> "Fraction":
        """
        Called for int * Fraction, as in 4 * a * c. The multiplication
        is commutative, so it is the same as self * other.

        @param other  the left operand
        @return       other * self
        """
        return self.__mul__(other)

    def __truediv__(self, other: object) -> "Fraction":
        """
        Divides by multiplying by the inverse: a/b / c/d = (a*d) / (b*c).
        Raises DivisionByZeroError if other is zero.

        @param other  the divisor, a Fraction or an int
        @return       self / other
        """
        operand = self._coerce(other)
        if operand is None:
            return NotImplemented

        # checked before computing: the inverse of 0 does not exist
        if operand.numerator == 0:
            raise DivisionByZeroError(self)

        return Fraction(
            self.numerator * operand.denominator,
            self.denominator * operand.numerator,
        )

    def __rtruediv__(self, other: object) -> "Fraction":
        """
        Called for int / Fraction. Here self is the RIGHT operand: the
        result is other / self. The int is converted first, so the
        division runs on two fractions and cannot loop back here.
        Raises DivisionByZeroError if self is zero.

        @param other  the dividend
        @return       other / self
        """
        operand = self._coerce(other)
        if operand is None:
            return NotImplemented
        return operand / self

    ########################### DISPLAY ############################

    def __str__(self) -> str:
        """
        Writes the fraction as text: "3/4", or "3" when it is an integer.

        @return  the text form
        """
        return (
            f"{self.numerator}"
            if self.denominator == 1
            else f"{self.numerator}/{self.denominator}"
        )

    def __repr__(self) -> str:
        """
        Writes the fraction as text: "3/4", or "3" when it is an integer.

        @return  the text form
        """
        return self.__str__()

    ########################## CONVERSION ##########################

    def __float__(self) -> float:
        """
        Converts to a float, for float(fraction). The only place where
        exactness is given up: used when a value has no exact form, such
        as the square root of a discriminant that is not a perfect
        square.

        @return  numerator / denominator, as a float
        """
        return self.numerator / self.denominator
