
using Pkg

packages = [
    "Symbolics",
    "SymbolicIntegration",
    "JSON"
]

println("====================================")
println("   NEXUS JULIA PACKAGE INSTALLER")
println("====================================")

for package in packages
    println("\nInstalling or checking ", package, "...")
    Pkg.add(package)
end

println("\nAll NEXUS Julia packages are ready!")
println("NEXUS_JULIA_OK")
