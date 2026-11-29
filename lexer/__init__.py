"""
Lexer package: turns an equation string into a list of tokens.

Public API: tokenize(), and the Token, TokenType and LexerError types.
"""

from .lexer import Token, TokenType, LexerError, tokenize

__all__ = ["Token", "TokenType", "LexerError", "tokenize"]
