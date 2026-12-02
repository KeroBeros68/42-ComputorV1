"""Entry point of computor: solves a polynomial equation of degree <= 2."""


###############################################################################
#                                   IMPORTS                                   #
###############################################################################

from lexer import tokenize
from parsing import parse


###############################################################################
#                                    MAIN                                     #
###############################################################################

def main() -> None:
    """Reads an equation on the standard input and prints its tree."""
    source = input()
    tokens = tokenize(source)
    print(parse(tokens))


if __name__ == "__main__":
    main()
