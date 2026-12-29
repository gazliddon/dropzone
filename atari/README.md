# Atari 8-bit project

Run the [two-port build](../README.md) from the repository root. The boot loader loads 140 sectors at $2A00. Game code begins 12 sectors into this region. A second read takes 150 sectors starting at 191 into $7000. The unpatched image covers $3000 through $BAFF. At $2C40 a keyboard test can change six bytes before restarting.

The [comparison report](Comparison.md) documents the first transfer pass. Readability rose from 42.7 to 46.7 across the pass. The shared dispatcher and render tests cover specific behaviours. Handler names inferred by dispatch order still require live confirmation.
