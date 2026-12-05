
from mathematics.audio import play_graph

from .parser import (
    Say,
    Let,
    LanguageBlock,
    Share,
    Graph,
    PlayGraph,
)

from .executor import execute_language
from .shared import SharedVariables

from mathematics.calculus import (
    calculus_derivative,
    calculus_integral,
    calculus_limit,
)

from mathematics.graph import plot_function

class NexusRuntime:
    def __init__(self):
        self.variables = {}
        self.shared = SharedVariables()

    def get_value(self, expression, line):
        kind = expression[0]

        if kind == "literal":
            return expression[1]

        if kind == "variable":
            name = expression[1]

            if name not in self.variables:
                raise NameError(
                    f"Undefined variable '{name}' on line {line}"
                )

            return self.variables[name]

        if kind == "call":
            function_name = expression[1]

            arguments = [
                self.get_value(argument, line)
                for argument in expression[2]
            ]

            if function_name == "calculus_derivative":
                return calculus_derivative(*arguments)

            if function_name == "calculus_integral":
                return calculus_integral(*arguments)

            if function_name == "calculus_limit":
                return calculus_limit(*arguments)

            raise NameError(
                f"Unknown NEXUS function: {function_name}"
            )

        raise RuntimeError("Unknown expression type")

    def execute(self, statements):
        for statement in statements:

            if isinstance(statement, Let):
                self.variables[statement.name] = self.get_value(
                    statement.value,
                    statement.line
                )

            elif isinstance(statement, Share):
                name = statement.name

                if name not in self.variables:
                    raise NameError(
                        f"Cannot share undefined variable '{name}' "
                        f"on line {statement.line}"
                    )

                self.shared.share(
                    name,
                    self.variables[name]
                )

            elif isinstance(statement, Say):
                value = self.get_value(
                    statement.value,
                    statement.line
                )
                print(value)

            elif isinstance(statement, Graph):
                try:
                    plot_function(statement.expression)
                except Exception as error:
                    raise RuntimeError(
                        f"Graph error on line {statement.line}: {error}"
                    ) from error

            elif isinstance(statement, PlayGraph):
                try:
                    play_graph(
                        statement.expression,
                        tempo=statement.tempo
                    )
                except Exception as error:
                    raise RuntimeError(
                        f"Audio error on line {statement.line}: {error}"
                    ) from error

            elif isinstance(statement, LanguageBlock):
                try:
                    execute_language(
                        statement.language,
                        statement.code,
                        self.shared.get_file_path()
                    )
                except Exception as error:
                    raise RuntimeError(
                        f"Language block error on line "
                        f"{statement.line}: {error}"
                    ) from error