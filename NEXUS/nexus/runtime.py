
from .parser import Say, Let, LanguageBlock
from .executor import execute_language
from mathematics.calculus import calculus_derivative


class NexusRuntime:
    def __init__(self):
        self.variables = {}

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

            elif isinstance(statement, Say):
                value = self.get_value(
                    statement.value,
                    statement.line
                )
                print(value)

            elif isinstance(statement, LanguageBlock):
                try:
                    execute_language(
                        statement.language,
                        statement.code
                    )
                except Exception as error:
                    raise RuntimeError(
                        f"Language block error on line "
                        f"{statement.line}: {error}"
                    ) from error
