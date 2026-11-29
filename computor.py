from lexer import tokenize
from parsing import parse


def main() -> None:
    source = input()
    tokens = tokenize(source)
    print(parse(tokens))


if __name__ == "__main__":
    main()
