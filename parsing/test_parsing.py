"""Unit tests of the parser: python3 -m unittest from the project root."""


###############################################################################
#                                   IMPORTS                                   #
###############################################################################

import unittest
from lexer import tokenize, TokenType
from parsing import Number, Var, Neg, Add, Sub, Mul, Pow, Equation
from parsing import parse as parse_tokens, ParserError
from maths.fraction import Fraction


###############################################################################
#                                   HELPERS                                   #
###############################################################################

def parse(source: str) -> Equation:
    """
    Tokenizes and parses, as computor does.

    @param source  the equation as a string
    @return        the root of the tree
    """
    return parse_tokens(tokenize(source))


def parse_expr(source: str):
    """
    Parses an expression through the public API. An input without '='
    is read as "<expr> = 0", so the left side is the expression itself.
    parse() also checks that the whole input was consumed.

    @param source  an expression, without '='
    @return        its tree
    """
    equation = parse(source)
    assert equation.right_child == N(0), \
        f"{source!r} is not a bare expression"
    return equation.left_child


def N(value: int | str) -> Number:
    """
    Short name for a Number leaf, to keep the trees readable. A decimal
    is given as text, as the lexer reads it: N("9.3") holds 93/10.

    @param value  an int, or the text of a decimal
    @return       the leaf, with an exact Fraction value
    """
    if isinstance(value, int):
        return Number(Fraction(value, 1))
    return Number(Fraction.from_string(value))


# Short name for the Var leaf
X = Var()


def monomial(coef: int | str, exponent: int) -> Mul:
    """
    Builds the tree of the subject format "coef * X^exponent".

    @param coef      the coefficient, an int or a decimal as text
    @param exponent  the power of X
    @return          Mul(coef, Pow(X, exponent))
    """
    return Mul(N(coef), Pow(X, N(exponent)))


###############################################################################
#                                    TESTS                                    #
###############################################################################

########################## PUBLIC API ##########################

class TestPublicApi(unittest.TestCase):
    """parse() is the only entry point of the package."""

    def test_parse_returns_an_equation(self):
        self.assertIsInstance(parse("X = 1"), Equation)

    def test_same_tokens_parsed_twice_give_same_tree(self):
        # each call uses a fresh parser: no state leaks between calls
        tokens = tokenize("2X + 1 = 0")
        self.assertEqual(parse_tokens(tokens), parse_tokens(tokens))

    def test_successive_calls_are_independent(self):
        parse("X^2 = 1")
        self.assertEqual(parse("X = 1"), Equation(Var(), N(1)))


############################ ATOMS #############################

class TestAtom(unittest.TestCase):
    """Leaves and parentheses."""

    def test_number(self):
        self.assertEqual(parse_expr("42"), N(42))

    def test_decimal(self):
        self.assertEqual(parse_expr("9.3"), N("9.3"))

    def test_var(self):
        self.assertEqual(parse_expr("X"), X)

    def test_lowercase_var(self):
        self.assertEqual(parse_expr("x"), X)

    def test_parentheses_disappear(self):
        self.assertEqual(parse_expr("(X)"), X)

    def test_nested_parentheses(self):
        self.assertEqual(parse_expr("((X))"), X)

    def test_parentheses_group_expression(self):
        self.assertEqual(parse_expr("(X + 1)"), Add(X, N(1)))


############################ POWER #############################

class TestPower(unittest.TestCase):
    """Powers, right associative; the exponent is checked later."""

    def test_simple_power(self):
        self.assertEqual(parse_expr("X^2"), Pow(X, N(2)))

    def test_power_is_right_associative(self):
        # X^2^3 is X^(2^3), not (X^2)^3
        self.assertEqual(parse_expr("X^2^3"), Pow(X, Pow(N(2), N(3))))

    def test_negative_exponent_is_accepted_by_parser(self):
        # rejected later by the reduction (decision b)
        self.assertEqual(parse_expr("X^-2"), Pow(X, Neg(N(2))))

    def test_non_constant_exponent_is_accepted_by_parser(self):
        # rejected later by the reduction
        self.assertEqual(parse_expr("2^X"), Pow(N(2), X))

    def test_parenthesized_base(self):
        self.assertEqual(parse_expr("(X+1)^2"), Pow(Add(X, N(1)), N(2)))

    def test_pow_keeps_position_of_caret(self):
        # used by the reducer to locate an invalid exponent
        self.assertEqual(parse_expr("X^2").pos, 1)
        self.assertEqual(parse_expr("  (X + 1) ^ 2").pos, 10)

    def test_chained_powers_keep_their_own_position(self):
        power = parse_expr("X^2^3")
        self.assertEqual(power.pos, 1)
        self.assertEqual(power.right_child.pos, 3)

    def test_position_does_not_change_equality(self):
        # pos is excluded from ==, so the trees of the other tests match
        self.assertEqual(parse_expr("  X^2"), Pow(X, N(2)))


######################### UNARY SIGNS ##########################

class TestUnary(unittest.TestCase):
    """Unary signs, applied after the power."""

    def test_negation(self):
        self.assertEqual(parse_expr("-X"), Neg(X))

    def test_negation_wraps_power(self):
        # -X^2 is -(X^2), not (-X)^2
        self.assertEqual(parse_expr("-X^2"), Neg(Pow(X, N(2))))

    def test_negation_wraps_parenthesized_power(self):
        # -(X+1)^2 is -((X+1)^2)
        self.assertEqual(parse_expr("-(X+1)^2"), Neg(Pow(Add(X, N(1)), N(2))))

    def test_double_negation(self):
        self.assertEqual(parse_expr("--X"), Neg(Neg(X)))

    def test_unary_plus_disappears(self):
        self.assertEqual(parse_expr("+X"), X)

    def test_mixed_signs(self):
        self.assertEqual(parse_expr("-+-X"), Neg(Neg(X)))


######################## MULTIPLICATION ########################

class TestMultiplication(unittest.TestCase):
    """Explicit and implicit multiplication (before X or '(')."""

    def test_explicit(self):
        self.assertEqual(parse_expr("2 * X"), Mul(N(2), X))

    def test_implicit_before_var(self):
        self.assertEqual(parse_expr("4X"), Mul(N(4), X))

    def test_implicit_before_parenthesis(self):
        self.assertEqual(parse_expr("2(X - 1)"), Mul(N(2), Sub(X, N(1))))

    def test_implicit_between_parentheses(self):
        self.assertEqual(parse_expr("(X+1)(X-1)"),
                         Mul(Add(X, N(1)), Sub(X, N(1))))

    def test_implicit_var_var(self):
        self.assertEqual(parse_expr("X X"), Mul(X, X))

    def test_implicit_keeps_power_grouped(self):
        self.assertEqual(parse_expr("2X^2"), Mul(N(2), Pow(X, N(2))))

    def test_negative_coefficient(self):
        self.assertEqual(parse_expr("-2X"), Mul(Neg(N(2)), X))

    def test_multiplication_is_left_associative(self):
        self.assertEqual(parse_expr("2*3*X"), Mul(Mul(N(2), N(3)), X))


#################### ADDITION / SUBTRACTION ####################

class TestAddSub(unittest.TestCase):
    """Addition and subtraction, left associative."""

    def test_addition(self):
        self.assertEqual(parse_expr("2 + X"), Add(N(2), X))

    def test_subtraction_is_not_implicit_multiplication(self):
        # 2 - X must not become 2 * (-X)
        self.assertEqual(parse_expr("2 - X"), Sub(N(2), X))

    def test_subtraction_is_left_associative(self):
        # 1 - 2 - 3 is (1 - 2) - 3
        self.assertEqual(parse_expr("1 - 2 - 3"), Sub(Sub(N(1), N(2)), N(3)))

    def test_multiplication_has_priority(self):
        self.assertEqual(parse_expr("2 * X - 4"), Sub(Mul(N(2), X), N(4)))

    def test_binary_minus_then_unary_minus(self):
        self.assertEqual(parse_expr("2 - -X"), Sub(N(2), Neg(X)))


########################## EQUATIONS ###########################

class TestEquation(unittest.TestCase):
    """Whole equations, including every example of the subject."""

    def test_subject_example_degree_2(self):
        self.assertEqual(
            parse("5 * X^0 + 4 * X^1 - 9.3 * X^2 = 1 * X^0"),
            Equation(
                Sub(Add(monomial(5, 0), monomial(4, 1)), monomial("9.3", 2)),
                monomial(1, 0),
            ),
        )

    def test_subject_example_degree_1(self):
        self.assertEqual(
            parse("5 * X^0 + 4 * X^1 = 4 * X^0"),
            Equation(Add(monomial(5, 0), monomial(4, 1)), monomial(4, 0)),
        )

    def test_all_subject_examples_parse(self):
        examples = [
            "8 * X^0 - 6 * X^1 + 0 * X^2 - 5.6 * X^3 = 3 * X^0",
            "6 * X^0 = 6 * X^0",
            "10 * X^0 = 15 * X^0",
            "1 * X^0 + 2 * X^1 + 5 * X^2 = 0",
        ]
        for source in examples:
            with self.subTest(source=source):
                self.assertIsInstance(parse(source), Equation)

    def test_subject_free_form_example(self):
        self.assertEqual(
            parse("5 + 4 * X + X^2= X^2"),
            Equation(Add(Add(N(5), Mul(N(4), X)), Pow(X, N(2))), Pow(X, N(2))),
        )

    def test_missing_equal_means_equal_zero(self):
        self.assertEqual(parse("X + 1"), Equation(Add(X, N(1)), N(0)))

    def test_complex_equation(self):
        self.assertEqual(
            parse("-(X+1)^2 = 3X"),
            Equation(Neg(Pow(Add(X, N(1)), N(2))), Mul(N(3), X)),
        )


############################ ERRORS ############################

class TestErrors(unittest.TestCase):
    """Invalid inputs raise ParserError with a precise message."""

    def assertParserError(self, source: str, message: str):
        """
        Checks that parsing fails with this exact message.

        @param source   the invalid input
        @param message  the expected message, position included
        """
        with self.assertRaises(ParserError) as ctx:
            parse(source)
        self.assertEqual(str(ctx.exception), message)

    def test_empty_input(self):
        self.assertParserError(
            "",
            "Expected a number, 'X' or '(', found end of input at position 0")

    def test_starts_with_equal(self):
        self.assertParserError(
            "= 3", "Expected a number, 'X' or '(', found '=' at position 0")

    def test_missing_right_side(self):
        self.assertParserError(
            "X =",
            "Expected a number, 'X' or '(', found end of input at position 3")

    def test_dangling_operator(self):
        self.assertParserError(
            "2 * = 0",
            "Expected a number, 'X' or '(', found '=' at position 4")

    def test_dangling_caret(self):
        self.assertParserError(
            "X^ = 0", "Expected a number, 'X' or '(', found '=' at position 3")

    def test_unclosed_parenthesis(self):
        self.assertParserError(
            "(X + 1 = 0", "Expected ')', found '=' at position 7")

    def test_empty_parentheses(self):
        self.assertParserError(
            "() = 0", "Expected a number, 'X' or '(', found ')' at position 1")

    def test_trailing_parenthesis(self):
        self.assertParserError(
            "X = 1 )", "Expected end of input, found ')' at position 6")

    def test_two_equal_signs(self):
        self.assertParserError(
            "X = 1 = 2", "Expected end of input, found '=' at position 6")

    def test_var_followed_by_number_is_refused(self):
        # X2 is most likely a forgotten '^'
        self.assertParserError(
            "X2 = 0", "Expected end of input, found a number at position 1")

    def test_two_numbers_in_a_row_are_refused(self):
        self.assertParserError(
            "2 3 = 0", "Expected end of input, found a number at position 2")

    def test_error_carries_position(self):
        with self.assertRaises(ParserError) as ctx:
            parse("X = 1 )")
        self.assertEqual(ctx.exception.pos, 6)

    def test_every_token_type_has_a_description(self):
        # internal invariant: a missing entry would crash the error message
        from parsing.parser import _TOKEN_DESCRIPTIONS
        self.assertEqual(set(_TOKEN_DESCRIPTIONS), set(TokenType))


if __name__ == "__main__":
    unittest.main()
