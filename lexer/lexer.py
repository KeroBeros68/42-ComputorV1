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


SINGLE_CHARS: dict[str, TokenType] = {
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
class Token():
    type: TokenType
    pos: int
    value: float | None = None


class LexerError(Exception):
    def __init__(self, char: str, pos: int) -> None:
        self.pos = pos
        self.char = char
        message = f"Unexpected character '{char}' at position {pos}"
        super().__init__(message)


def tokenize(string) -> list[Token]:
    i: int = 0
    tokens: list[Token] = []

    while i < len(string):
        if string[i] in [' ', '\t']:
            i += 1

        elif string[i] in SINGLE_CHARS:
            tokens.append(Token(SINGLE_CHARS[string[i]], i))
            i += 1

        elif string[i] in '0123456789' or string[i] == '.':
            start = i
            while i < len(string) and string[i] in '0123456789':
                i += 1

            if i < len(string) and string[i] == '.':
                i += 1
                while i < len(string) and string[i] in '0123456789':
                    i += 1

            value = string[start: i]

            if value == '.':
                raise LexerError(string[start], start)

            if i < len(string) and string[i] == '.':
                raise LexerError(string[i], i)

            tokens.append(Token(TokenType.NUMBER, start, float(value)))

        else:
            raise LexerError(string[i], i)

    tokens.append(Token(TokenType.EOF, i))
    return tokens


if __name__ == "__main__":
    string: str = "42 + 5X - x^2 = 0"
    # string: str = "3"
    try:
        print(tokenize(string))
    except LexerError as e:
        print(e)
