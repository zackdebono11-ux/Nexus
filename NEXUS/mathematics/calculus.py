
import shutil
import subprocess


JULIA_SCRIPT = r'''
using Symbolics

@variables x

expression_text = ARGS[1]
variable_name = ARGS[2]

if variable_name != "x"
    error("Currently, calculus_derivative supports variable x.")
end

parsed = Meta.parse(expression_text)

allowed_operators = Set([
    :+, :-, :*, :/, :^,
    :sin, :cos, :tan,
    :sqrt, :log, :exp, :abs
])

function valid_expression(ex)
    if ex isa Number
        return true
    elseif ex isa Symbol
        return ex in (:x, :pi, :π)
    elseif ex isa Expr && ex.head == :call
        operator = ex.args[1]

        if !(operator isa Symbol && operator in allowed_operators)
            return false
        end

        return all(valid_expression, ex.args[2:end])
    end

    return false
end

if !valid_expression(parsed)
    error("Expression contains unsupported mathematics.")
end

symbolic_expression = Core.eval(Main, parsed)

result = expand_derivatives(
    Differential(x)(symbolic_expression)
)

println(result)
'''


def calculus_derivative(expression, variable="x"):
    """Calculate a symbolic derivative using Julia and Symbolics."""

    julia = shutil.which("julia")

    if julia is None:
        raise RuntimeError(
            "Julia was not found. Make sure Julia is installed "
            "and available in PATH."
        )

    print("[NEXUS] Calculating derivative...")

    result = subprocess.run(
        [
            julia,
            "--startup-file=no",
            "-e",
            JULIA_SCRIPT,
            str(expression),
            str(variable),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode != 0:
        message = result.stderr.strip() or "Unknown Julia error"
        raise RuntimeError(
            f"Symbolic differentiation failed: {message}"
        )

    return result.stdout.strip()
