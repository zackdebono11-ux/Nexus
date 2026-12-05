
import math
import os
import subprocess
from pathlib import Path


class GraphExpression:
    """A small symbolic expression for NEXUS 3D graphs."""

    def __init__(self, expression):
        self.expression = str(expression)

    @staticmethod
    def convert(value):
        if isinstance(value, GraphExpression):
            return value.expression
        if isinstance(value, (int, float)):
            return repr(value)
        raise TypeError("Unsupported graph expression value.")

    def _binary(self, other, operator):
        right = self.convert(other)
        return GraphExpression(
            f"({self.expression} {operator} {right})"
        )

    def __add__(self, other):
        return self._binary(other, "+")

    def __radd__(self, other):
        return GraphExpression(self.convert(other))._binary(self, "+")

    def __sub__(self, other):
        return self._binary(other, "-")

    def __rsub__(self, other):
        return GraphExpression(self.convert(other))._binary(self, "-")

    def __mul__(self, other):
        return self._binary(other, "*")

    def __rmul__(self, other):
        return self.__mul__(other)

    def __truediv__(self, other):
        return self._binary(other, "/")

    def __rtruediv__(self, other):
        return GraphExpression(self.convert(other))._binary(self, "/")

    def __pow__(self, other):
        return self._binary(other, "^")

    def __rpow__(self, other):
        return GraphExpression(self.convert(other))._binary(self, "^")

    def __neg__(self):
        return GraphExpression(f"(-{self.expression})")

    def __pos__(self):
        return self

    def __repr__(self):
        return self.expression


# Symbolic graph coordinates.
x = GraphExpression("x")
y = GraphExpression("y")


def _function(name, value):
    if isinstance(value, GraphExpression):
        return GraphExpression(f"{name}({value.expression})")

    return getattr(math, name)(value)


def sin(value):
    return _function("sin", value)


def cos(value):
    return _function("cos", value)


def tan(value):
    return _function("tan", value)


def sqrt(value):
    return _function("sqrt", value)


def log(value):
    return _function("log", value)


def exp(value):
    return _function("exp", value)


def launch_3d_graph(z):
    """Launch the NEXUS 3D engine with a mathematical surface."""

    expression = GraphExpression.convert(z)

    project_root = Path(__file__).resolve().parent.parent
    engine = project_root / "engine3d" / "target" / "debug" / "engine3d.exe"

    if not engine.exists():
        raise FileNotFoundError(
            "NEXUS 3D Engine was not found. Build it first with cargo build."
        )

    environment = os.environ.copy()
    environment["NEXUS_GRAPH_EQUATION"] = expression

    print(f"[NEXUS 3D] Launching surface: z = {expression}")

    return subprocess.run(
        [str(engine)],
        cwd=str(project_root),
        env=environment,
        check=False,
    )
