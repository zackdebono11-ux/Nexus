
import ast
import math
import operator


# Supported mathematical operations
BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
}

UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
}

FUNCTIONS = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "sqrt": math.sqrt,
    "log": math.log,
    "log10": math.log10,
    "exp": math.exp,
    "abs": abs,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
}


# Terminal colours (ANSI)
RESET = "\033[0m"
CYAN = "\033[96m"
YELLOW = "\033[93m"
GREY = "\033[90m"
WHITE = "\033[97m"


def evaluate(node, x):
    """Safely evaluate a mathematical expression."""

    if isinstance(node, ast.Expression):
        return evaluate(node.body, x)

    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Only numeric constants are supported.")

    if isinstance(node, ast.Name):
        if node.id == "x":
            return x
        if node.id in CONSTANTS:
            return CONSTANTS[node.id]
        raise ValueError(f"Unknown mathematical symbol: {node.id}")

    if isinstance(node, ast.BinOp):
        operation = BINARY_OPERATORS.get(type(node.op))
        if operation is None:
            raise ValueError("Unsupported mathematical operator.")

        left = evaluate(node.left, x)
        right = evaluate(node.right, x)
        return operation(left, right)

    if isinstance(node, ast.UnaryOp):
        operation = UNARY_OPERATORS.get(type(node.op))
        if operation is None:
            raise ValueError("Unsupported unary operator.")

        return operation(evaluate(node.operand, x))

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name):
            raise ValueError("Invalid function call.")

        function = FUNCTIONS.get(node.func.id)
        if function is None:
            raise ValueError(
                f"Unsupported mathematical function: {node.func.id}"
            )

        if node.keywords:
            raise ValueError("Named arguments are not supported.")

        arguments = [evaluate(arg, x) for arg in node.args]
        return function(*arguments)

    raise ValueError("Invalid mathematical expression.")


def calculate(expression, x):
    """Calculate an expression for a given x value."""

    expression = expression.replace("^", "**")

    try:
        tree = ast.parse(expression, mode="eval")
        result = evaluate(tree, x)

        if isinstance(result, complex):
            return None

        result = float(result)

        if not math.isfinite(result):
            return None

        return result

    except (ValueError, TypeError, ZeroDivisionError, OverflowError):
        return None


def format_pi(value):
    """Format multiples of pi/2 using π notation."""

    multiple = value / (math.pi / 2)
    rounded = round(multiple)

    if abs(multiple - rounded) > 0.0001:
        return f"{value:.2f}"

    if rounded == 0:
        return "0"

    sign = "-" if rounded < 0 else ""
    number = abs(rounded)

    if number == 1:
        return sign + "π"

    if number == 2:
        return sign + "2π"

    if number % 2 == 0:
        return sign + f"{number // 2}π"

    return sign + f"{number}π/2"


def format_number(value):
    if abs(value) < 0.000001:
        return "0"
    return f"{value:.2f}"


def plot_function(
    expression,
    x_min=-2 * math.pi,
    x_max=2 * math.pi,
    width=73,
    height=21
):
    """Draw a coloured mathematical graph in the terminal."""

    if x_min >= x_max:
        raise ValueError("x_min must be smaller than x_max.")

    if width < 20 or height < 8:
        raise ValueError("Graph dimensions are too small.")

    # Sample the function
    samples = []

    for column in range(width):
        x = x_min + (x_max - x_min) * column / (width - 1)
        y = calculate(expression, x)
        samples.append((x, y))

    valid_y = [
        y for _, y in samples
        if y is not None
    ]

    if not valid_y:
        raise ValueError("The expression has no valid points to plot.")

    # Automatically choose the vertical range
    y_min = min(valid_y)
    y_max = max(valid_y)

    if abs(y_max - y_min) < 0.000001:
        y_min -= 1
        y_max += 1
    else:
        padding = (y_max - y_min) * 0.12
        y_min -= padding
        y_max += padding

    # Include the horizontal axis when possible
    y_min = min(y_min, 0)
    y_max = max(y_max, 0)

    canvas = [
        [" " for _ in range(width)]
        for _ in range(height)
    ]

    def y_to_row(y):
        return round(
            (y_max - y) / (y_max - y_min) * (height - 1)
        )

    def x_to_column(x):
        return round(
            (x - x_min) / (x_max - x_min) * (width - 1)
        )

    # Horizontal grid lines
    for row in range(height):
        if row % max(1, height // 4) == 0:
            for column in range(width):
                canvas[row][column] = "·"

    # Vertical grid lines and π labels
    tick_columns = []

    for index in range(9):
        x = x_min + (x_max - x_min) * index / 8
        column = x_to_column(x)
        tick_columns.append(column)

        for row in range(height):
            canvas[row][column] = "┆"

    # Horizontal axis
    if y_min <= 0 <= y_max:
        axis_row = y_to_row(0)

        for column in range(width):
            canvas[axis_row][column] = "─"

    # Vertical axis
    if x_min <= 0 <= x_max:
        axis_column = x_to_column(0)

        for row in range(height):
            canvas[row][axis_column] = "│"

    # Axis intersection
    if x_min <= 0 <= x_max and y_min <= 0 <= y_max:
        canvas[y_to_row(0)][x_to_column(0)] = "┼"

    # Draw the curve
    curve_positions = set()
    point_positions = set()

    for column, (x, y) in enumerate(samples):
        if y is None:
            continue

        row = y_to_row(y)

        if 0 <= row < height:
            canvas[row][column] = "●"
            curve_positions.add((row, column))

    # Highlight points at the nine x-axis tick positions
    for column in tick_columns:
        x, y = samples[column]

        if y is not None:
            row = y_to_row(y)

            if 0 <= row < height:
                canvas[row][column] = "◆"
                point_positions.add((row, column))

    # Print graph title
    print()
    print(f"  NEXUS GRAPH: y = {expression}")
    print(f"  X: {format_number(x_min)} to {format_number(x_max)}")
    print()

    # Print graph with y-axis labels and colours
    label_width = 8

    for row in range(height):
        y_value = y_max - (
            row / (height - 1)
        ) * (y_max - y_min)

        if row == 0 or row == height - 1 or row == height // 2:
            label = format_number(y_value)
        else:
            label = ""

        line = f"{label:>{label_width}} "

        for column in range(width):
            char = canvas[row][column]

            if (row, column) in point_positions:
                line += YELLOW + char + RESET
            elif (row, column) in curve_positions:
                line += CYAN + char + RESET
            elif char in ("─", "│", "┼"):
                line += WHITE + char + RESET
            else:
                line += GREY + char + RESET

        print(line)

    # Print x-axis labels
    label_line = [" " for _ in range(width)]

    for index, column in enumerate(tick_columns):
        x = x_min + (x_max - x_min) * index / 8
        label = format_pi(x)

        start = max(
            0,
            min(width - len(label), column - len(label) // 2)
        )

        for offset, char in enumerate(label):
            label_line[start + offset] = char

    print(" " * (label_width + 1) + "".join(label_line))

    print()
    print(
        GREY
        + "  ◆ Highlighted sample points    ● Curve"
        + RESET
    )
    print()
