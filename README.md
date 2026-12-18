# Preimages for Step-Reduced MD4: 17 to 40 Steps

Verified preimages for the step-reduced MD4 compression function (**17–40 steps**, up to **83.33%**)
and for step-reduced **padded full-hash MD4 up to 40 steps** (two-block, 119-byte messages,
standard RFC 1320 Merkle–Damgård padding), together with standalone portable C11/NEON solvers
and a zero-dependency Python 3 verifier:

```bash
python3 verify.py
```

`verify.py` self-tests against all **7 RFC 1320 Appendix A.5 test vectors** at 48 steps,
verifies all **35 compression-function preimages** in [`preimages.json`](preimages.json)
and all **3 padded full-hash preimages** in [`padded_preimages.json`](padded_preimages.json)
(**38/38 total**), and checks `N ± 1` step and 1-bit-flip negative controls for every entry.

## Summary of Results

### Compression function (`md4-compress`, 17–40 steps)

One raw 64-byte block, standard MD4 IV (`0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476`),
no padding, no feed-forward, physical `(A, B, C, D)` register order (see
[Target Conventions](#target-conventions) below; note that at `N = 40`, `40 % 4 == 0`, so physical
and rolling register layouts coincide).

| Steps | Targets solved | Blocks in `preimages.json` | Target origin | Method |
|---|---:|---:|---|---|
| 17–29 | 1 per step | 13 | Reachable (`seed=20260830`) | Bit-exact SAT (CaDiCaL 1.5.3) |
| 30 | 1 | 1 | Reachable (`seed=20260830`) | Bit-exact SAT (CaDiCaL 1.0.3) |
| 31 | 1 | 1 | Reachable (`seed=20260830`) | 15-pivot Q-state AIG bit-lift (Kissat 4.0.4) |
| **32** | **3 / 3** | 5 | Uniform 128-bit (`Random(202609270432 + 1000*t)`) | Register group `Q12..26 = Q28` + exact 1-word sweep (`Q27`) |
| **33** | 1 | 5 | Uniform 128-bit (`Random(202609270833)`) | Register group `Q12..26 = Q29` + exact 1-word sweep (`Q27`) |
| **34** | 1 | 1 | Uniform 128-bit (`Random(202609270834)`) | Register group `Q12..26 = Q31` + 4-word reduced CNF (CaDiCaL) |
| **35** | 1 | 1 | Uniform 128-bit (`Random(202609270835)`) | `Q12..25 = 0`, `Q26 = 0x729b05a0` + exact 1-word sweep (`Q27`) |
| **36** | 1 | 1 | Uniform 128-bit (`Random(202609270836)`) | Shifted group `M+4 = c` (`Q16..30 = 0x00000001`) + borrow bit-DP (`Q31` sweep) |
| **37** | 1 | 1 | Uniform 128-bit (`Random(202609270837)`) | Shifted group `M+4 = c` (`Q16..30 = 0x00000001`) + borrow bit-DP (`Q31` sweep) |
| **38** | 1 | 1 | Uniform 128-bit (`Random(202609270838)`) | Shifted group `M+4 = c` (`Q16..30 = 0x3c6ef373`) + borrow bit-DP (`Q31` sweep) |
| **39** | **20 / 20** (+1 seeded) | 1 | Uniform 128-bit (`Random(202609270839)`, 20 random `Random(202612130039 + i)`) | Shifted group `M+4 = c` + 5-step Kogge–Stone borrow bit-DP (`Q31` sweep, NEON) |
| **40** | **4 / 4** (+9 `rolling_with_feedforward`) | **4** | Random `SHA-256`-derived 128-bit (`md4-phys-n40-0..3`) | Round-1 10-binding family `G40W` (`solver/md4_n40.c`, $2^{32.0}$ sweep, `0.025–4.740 s` 8T) |

Notes on runtime and reproducibility:
- Original discovery runs (2026-09-27, 1 thread on Intel Xeon E5-2650 v2): N32 11.9–12.2 s per target (full $2^{32}$ domain), N33 20.87 s, N34 3.52 s SAT (0.42 s encode), N35 27.52 s (full $2^{32}$ domain).
- Local reproduction on Apple Silicon (1 thread, original generated C): N32 6.7–7.1 s per target, N33 17.9 s, N34 48.2 s (CaDiCaL 1.5.3), N35 28.5 s.
- Portable C11 solvers in [`solver/`](solver/) on Apple M1 Max:
  - **N32, N33, N35** (`md4_solve`, full $2^{32}$ domain): N32 4.38 s (1T) / 0.70 s (10T), N33 7.39 s (1T) / 1.40 s (10T), N35 11.65 s (1T) / 2.14 s (10T).
  - **N36–N39** (`solver/solver_n36_39.c`, ARM64 NEON): `preimages.json` hits solved in **6.21 s – 56.09 s** (4T), and a **20-target random N39 benchmark** solved **20/20 (100%)** on 8T in **4.56 s median / 5.96 s mean / 28.55 s max** (`422 M–738 M Q31/s`; `31.62 s` median on 5 targets at 1T).
  - **N40 compression** (`solver/md4_n40.c`, `G40W`, $2^{32.0}$ work): **4/4** random `physical_no_feedforward` targets solved on Apple M1 Max 8T in **`0.025 s, 1.699 s, 2.984 s, 4.740 s`** (plus 9/9 `rolling_with_feedforward` targets in `1.2–15.9 s`, `4.26 s` median on 4T).
  - **N40 padded full hash** (`solver/md4_n40.c`, `G40W` + `Q10=0, Q14=0x001db800`, 4-lane NEON, $2^{40}$ work): **2/2** random 119-byte targets solved on Apple M1 Max in **`35.645 s`** (8T, `6.15B/s`) and **`82.314 s`** (6T, `5.40B/s`); see [`logs/BENCHMARKS.md`](logs/BENCHMARKS.md).
- Every block for N17–N31 is bytewise distinct from the `seed=20260830` source block used to generate its target. Targets for N32–N40 were drawn directly as uniform/random 128-bit targets without a source block.

### Comparison at 39–40 Steps (`md4-compress`)

| Work | Steps | Method / Solver | Targets | Solve Rate | Avg / Median Time | Max Time |
|---|---:|---|---|---:|---:|---:|
| Semenov et al. (LMCS 2020, Table 8, `rho_1`) | 39 | MiniSAT 2.2 (SAT, CPU) | 500 random 128-bit | 65% | 12 s mean | 80 s |
| Semenov et al. (LMCS 2020, Table 8, `rho_2`) | 39 | MiniSAT 2.2 (SAT, CPU) | 500 random 128-bit | 75% | 46 s mean | 250 s |
| **This repository (`solver_n36_39.c`)** | 39 | Algebraic `M+4=c` + Kogge–Stone bit-DP (C11 + NEON, M1 Max 8T) | 20 random 128-bit | **100% (20/20)** | **5.96 s mean / 4.56 s median** | **28.55 s** |
| **This repository (`md4_n40.c`)** | **40** | Round-1 10-binding family `G40W` ($2^{32.0}$ sweep, C11, M1 Max 8T) | 4 random 128-bit (`phys`) | **100% (4/4)** | **2.36 s mean / 2.34 s median** | **4.74 s** |

## Standalone C11 Solvers (N32, N33, N35, N36–N40)

[`solve.py`](solve.py) compiles [`solver/`](solver/) automatically (`-O3 -Wall -Wextra -Wpedantic -std=c11 -pthread`, zero external dependencies) and verifies every recovered block against [`verify.py`](verify.py) (including `N ± 1` and 1-bit-flip negative controls; `--mode physical|rolling` is supported for `N = 36..39`):

```bash
python3 solve.py --steps 32 3758cdda792621e95566ba7ee1d2ca9c
python3 solve.py --steps 33 9aa0e6df37a5442955216c1136adf830
python3 solve.py --steps 35 3654c3f2f541d348b892b58fafbd8b52
python3 solve.py --steps 39 b72233e2e8acad8cfef6ea69f736b5e0 --mode physical
```

For **40-step MD4** (both 64-byte compression and 119-byte 2-block padded full hash), build and run `solver/md4_n40`:

```bash
make -C solver all test
./solver/md4_n40 compress_phys 40 a079c1d444455fe6a260894a219779b4 8 60 1
./solver/md4_n40 compress_ff   40 e72d1e0c7efca910c1393b394958cbb1 8 60 1
./solver/md4_n40 padded119     40 fa3784d9826a66a26675838b630fa423 8 180 1
```

### Padded full hash (`md4-padded`, 35 and 40 steps)

| Steps | Message length | Target (`target_hex`) | Convention | Origin / measured time |
|---|---:|---|---|---|
| **35** | 119 bytes (2 blocks) | `1b3369935496ee904dec4eed88dbd35b` | `rolling_with_feedforward` | Deterministic target 0 (`469.64 s`, $1.68\times 10^9$ counted work) |
| **40** | 119 bytes (2 blocks) | `fa3784d9826a66a26675838b630fa423` | `rolling_with_feedforward` | Random `SHA-256` target `md4-padded-n40-0` (`md4_n40.c` NEON, 8T: **`35.645 s`**, `6.15B/s`) |
| **40** | 119 bytes (2 blocks) | `e8b031427b7a4a86dc504146c1a08360` | `rolling_with_feedforward` | Random `SHA-256` target `md4-padded-n40-1` (`md4_n40.c` NEON, 6T: **`82.314 s`**, `5.40B/s`) |

## Target Conventions

When MD4 is truncated to `N` steps (`N < 48`), two conventions exist in the literature and
in tooling depending on whether registers are kept in their **physical RFC 1320 slots**
or **rotated at every step**, and whether **feed-forward** is added. They agree at `N = 48`
(and whenever `N ≡ 0 (mod 4)` for register ordering, including `N = 40`), and differ otherwise:

1. **`physical_no_feedforward`** (used in `preimages.json`):
   - One raw 64-byte block, no padding, no feed-forward.
   - Step `i` (`0 <= i < N`) writes physical register `A` (`i % 4 == 0`), `D` (`1`), `C` (`2`), or `B` (`3`).
   - Output is little-endian `(A, B, C, D)` immediately after step `N - 1`.
   - At `N = 35` (`35 % 4 == 3`), `(A, B, C, D) = (Q_{32}, Q_{31}, Q_{34}, Q_{33})`.
   - At `N = 39` (`39 % 4 == 3`), `(A, B, C, D) = (Q_{36}, Q_{35}, Q_{38}, Q_{37})`.
   - At `N = 40` (`40 % 4 == 0`), `(A, B, C, D) = (Q_{36}, Q_{39}, Q_{38}, Q_{37})`.
2. **`rolling_with_feedforward`** (used in `padded_preimages.json`):
   - Standard RFC 1320 Merkle–Damgård padding (`0x80`, zero bytes, 64-bit little-endian bit length) and standard IV.
   - Every compression is truncated to `N` steps using the rolling update `(a, d, c, b) = (d, c, b, t)`, so `b` always holds the most recently computed register `Q_i`.
   - Feed-forward (`cv[j] += reg[j] mod 2^32`) is applied after every 64-byte block.
   - At `N = 35`, the pre-feed-forward rolling state is `(a, b, c, d) = (Q_{31}, Q_{34}, Q_{33}, Q_{32})`.
   - At `N = 40`, the pre-feed-forward rolling state is `(a, b, c, d) = (Q_{36}, Q_{39}, Q_{38}, Q_{37})`, identical to the physical register layout.
   - More generally, at any `N`, the pre-feed-forward rolling state is `(Q_{N-4}, Q_{N-1}, Q_{N-2}, Q_{N-3})`.

`verify.py` implements and documents both conventions explicitly, self-tests both at 48
steps against all 7 RFC 1320 Appendix A.5 vectors, and checks each JSON file under its
declared convention.

## Notes

- Compression preimages reach **40 steps (83.33%)** (`4/4` random `physical_no_feedforward` targets in `0.025–4.740 s` on 8T CPU, plus `9/9` `rolling_with_feedforward` targets; `20/20` random targets at `N = 39` in `4.56 s` median). Padded full-hash preimages also reach **40 steps (83.33%)** (`2/2` random 119-byte targets in `35.6 s` and `82.3 s` on CPU). `N = 41+` remains open.
- Technical derivations for the register-group families, `M+4 = c` Kogge–Stone borrow DP, `G40W` 10-binding Round-1 family, and two-block padded constructions are in [`METHOD.md`](METHOD.md).

## Files

- [`verify.py`](verify.py) — zero-dependency RFC 1320 MD4 verifier + negative controls
- [`solve.py`](solve.py) — CLI wrapper for the standalone N32/N33/N35 and N36–N39 C11 solvers with reference verification
- [`solver/`](solver/) — standalone portable C11/NEON solvers (`Makefile`, `main.c`, `md4_ref.c`, `solver_n{32,33,35}.c`, `solver_n36_39.c`, `md4_n40.c`)
- [`logs/BENCHMARKS.md`](logs/BENCHMARKS.md) — reproducible timings, throughput, and algebraic summary
- [`preimages.json`](preimages.json) — 35 verified compression-function preimages (N17–N40)
- [`padded_preimages.json`](padded_preimages.json) — 3 verified 119-byte padded preimages (N35, N40)
- [`genomes/`](genomes/) — binding genomes for N32–N35 compression
- [`METHOD.md`](METHOD.md) — algebraic derivation and method description
- [`LICENSE`](LICENSE) — MIT License (Nikolaos Ioannidis)

## Citation

```bibtex
@misc{ioannidis2026md4,
  title={Preimages for Step-Reduced {MD4}: 17 to 40 Steps},
  author={Ioannidis, Nikolaos},
  year={2026},
  publisher={GitHub},
  howpublished={\url{https://github.com/aimbit-ni/md4-step-reduced-preimages}},
}
```

## License

MIT, see [`LICENSE`](LICENSE).
