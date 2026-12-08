# validate

Written separately from the producer code and uses the standard library only; it imports nothing from src/ or scripts/.

- validate_extension.py [results dir] [output json]: recomputes all row gains, the primary drop and CI, the discordant-pair count, the mechanism mean and the secondary tables from per-row miss counts, then checks that planted corruptions are rejected.
- compare_rerun.py: compares the first run and a clean rerun value by value (tolerance 0, only `seconds` excluded).
