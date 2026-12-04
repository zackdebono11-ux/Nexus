
import re
from dataclasses import dataclass


@dataclass
class Token:
    type: str
    value: object
    line: int


TOKEN_PATTERN = re.compile(
    r'''(?P<STRING>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')
    |(?P<NUMBER>-?\d+(?:\.\d+)?)
    |(?P<IDENTIFIER>[A-Za-z_][A-Za-z0-9_]*)
    |(?P<EQUAL>=)
    |(?P<LPAREN>\()
    |(?P<RPAREN>\))
    |(?P<COMMA>,)
    |(?P<COMMENT>\#.*)
    |(?P<SPACE>\s+)''',
    re.VERBOSE
)


def tokenize(source):
    tokens = []

    for line_number, line in enumerate(source.splitlines(), start=1):
        position = 0

        while position < len(line):
            match = TOKEN_PATTERN.match(line, position)

            if not match:
                raise SyntaxError(
                    f"Unexpected character on line {line_number}: "
                    f"{line[position]!r}"
                )

            kind = match.lastgroup
            value = match.group()

            if kind == "COMMENT":
                break

            if kind == "STRING":
                import ast
                value = ast.literal_eval(value)
                tokens.append(Token(kind, value, line_number))

            elif kind == "NUMBER":
                number = float(value) if "." in value else int(value)
                tokens.append(Token(kind, number, line_number))

            elif kind != "SPACE":
                tokens.append(Token(kind, value, line_number))

            position = match.end()

    return tokens
