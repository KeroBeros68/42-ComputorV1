"""Lexer: first stage of computor, turns an equation string into tokens."""

###############################################################################
#                                   IMPORTS                                   #
###############################################################################

from dataclasses import dataclass
from enum import Enum, auto

from maths.fraction import Fraction

###############################################################################
#                                   TOKENS                                    #
###############################################################################


class TokenType(Enum):
    """Category of a token. Only NUMBER tokens carry a value."""

    EQUAL = auto()
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    CARET = auto()
    LPAREN = auto()
    RPAREN = auto()
    VAR = auto()
    NUMBER = auto()
    EOF = auto()


# Characters that form a token on their own
_SINGLE_CHARS: dict[str, TokenType] = {
    "=": TokenType.EQUAL,
    "+": TokenType.PLUS,
    "-": TokenType.MINUS,
    "*": TokenType.STAR,
    "^": TokenType.CARET,
    "(": TokenType.LPAREN,
    ")": TokenType.RPAREN,
    "x": TokenType.VAR,
    "X": TokenType.VAR,
}


@dataclass
class Token:
    """
    One meaningful piece of the input.

    @param type   the category of the token
    @param pos    index of its first character in the source string
    @param value  the exact number for a NUMBER token, as a Fraction
                  read from the source text ("9.3" gives 93/10, never a
                  float); None for the other tokens
    """

    type: TokenType
    pos: int
    value: Fraction | None = None


###############################################################################
#                                   ERRORS                                    #
###############################################################################


class LexerError(Exception):
    """Raised when the source contains a character that starts no token."""

    def __init__(self, char: str, pos: int) -> None:
        """
        Builds the message and keeps the faulty character and its position.

        @param char  the unexpected character
        @param pos   its index in the source string
        """
        self.pos = pos
        self.char = char
        message = f"Unexpected character '{char}' at position {pos}"
        super().__init__(message)


###############################################################################
#                                    LEXER                                    #
###############################################################################


def tokenize(source: str) -> list[Token]:
    """
    Splits an equation into tokens, always ended by an EOF token.
    Spaces and tabs are skipped. Raises LexerError on an unknown
    character or a malformed number such as "4.5.5" or ".".

    @param source  the equation as typed by the user
    @return        the tokens, in reading order
    """
    i: int = 0
    tokens: list[Token] = []

    while i < len(source):
        if source[i] in [" ", "\t"]:
            i += 1

        elif source[i] in _SINGLE_CHARS:
            tokens.append(Token(_SINGLE_CHARS[source[i]], i))
            i += 1

        elif source[i] in "0123456789" or source[i] == ".":
            start = i
            while i < len(source) and source[i] in "0123456789":
                i += 1

            if i < len(source) and source[i] == ".":
                i += 1
                while i < len(source) and source[i] in "0123456789":
                    i += 1

            value = source[start:i]

            if value == ".":
                raise LexerError(source[start], start)

            # here, i points to the first character after the number
            if i < len(source) and source[i] == ".":
                raise LexerError(source[i], i)

            tokens.append(
                Token(TokenType.NUMBER, start, Fraction.from_string(value))
            )

        else:
            raise LexerError(source[i], i)

    tokens.append(Token(TokenType.EOF, i))
    return tokens
