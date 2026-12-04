"""
Parser: second stage of computor, turns tokens into an AST.

Grammar (see grammaire.md):
    equation := expr ('=' expr)?
    expr     := term (('+' | '-') term)*
    term     := factor (('*')? factor)*
    factor   := ('-' | '+') factor | power
    power    := atom ('^' factor)?
    atom     := NUMBER | 'X' | '(' expr ')'
"""


###############################################################################
#                                   IMPORTS                                   #
###############################################################################

from lexer import Token, TokenType
from maths.fraction import Fraction
from . import nodes


###############################################################################
#                                   ERRORS                                    #
###############################################################################

# Human-readable token descriptions, used in error messages
_TOKEN_DESCRIPTIONS: dict[TokenType, str] = {
    TokenType.EQUAL: "'='",
    TokenType.PLUS: "'+'",
    TokenType.MINUS: "'-'",
    TokenType.STAR: "'*'",
    TokenType.CARET: "'^'",
    TokenType.LPAREN: "'('",
    TokenType.RPAREN: "')'",
    TokenType.VAR: "'X'",
    TokenType.NUMBER: "a number",
    TokenType.EOF: "end of input",
}


class ParserError(Exception):
    """Raised when the tokens do not follow the grammar."""

    def __init__(self, message: str, pos: int) -> None:
        """
        Adds the position to the message and keeps it.

        @param message  what was expected and what was found
        @param pos      index of the faulty token in the source string
        """
        self.pos = pos
        super().__init__(f"{message} at position {pos}")


###############################################################################
#                                 PUBLIC API                                  #
###############################################################################

def parse(tokens: list[Token]) -> nodes.Equation:
    """
    Builds the AST of an equation. An input without '=' is read as
    "= 0". Raises ParserError if the tokens do not follow the grammar.

    @param tokens  the tokens given by tokenize(), ended by EOF
    @return        the root of the tree
    """
    return _Parser(tokens)._equation()


###############################################################################
#                                   PARSER                                    #
###############################################################################

class _Parser:
    """Recursive descent parser: one method per grammar rule."""

    ######################### CONSTRUCTOR ##########################

    def __init__(self, tokens: list[Token]) -> None:
        """
        Puts the cursor on the first token.

        @param tokens  the tokens to read, ended by EOF
        """
        self._tokens: list[Token] = tokens
        self._pos: int = 0

    ############################ CURSOR ############################

    def _peek(self) -> Token:
        """Returns the current token, without moving."""
        return self._tokens[self._pos]

    def _advance(self) -> Token:
        """
        Returns the current token, then moves to the next one.
        The cursor never goes past EOF, so _peek() always has a token.

        @return  the consumed token
        """
        token = self._peek()
        if token.type is not TokenType.EOF:
            self._pos += 1
        return token

    def _expect(self, expected: TokenType) -> Token:
        """
        Consumes a mandatory token.
        Raises ParserError if the current token has another type.

        @param expected  the type the current token must have
        @return          the consumed token
        """
        found = self._peek()
        if found.type is not expected:
            raise ParserError(
                f"Expected {_TOKEN_DESCRIPTIONS[expected]}, "
                f"found {_TOKEN_DESCRIPTIONS[found.type]}",
                found.pos)
        return self._advance()

    ######################## GRAMMAR RULES #########################

    def _equation(self) -> nodes.Equation:
        """
        equation := expr ('=' expr)?, then the end of the input.

        @return  the equation, with Number(Fraction(0, 1)) as right side
                 if '=' is omitted
        """
        left = self._expr()

        if self._peek().type is TokenType.EQUAL:
            self._advance()
            right = self._expr()
        else:
            right = nodes.Number(Fraction(0, 1))

        self._expect(TokenType.EOF)
        return nodes.Equation(left, right)

    def _expr(self) -> nodes.Node:
        """
        expr := term (('+' | '-') term)*

        @return  the terms combined from left to right: 1 - 2 - 3 gives
                 (1 - 2) - 3
        """
        left = self._term()

        while self._peek().type in (TokenType.PLUS, TokenType.MINUS):
            op = self._advance()
            match op.type:
                case TokenType.PLUS:
                    left = nodes.Add(left, self._term())

                case TokenType.MINUS:
                    left = nodes.Sub(left, self._term())

        return left

    def _term(self) -> nodes.Node:
        """
        term := factor (('*')? factor)*
        The '*' can be omitted before X or '(': 4X, 2(X + 1).

        @return  the factors multiplied from left to right
        """
        left = self._factor()

        # NUMBER does not trigger implicit multiplication:
        # "X2" is most likely a forgotten '^', so it is refused
        while self._peek().type in (TokenType.STAR, TokenType.VAR,
                                    TokenType.LPAREN):
            if self._peek().type is TokenType.STAR:
                self._advance()
            left = nodes.Mul(left, self._factor())
        return left

    def _factor(self) -> nodes.Node:
        """
        factor := ('-' | '+') factor | power
        A unary sign applies after the power: -X^2 is -(X^2).

        @return  the power, negated for '-', unchanged for '+'
        """
        token = self._peek()

        match token.type:
            case TokenType.MINUS:
                self._advance()
                return nodes.Neg(self._factor())

            case TokenType.PLUS:
                self._advance()
                return self._factor()

            case _:
                return self._power()

    def _power(self) -> nodes.Node:
        """
        power := atom ('^' factor)?
        The exponent is a factor, so it can be signed (X^-1) and
        chained: X^2^3 is X^(2^3). Its validity is checked later, by
        the reduction.

        @return  the atom, raised to the exponent if there is one; the
                 Pow node keeps the position of '^' for the reducer's
                 error messages
        """
        base = self._atom()

        if self._peek().type is TokenType.CARET:
            caret = self._advance()
            exponent = self._factor()
            return nodes.Pow(base, exponent, pos=caret.pos)

        return base

    def _atom(self) -> nodes.Node:
        """
        atom := NUMBER | 'X' | '(' expr ')'
        Raises ParserError on any other token.

        @return  a leaf, or the expression between the parentheses
        """
        token = self._peek()
        match token.type:
            case TokenType.NUMBER:
                self._advance()
                # the lexer always gives a value to NUMBER tokens
                assert token.value is not None
                return nodes.Number(token.value)

            case TokenType.VAR:
                self._advance()
                return nodes.Var()

            case TokenType.LPAREN:
                self._advance()
                node = self._expr()
                self._expect(TokenType.RPAREN)
                return node

            case _:
                raise ParserError(
                    "Expected a number, 'X' or '(', "
                    f"found {_TOKEN_DESCRIPTIONS[token.type]}",
                    token.pos)
