"""Unit tests of the lexer: python3 -m unittest from the project root."""


###############################################################################
#                                   IMPORTS                                   #
###############################################################################

import unittest
from lexer import tokenize, Token, TokenType, LexerError
from maths.fraction import Fraction


###############################################################################
#                                   HELPERS                                   #
###############################################################################

def token_types(source: str) -> list[TokenType]:
    """
    Tokenizes and keeps only the types, for tests where values and
    positions do not matter.

    @param source  the string to tokenize
    @return        the types of the tokens, EOF included
    """
    return [t.type for t in tokenize(source)]


###############################################################################
#                                    TESTS                                    #
###############################################################################

########################### NUMBERS ############################

class TestNumbers(unittest.TestCase):
    """Valid number formats and their values."""

    def test_integer(self):
        self.assertEqual(tokenize("42"), [
            Token(TokenType.NUMBER, 0, Fraction(42, 1)),
            Token(TokenType.EOF, 2),
        ])

    def test_decimal(self):
        self.assertEqual(tokenize("4.2"), [
            Token(TokenType.NUMBER, 0, Fraction(21, 5)),
            Token(TokenType.EOF, 3),
        ])

    def test_decimal_without_integer_part(self):
        self.assertEqual(tokenize(".2"), [
            Token(TokenType.NUMBER, 0, Fraction(1, 5)),
            Token(TokenType.EOF, 2),
        ])

    def test_decimal_without_fractional_part(self):
        self.assertEqual(tokenize("3."), [
            Token(TokenType.NUMBER, 0, Fraction(3, 1)),
            Token(TokenType.EOF, 2),
        ])

    def test_leading_zeros(self):
        self.assertEqual(tokenize("007"), [
            Token(TokenType.NUMBER, 0, Fraction(7, 1)),
            Token(TokenType.EOF, 3),
        ])

    def test_value_is_an_exact_fraction(self):
        # 0.1 has no exact float; the token keeps 1/10, not 0.1000...0555
        value = tokenize("0.1")[0].value
        self.assertIsInstance(value, Fraction)
        self.assertEqual(value, Fraction(1, 10))

    def test_decimal_after_operator(self):
        self.assertEqual(tokenize("4*.5"), [
            Token(TokenType.NUMBER, 0, Fraction(4, 1)),
            Token(TokenType.STAR, 1),
            Token(TokenType.NUMBER, 2, Fraction(1, 2)),
            Token(TokenType.EOF, 4),
        ])


########################### SYMBOLS ############################

class TestSymbols(unittest.TestCase):
    """Single-character tokens and the variable."""

    def test_all_single_char_symbols(self):
        self.assertEqual(token_types("=+-*^()"), [
            TokenType.EQUAL,
            TokenType.PLUS,
            TokenType.MINUS,
            TokenType.STAR,
            TokenType.CARET,
            TokenType.LPAREN,
            TokenType.RPAREN,
            TokenType.EOF,
        ])

    def test_lowercase_and_uppercase_var_are_same_type(self):
        self.assertEqual(token_types("x"), token_types("X"))
        self.assertEqual(token_types("x"), [TokenType.VAR, TokenType.EOF])

    def test_symbol_positions(self):
        self.assertEqual(tokenize("(X)"), [
            Token(TokenType.LPAREN, 0),
            Token(TokenType.VAR, 1),
            Token(TokenType.RPAREN, 2),
            Token(TokenType.EOF, 3),
        ])

    def test_implicit_multiplication_is_two_tokens(self):
        self.assertEqual(token_types("4X"), [
            TokenType.NUMBER,
            TokenType.VAR,
            TokenType.EOF,
        ])


########################## WHITESPACE ##########################

class TestWhitespace(unittest.TestCase):
    """Spaces and tabs are skipped."""

    def test_empty_string(self):
        self.assertEqual(tokenize(""), [Token(TokenType.EOF, 0)])

    def test_single_space(self):
        self.assertEqual(tokenize(" "), [Token(TokenType.EOF, 1)])

    def test_single_tab(self):
        self.assertEqual(tokenize("\t"), [Token(TokenType.EOF, 1)])

    def test_only_spaces(self):
        self.assertEqual(tokenize("   "), [Token(TokenType.EOF, 3)])

    def test_spaces_do_not_change_tokens(self):
        self.assertEqual(token_types("5*X^2"), token_types("  5 \t*  X ^ 2  "))


########################## EQUATIONS ###########################

class TestEquations(unittest.TestCase):
    """Whole equations, in free form and in the subject format."""

    def test_free_form_equation(self):
        self.assertEqual(tokenize("42 + 5X - x^2 = 0"), [
            Token(TokenType.NUMBER, 0, Fraction(42, 1)),
            Token(TokenType.PLUS, 3),
            Token(TokenType.NUMBER, 5, Fraction(5, 1)),
            Token(TokenType.VAR, 6),
            Token(TokenType.MINUS, 8),
            Token(TokenType.VAR, 10),
            Token(TokenType.CARET, 11),
            Token(TokenType.NUMBER, 12, Fraction(2, 1)),
            Token(TokenType.EQUAL, 14),
            Token(TokenType.NUMBER, 16, Fraction(0, 1)),
            Token(TokenType.EOF, 17),
        ])

    def test_subject_format_equation(self):
        source = "5 * X^0 + 4 * X^1 - 9.3 * X^2 = 1 * X^0"
        monomial = [TokenType.NUMBER, TokenType.STAR, TokenType.VAR,
                    TokenType.CARET, TokenType.NUMBER]
        self.assertEqual(token_types(source), [
            *monomial,
            TokenType.PLUS,
            *monomial,
            TokenType.MINUS,
            *monomial,
            TokenType.EQUAL,
            *monomial,
            TokenType.EOF,
        ])

    def test_equation_ending_with_var(self):
        self.assertEqual(tokenize("5 = X"), [
            Token(TokenType.NUMBER, 0, Fraction(5, 1)),
            Token(TokenType.EQUAL, 2),
            Token(TokenType.VAR, 4),
            Token(TokenType.EOF, 5),
        ])


############################ ERRORS ############################

class TestErrors(unittest.TestCase):
    """Invalid inputs raise LexerError on the right char and position."""

    def assertLexerError(self, source: str, char: str, pos: int):
        """
        Checks that tokenize raises LexerError on this char and position.

        @param source  the invalid input
        @param char    the expected faulty character
        @param pos     its expected index
        """
        with self.assertRaises(LexerError) as ctx:
            tokenize(source)
        self.assertEqual(ctx.exception.char, char)
        self.assertEqual(ctx.exception.pos, pos)

    def test_lone_dot(self):
        self.assertLexerError(".", '.', 0)

    def test_lone_dot_between_spaces(self):
        self.assertLexerError("4 . X", '.', 2)

    def test_two_dots_in_number(self):
        self.assertLexerError("4.5.5", '.', 3)

    def test_three_parts_number(self):
        self.assertLexerError("1.2.3", '.', 3)

    def test_consecutive_dots_after_digit(self):
        self.assertLexerError("4..5", '.', 2)

    def test_consecutive_dots_at_start(self):
        self.assertLexerError("..5", '.', 0)

    def test_unknown_symbol(self):
        self.assertLexerError("5 # X", '#', 2)

    def test_unknown_letter(self):
        self.assertLexerError("5 * Y", 'Y', 4)

    def test_unicode_superscript_digit(self):
        self.assertLexerError("X²", '²', 1)

    def test_error_message(self):
        with self.assertRaises(LexerError) as ctx:
            tokenize("5 # X")
        self.assertEqual(str(ctx.exception),
                         "Unexpected character '#' at position 2")


if __name__ == "__main__":
    unittest.main()
