"""Polynomials with exact Fraction coefficients, stored by exponent."""

###############################################################################
#                                   IMPORTS                                   #
###############################################################################

from .fraction import Fraction

###############################################################################
#                                 POLYNOMIAL                                  #
###############################################################################


class Polynomial:
    """
    A polynomial, as {exponent: coefficient}: {0: 1, 2: 3} is 1 + 3X^2.
    No coefficient is ever zero: the constructor drops them, and every
    operation builds its result through the constructor. So two equal
    polynomials always have the same dict, and the empty dict is the
    zero polynomial.

    The operators accept another Polynomial, or a Fraction or an int
    (used as a constant polynomial), on either side.

    @param coefficients  {exponent: coefficient}, without zero values
    """

    ######################### CONSTRUCTORS #########################

    def __init__(self, coefficients: dict[int, Fraction]) -> None:
        """
        Copies the coefficients, without the zero ones: (X + 1) - X
        gives {0: 1}, not {0: 1, 1: 0}.

        @param coefficients  {exponent: coefficient}; the dict is copied,
                             so changing it later has no effect here
        """
        self.coefficients: dict[int, Fraction] = {
            exponent: coefficient
            for exponent, coefficient in coefficients.items()
            if coefficient != 0
        }

    ########################### HELPERS ############################

    @staticmethod
    def _coerce(value: object) -> "Polynomial | None":
        """
        Converts an operand to a Polynomial, in one place for every
        operator. An operator that gets None must return NotImplemented,
        so Python raises its usual TypeError.

        @param value  the other operand of an operator
        @return       the value as a Polynomial (a Fraction or an int c
                      becomes the constant polynomial {0: c}), or None if
                      its type is not supported
        """
        if isinstance(value, Polynomial):
            return value
        if isinstance(value, int):
            value = Fraction(value, 1)
        if isinstance(value, Fraction):
            return Polynomial({0: value})
        return None

    ########################## COMPARISON ##########################

    def __eq__(self, other: object) -> bool:
        """
        Compares the coefficients. Comparing the dicts is enough because
        none holds a zero coefficient. A Fraction or an int is compared
        as a constant polynomial; any other type returns NotImplemented,
        so the answer is False instead of an error.

        @param other  the value to compare with
        @return       True if both polynomials are equal
        """
        operand = self._coerce(other)
        if operand is None:
            return NotImplemented
        return self.coefficients == operand.coefficients

    ########################## ARITHMETIC ##########################

    def __neg__(self) -> "Polynomial":
        """
        Gives the opposite: every coefficient is negated.

        @return  -self, as a new polynomial
        """
        return Polynomial(
            {
                exponent: -coefficient
                for exponent, coefficient in self.coefficients.items()
            }
        )

    def __add__(self, other: object) -> "Polynomial":
        """
        Adds the coefficients of the same exponent. A term that cancels
        out is dropped by the constructor.

        @param other  the right operand
        @return       self + other
        """
        operand = self._coerce(other)
        if operand is None:
            return NotImplemented

        result = self.coefficients.copy()
        for exponent, coefficient in operand.coefficients.items():
            result[exponent] = result.get(exponent, 0) + coefficient
        return Polynomial(result)

    def __radd__(self, other: object) -> "Polynomial":
        """
        Called for Fraction + Polynomial or int + Polynomial. The
        addition is commutative, so it is the same as self + other.

        @param other  the left operand
        @return       other + self
        """
        return self.__add__(other)

    def __sub__(self, other: object) -> "Polynomial":
        """
        Subtracts by adding the opposite: a - b = a + (-b).

        @param other  the right operand
        @return       self - other
        """
        operand = self._coerce(other)
        if operand is None:
            return NotImplemented
        return self + (-operand)

    def __rsub__(self, other: object) -> "Polynomial":
        """
        Called for Fraction - Polynomial or int - Polynomial. Here self
        is the RIGHT operand: the result is other - self. The operand is
        converted first, so the subtraction runs on two polynomials and
        cannot loop back here.

        @param other  the left operand
        @return       other - self
        """
        operand = self._coerce(other)
        if operand is None:
            return NotImplemented
        return operand - self

    def __mul__(self, other: object) -> "Polynomial":
        """
        Multiplies with the formula of the subject: every term of self
        times every term of other, exponents added and coefficients
        multiplied, then the products of the same exponent are summed.

        @param other  the right operand
        @return       self * other
        """
        operand = self._coerce(other)
        if operand is None:
            return NotImplemented

        result: dict[int, Fraction] = {}
        for left_exponent, left_coefficient in self.coefficients.items():
            for (
                right_exponent,
                right_coefficient,
            ) in operand.coefficients.items():
                exponent = left_exponent + right_exponent
                result[exponent] = (
                    result.get(exponent, 0)
                    + left_coefficient * right_coefficient
                )
        return Polynomial(result)

    def __rmul__(self, other: object) -> "Polynomial":
        """
        Called for Fraction * Polynomial or int * Polynomial. The
        multiplication is commutative, so it is the same as self * other.

        @param other  the left operand
        @return       other * self
        """
        return self.__mul__(other)

    ########################### DISPLAY ############################

    def __str__(self) -> str:
        """
        Writes the polynomial as a quick, readable expression: 5 + 6X^1.
        It is not the reduced form of the subject, which is built by
        the display stage (order, signs, "* X^0", "= 0").

        @return  the terms joined by " + ", in the order of the dict
        """
        return " + ".join(
            f"{coefficient}X^{exponent}" if exponent > 0 else f"{coefficient}"
            for exponent, coefficient in self.coefficients.items()
        )

    def __repr__(self) -> str:
        """
        Writes the polynomial for debugging and test output, sorted by
        exponent so that two equal polynomials always look the same:
        Polynomial({0: 1, 2: 3}).

        @return  the class name and the sorted coefficients
        """
        return f"Polynomial({dict(sorted(self.coefficients.items()))})"

    ########################## PROPERTIES ##########################

    def degree(self) -> int:
        """
        Gives the highest exponent. No coefficient is zero, so it is the
        highest exponent with a non-zero coefficient, as the subject
        expects: X^2 - X^2 + X has degree 1.

        @return  the degree
        """
        return max(self.coefficients.keys(), default=0)
