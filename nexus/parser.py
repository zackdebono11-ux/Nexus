
import textwrap
import re
from dataclasses import dataclass

from .lexer import tokenize


@dataclass
class PlayGraph:
    expression: str
    tempo: int
    line: int


@dataclass
class Share:
    name: str
    line: int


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
class Graph:
    expression: str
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

    # General function calls with comma-separated arguments.
    if (
        len(tokens) >= 3
        and tokens[0].type == "IDENTIFIER"
        and tokens[1].type == "LPAREN"
        and tokens[-1].type == "RPAREN"
    ):
        inner = tokens[2:-1]

        if not inner:
            return ("call", tokens[0].value, [])

        argument_tokens = []
        arguments = []
        depth = 0

        for token in inner:
            if token.type == "LPAREN":
                depth += 1
            elif token.type == "RPAREN":
                depth -= 1

            if token.type == "COMMA" and depth == 0:
                if not argument_tokens:
                    raise SyntaxError(
                        f"Empty function argument on line {line}"
                    )

                arguments.append(
                    parse_value(argument_tokens, line)
                )
                argument_tokens = []
            else:
                argument_tokens.append(token)

        if not argument_tokens:
            raise SyntaxError(
                f"Empty function argument on line {line}"
            )

        arguments.append(parse_value(argument_tokens, line))

        return ("call", tokens[0].value, arguments)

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

        # Play graph statements
        audio_match = re.fullmatch(
            r"play_graph\s+(.+?)\s+tempo\s+(\d+)",
            stripped
        )

        if audio_match:
            expression = audio_match.group(1).strip()
            tempo = int(audio_match.group(2))

            statements.append(
                PlayGraph(expression, tempo, line_number)
            )

            index += 1
            continue

        audio_match = re.fullmatch(
            r"play_graph\s+(.+)",
            stripped
        )

        if audio_match:
            expression = audio_match.group(1).strip()

            statements.append(
                PlayGraph(expression, 120, line_number)
            )

            index += 1
            continue

        # Graph statements
        graph_match = re.fullmatch(
            r"graph\s+(.+)",
            stripped
        )

        if graph_match:
            expression = graph_match.group(1).strip()

            statements.append(
                Graph(expression, line_number)
            )

            index += 1
            continue

        # Language blocks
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

        # Normal NEXUS statements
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

        elif command.type == "IDENTIFIER" and command.value == "share":
            if (
                len(tokens) != 2
                or tokens[1].type != "IDENTIFIER"
            ):
                raise SyntaxError(
                    f"Invalid share instruction on line {line_number}"
                )

            statements.append(
                Share(tokens[1].value, line_number)
            )

        else:
            raise SyntaxError(
                f"Unknown instruction on line {line_number}: {stripped}"
            )

        index += 1

    return statements
