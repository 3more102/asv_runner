Resolve benchmark IDs consistently with discovery when `benchmark_name` renames a
function or method. A direct Python-path lookup no longer runs a different
benchmark or accepts the renamed callable's old ID.
