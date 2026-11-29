from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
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


_SINGLE_CHARS: dict[str, TokenType] = {
    '=': TokenType.EQUAL,
    '+': TokenType.PLUS,
    '-': TokenType.MINUS,
    '*': TokenType.STAR,
    '^': TokenType.CARET,
    '(': TokenType.LPAREN,
    ')': TokenType.RPAREN,
    'x': TokenType.VAR,
    'X': TokenType.VAR,
}


@dataclass
class Token:
    type: TokenType
    pos: int
    value: float | None = None


class LexerError(Exception):
    def __init__(self, char: str, pos: int) -> None:
        self.pos = pos
        self.char = char
        message = f"Unexpected character '{char}' at position {pos}"
        super().__init__(message)


def tokenize(source: str) -> list[Token]:
    i: int = 0
    tokens: list[Token] = []

    while i < len(source):
        if source[i] in [' ', '\t']:
            i += 1

        elif source[i] in _SINGLE_CHARS:
            tokens.append(Token(_SINGLE_CHARS[source[i]], i))
            i += 1

        elif source[i] in '0123456789' or source[i] == '.':
            start = i
            while i < len(source) and source[i] in '0123456789':
                i += 1

            if i < len(source) and source[i] == '.':
                i += 1
                while i < len(source) and source[i] in '0123456789':
                    i += 1

            value = source[start: i]

            if value == '.':
                raise LexerError(source[start], start)

            if i < len(source) and source[i] == '.':
                raise LexerError(source[i], i)

            tokens.append(Token(TokenType.NUMBER, start, float(value)))

        else:
            raise LexerError(source[i], i)

    tokens.append(Token(TokenType.EOF, i))
    return tokens
