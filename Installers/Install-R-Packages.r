
cat("====================================\n")
cat("     NEXUS R PACKAGE INSTALLER\n")
cat("====================================\n\n")

if (!requireNamespace("jsonlite", quietly = TRUE)) {
    cat("Installing jsonlite...\n")

    install.packages(
        "jsonlite",
        repos = "https://cloud.r-project.org"
    )
} else {
    cat("jsonlite is already installed.\n")
}

if (!requireNamespace("jsonlite", quietly = TRUE)) {
    stop("ERROR: jsonlite installation failed.")
}

cat("\nAll NEXUS R packages are ready!\n")
cat("NEXUS_R_OK\n")
