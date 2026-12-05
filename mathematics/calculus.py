
import shutil
import subprocess


JULIA_DERIVATIVE_SCRIPT = r'''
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


JULIA_INTEGRAL_SCRIPT = r'''
using Symbolics
using SymbolicIntegration

@variables x

expression_text = ARGS[1]
variable_name = ARGS[2]

if variable_name != "x"
    error("Currently, calculus_integral supports variable x.")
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

result = SymbolicIntegration.integrate(symbolic_expression, x)

if result === nothing
    error("Symbolic integration could not solve this expression.")
end

println(result, " + C")
'''


def _run_julia(script, expression, variable, operation, *extra_args):
    julia = shutil.which("julia")

    if julia is None:
        raise RuntimeError(
            "Julia was not found. Make sure Julia is installed "
            "and available in PATH."
        )

    result = subprocess.run(
        [
            julia,
            "--startup-file=no",
            "-e",
            script,
            str(expression),
            str(variable),
            *[str(arg) for arg in extra_args],
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    if result.returncode != 0:
        message = result.stderr.strip() or "Unknown Julia error"
        raise RuntimeError(
            f"{operation} failed: {message}"
        )

    return result.stdout.strip()


def calculus_derivative(expression, variable="x"):
    """Calculate a symbolic derivative using Julia and Symbolics."""

    print("[NEXUS] Calculating derivative...")

    return _run_julia(
        JULIA_DERIVATIVE_SCRIPT,
        expression,
        variable,
        "Symbolic differentiation",
    )


def calculus_integral(expression, variable="x"):
    """Calculate a symbolic indefinite integral using Julia."""

    print("[NEXUS] Calculating symbolic integral...")

    return _run_julia(
        JULIA_INTEGRAL_SCRIPT,
        expression,
        variable,
        "Symbolic integration",
    )

JULIA_LIMIT_SCRIPT = r'''
using Symbolics

@variables x

expression_text = ARGS[1]
variable_name = ARGS[2]
point = parse(Float64, ARGS[3])

if variable_name != "x"
    error("Currently, calculus_limit supports variable x.")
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

simplified = simplify(symbolic_expression)

result = substitute(
    simplified,
    Dict(x => point);
    fold=Val(true)
)

println(result)
'''


def calculus_limit(expression, variable="x", point=0):
    """Calculate a finite symbolic limit using Julia and Symbolics."""

    print("[NEXUS] Calculating symbolic limit...")

    return _run_julia(
        JULIA_LIMIT_SCRIPT,
        expression,
        variable,
        "Symbolic limit",
        point,
    )

