
import textwrap
import re
from dataclasses import dataclass

from .lexer import tokenize


@dataclass
class Say:
    value: object
    line: int


@dataclass
class Let:
    name: str
    value: object
    line: int


@dataclass
class LanguageBlock:
    language: str
    code: str
    line: int


def parse_value(tokens, line):
    if len(tokens) == 1:
        token = tokens[0]

        if token.type in ("STRING", "NUMBER"):
            return ("literal", token.value)

        if token.type == "IDENTIFIER":
            return ("variable", token.value)

    # Function call:
    # calculus_derivative("x^2", "x")
    if (
        len(tokens) == 6
        and tokens[0].type == "IDENTIFIER"
        and tokens[1].type == "LPAREN"
        and tokens[2].type == "STRING"
        and tokens[3].type == "COMMA"
        and tokens[4].type == "STRING"
        and tokens[5].type == "RPAREN"
    ):
        return (
            "call",
            tokens[0].value,
            [
                ("literal", tokens[2].value),
                ("literal", tokens[4].value),
            ]
        )

    raise SyntaxError(f"Invalid value on line {line}")


def parse(source):
    statements = []
    lines = source.splitlines()
    index = 0

    while index < len(lines):
        current = lines[index]
        stripped = current.strip()
        line_number = index + 1

        if not stripped or stripped.startswith("#"):
            index += 1
            continue

        language_match = re.fullmatch(
            r"language\s+([A-Za-z_][A-Za-z0-9_]*)\s*\{",
            stripped
        )

        if language_match:
            language = language_match.group(1).lower()
            block = []
            opening_line = line_number
            index += 1

            while index < len(lines) and lines[index].strip() != "}":
                block.append(lines[index])
                index += 1

            if index >= len(lines):
                raise SyntaxError(
                    f"Unclosed language block on line {opening_line}"
                )

            statements.append(
                LanguageBlock(
                    language,
                    textwrap.dedent("\n".join(block)).strip("\n"),
                    opening_line
                )
            )

            index += 1
            continue

        tokens = tokenize(current)

        if not tokens:
            index += 1
            continue

        command = tokens[0]

        if command.type == "IDENTIFIER" and command.value == "say":
            value = parse_value(tokens[1:], line_number)
            statements.append(Say(value, line_number))

        elif command.type == "IDENTIFIER" and command.value == "let":
            if (
                len(tokens) < 4
                or tokens[1].type != "IDENTIFIER"
                or tokens[2].type != "EQUAL"
            ):
                raise SyntaxError(
                    f"Invalid variable declaration on line {line_number}"
                )

            name = tokens[1].value
            value = parse_value(tokens[3:], line_number)
            statements.append(Let(name, value, line_number))

        else:
            raise SyntaxError(
                f"Unknown instruction on line {line_number}: {stripped}"
            )

        index += 1

    return statements
