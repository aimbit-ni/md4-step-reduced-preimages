# Benchmarks: Portable C11 Step-Reduced MD4 Solvers (N32, N33, N35)

Standalone C11 (`-O3 -Wall -Wextra -Wpedantic -std=c11 -pthread`) exhaustive 1-word (`Q27`)
sweep solvers for `physical_no_feedforward` MD4 compression targets with standard IV.

## Algebraic Structure

All three solvers exploit the periodic 12-register binding family from `METHOD.md`,
leaving a single 32-bit free word `Q27` ($2^{32}$ domain, Poisson(1) expected hits per
fixed family/anchor, ~63.2% hit probability per $2^{32}$ sweep):

| Steps | Target registers | Binding family | Fixed before sweep | Swept word | Reconstructed words |
|---:|---|---|---|---|---|
| **32** | `(Q28, Q31, Q30, Q29)` | `Q12..14, Q16..18, Q20..22, Q24..26 = Q28` | `W0..W10`, `Q0..Q10` | `Q27` | `W11..W15`, `Q11, Q15, Q19, Q23` |
| **33** | `(Q32, Q31, Q30, Q29)` | `Q12..14, Q16..18, Q20..22, Q24..26 = Q29` | `W0..W6, W8..W10`, `Q0..Q6, Q28` | `Q27` | `W7, W11..W15`, `Q7..Q11, Q15, Q19, Q23` |
| **35** | `(Q32, Q31, Q34, Q33)` | `Q12..14, Q16..18, Q20..22, Q24..25 = 0`, `Q26 = anchor` | `W0..W2, W4..W6, W8..W10`, `Q0..Q2, Q28..Q30` | `Q27` | `W3, W7, W11..W15`, `Q3..Q11, Q15, Q19, Q23` |

For N35, `solve.py` defaults `--anchor` to `0x729b05a0` (`genomes/n35_single_anchor_v01.toml`)
and automatically tries deterministic fallback anchors (up to `--max-anchors 16`) if
the initial anchor has zero solutions in its $2^{32}$ domain.

## Measured Full-Domain Sweeps ($2^{32}$ Evaluations)

Measured on Apple M1 Max (10 CPUs: 8P + 2E, Apple clang 21.0.0, `-O3 -std=c11 -pthread`,
`--all` flag sweeping all `4,294,967,296` values of `Q27`):

| Steps | Target (`target_hex`) | Threads | Hits | Wall time (s) | Throughput |
|---:|---|---:|---:|---:|---:|
| 32 | `3758cdda792621e95566ba7ee1d2ca9c` | 1 | 1 | 4.383 | 980.02 M/s |
| 32 | `3758cdda792621e95566ba7ee1d2ca9c` | 8 | 1 | 0.889 | 4828.99 M/s |
| 32 | `3758cdda792621e95566ba7ee1d2ca9c` | 10 | 1 | 0.704 | 6104.61 M/s |
| 33 | `9aa0e6df37a5442955216c1136adf830` | 1 | 5 | 7.394 | 580.91 M/s |
| 33 | `9aa0e6df37a5442955216c1136adf830` | 8 | 5 | 1.442 | 2978.89 M/s |
| 33 | `9aa0e6df37a5442955216c1136adf830` | 10 | 5 | 1.404 | 3058.52 M/s |
| 35 | `3654c3f2f541d348b892b58fafbd8b52` | 1 | 1 | 11.653 | 368.58 M/s |
| 35 | `3654c3f2f541d348b892b58fafbd8b52` | 8 | 1 | 2.265 | 1896.10 M/s |
| 35 | `3654c3f2f541d348b892b58fafbd8b52` | 10 | 1 | 2.142 | 2005.13 M/s |

## First-Hit Solve Times (`solve.py`, 10 Threads)

Stopping on the first verified preimage (`evals` stops at the chunk containing the hit):

| Steps | Target (`target_hex`) | Origin | `q27` | Anchor | Evals | Wall time (s) |
|---:|---|---|---|---|---:|---:|
| 32 | `3758cdda792621e95566ba7ee1d2ca9c` | `Random(202609270432)` | `0xe0d98693` | — | 3,776,970,752 | 0.7076 |
| 33 | `9aa0e6df37a5442955216c1136adf830` | `Random(202609270833)` | `0x5ec6338e` | — | 1,593,835,520 | 0.4890 |
| 35 | `3654c3f2f541d348b892b58fafbd8b52` | `Random(202609270835)` | `0x07877b3d` | `0x729b05a0` | 130,023,424 | 0.0786 |
| 32 | `cca1881fcfc48d27b5d7a69528eccabf` | `Random(2026121520)` | — | — | 90,177,536 | 0.0199 |
| 33 | `7bba88411b31c20b02a31e549040e40e` | `Random(2026121530)` | — | — | 3,483,369,472 | 1.2262 |
| 35 | `574933abc097e063e0c16299d9d660db` | `Random(2026121550)` | — | `0x729b05a0` | 817,889,280 | 0.3565 |

All recovered blocks were independently verified with `verify.py --steps <N> --block <hex> --target <target>`
(including `N ± 1` step and 1-bit-flip negative controls).
