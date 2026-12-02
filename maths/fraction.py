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
            "the denominator must not be zero")


###############################################################################
#                                  FRACTION                                   #
###############################################################################

class Fraction:
    """
    An irreducible fraction. The sign is carried by the numerator, and
    the denominator is always positive.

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
        gcd: int = self._gcd(numerator, denominator)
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
        if text.find('.') != -1:
            decimals = len(text.split(".")[1])

        return cls(int(text.replace(".", "")), 10 ** decimals)

    ########################### HELPERS ############################

    @staticmethod
    def _gcd(a: int, b: int) -> int:
        """
        Greatest common divisor, by Euclid's algorithm.

        @param a  a number
        @param b  a number, not zero
        @return   their greatest common divisor
        """
        remainder = a % b
        if remainder == 0:
            return b
        return Fraction._gcd(b, remainder)
