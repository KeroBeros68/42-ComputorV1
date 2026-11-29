from lexer import Token, TokenType
from . import nodes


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
    def __init__(self, message: str, pos: int) -> None:
        self.pos = pos
        super().__init__(f"{message} at position {pos}")


def parse(tokens: list[Token]) -> nodes.Equation:
    """Build the AST of an equation from the tokens given by the lexer."""
    return _Parser(tokens)._equation()


class _Parser:
    """Recursive descent parser: one method per grammar rule."""

    def __init__(self, tokens: list[Token]) -> None:
        self._tokens: list[Token] = tokens
        self._pos: int = 0

    # ------------------------------------------------------- cursor

    def _peek(self) -> Token:
        return self._tokens[self._pos]

    def _advance(self) -> Token:
        token = self._peek()
        if token.type is not TokenType.EOF:
            self._pos += 1
        return token

    def _expect(self, expected: TokenType) -> Token:
        found = self._peek()
        if found.type is not expected:
            raise ParserError(
                f"Expected {_TOKEN_DESCRIPTIONS[expected]}, "
                f"found {_TOKEN_DESCRIPTIONS[found.type]}",
                found.pos)
        return self._advance()

    # ------------------------------------------------------- grammar rules

    def _equation(self) -> nodes.Equation:
        left = self._expr()

        if self._peek().type is TokenType.EQUAL:
            self._advance()
            right = self._expr()
        else:
            right = nodes.Number(0.0)

        self._expect(TokenType.EOF)
        return nodes.Equation(left, right)

    def _expr(self) -> nodes.Node:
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
        base = self._atom()

        if self._peek().type is TokenType.CARET:
            self._advance()
            exponent = self._factor()
            return nodes.Pow(base, exponent)

        return base

    def _atom(self) -> nodes.Node:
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
