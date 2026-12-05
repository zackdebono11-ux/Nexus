
library(jsonlite)

cat("Testing jsonlite...\n")

result <- fromJSON('{"n":42}')

stopifnot(result$n == 42)

cat("NEXUS_R_OK\n")
