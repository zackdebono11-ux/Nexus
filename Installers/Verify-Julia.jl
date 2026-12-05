
using Symbolics
using SymbolicIntegration
using JSON

println("Testing Symbolics...")

@variables x
derivative = expand_derivatives(Differential(x)(x^2))
println("Derivative: ", derivative)

println("Testing JSON...")

parsed = JSON.parse("""{"n":42}""")
@assert parsed["n"] == 42

println("NEXUS_JULIA_OK")
