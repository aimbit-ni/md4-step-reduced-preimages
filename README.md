# Preimages for Step-Reduced MD4

Verified preimages and portable C11/NEON CPU solvers (Linux `x86_64` / `arm64`, macOS, Windows WSL2) for step-reduced MD4 across three distinct settings:

1. **1-block unpadded compression (`md4-compress`, 64 B):** 17–45 steps (**93.75%** of 48 steps).
2. **1-block padded full hash (`padded_full_hash`, 55 B, RFC 1320):** 40 steps (**83.33%** of 48 steps).
3. **2-block padded full hash (`padded_full_hash`, 119 B, RFC 1320):** 35, 40, 44, and 45 steps (**93.75%** of 48 steps).

## Quickstart (Verify & Solve Live on Your Own Target)

Requires only `python3` (standard library) and a C11 compiler (`cc`, `gcc`, or `clang`). `solve.py` compiles into `/tmp` (never writing binaries into the repo) and verifies every recovered preimage against `verify.py` (`N ± 1` and 1-bit-flip negative controls).

```bash
# Verify all 7 RFC 1320 Appendix A.5 vectors + all 149 stored preimages (< 0.1 s)
python3 -B verify.py

# Solve LIVE on your own string or fresh OS randomness
python3 -B solve.py --steps 44 --target-text "your-own-test-2026"             # 44/48 compression (~1.4 s med, 8T)
python3 -B solve.py --steps 39 --random --mode physical                       # 39/48 compression (~2.6 s med, 8T)
python3 -B solve.py --setting 1blk-padded --steps 40 --target-text "my-test"  # 40/48 55 B padded full hash (~142 s med, 8T)
python3 -B solve.py --setting 2blk-padded --steps 44 --target-text "my-test"  # 44/48 119 B padded full hash (~264 s med, 8T)
```

`verify.py` self-tests against all **7 RFC 1320 Appendix A.5 test vectors** at 48 steps, verifies all **117 compression-function preimages** in [`preimages.json`](preimages.json) (covering every single step `N = 17..45`, with zero SAT at `N >= 32`) and all **32 padded full-hash preimages** in [`padded_preimages.json`](padded_preimages.json) (**149/149 total**), and checks `N ± 1` step and 1-bit-flip negative controls for every entry.

## Unified Apple M1 Max Benchmark (`5/5` Identical Random Targets)

Every primary C11 solver is benchmarked on the identical pre-committed 5-target set `T_i = SHA-256("iacr-2026-bench-i")[:16]` (`i = 0..4`) on Apple M1 Max (8 threads, ARM64 NEON, `clang -O3 -std=c11 -pthread`), with all recovered preimages archived and verified in `preimages.json` and `padded_preimages.json`:

| Setting | Steps | Published Baseline | Primary C11 Solver | Threads | Solved | Median CPU Time (Min–Max) |
|---|---:|---|---|---:|---:|---|
| 1-block unpadded (`64 B`) | 39 / 48 | Semenov et al. (MiniSAT): 65–75%, 12–46 s | [`solver/solver_n36_39.c`](solver/solver_n36_39.c) | 8T | **5 / 5** | **`2.63 s` med** (`0.48–5.47 s`) |
| 1-block unpadded (`64 B`) | 40 / 48 | — | [`solver/md4_n40.c`](solver/md4_n40.c) (`G40W`) | 8T | **5 / 5** | **`1.17 s` med** (`0.04–8.12 s`) |
| 1-block unpadded (`64 B`) | 41–43 / 48 | — | [`solver/md4_g44w.c`](solver/md4_g44w.c) (`G44W`) | 8T | **15 / 15** (`5/5` each) | **`1.59 s`, `1.96 s`, `3.82 s` med** |
| 1-block unpadded (`64 B`) | **44 / 48** | — | [`solver/md4_g44w.c`](solver/md4_g44w.c) (`phys` / `roll`) | 8T | **5 / 5** + **5 / 5** | **`1.42 s` / `2.99 s` med** |
| 1-block unpadded (`64 B`) | **45 / 48** | — | [`solver/md4_g45w.c`](solver/md4_g45w.c) (`G45W-MITM`) | 8T | **5 / 5** | **`104.48 s` med** (`68.99–411.06 s`) |
| 1-block padded (`55 B`) | **40 / 48** | — | [`solver/md4_1blk_padded_n40.c`](solver/md4_1blk_padded_n40.c) | 8T | **5 / 5** | **`142.49 s` med** (`11.49–297.78 s`) |
| 2-block padded (`119 B`) | 40 / 48 | — | [`solver/md4_padded_n44.c`](solver/md4_padded_n44.c) | 8T | **5 / 5** | **`458.42 s` med** (`34.93–654.63 s`) |
| 2-block padded (`119 B`) | **44 / 48** | — | [`solver/md4_padded_n44.c`](solver/md4_padded_n44.c) | 8T | **5 / 5** | **`264.00 s` med** (`156.71–501.06 s`) |
| 2-block padded (`119 B`) | **45 / 48** | — | [`solver/md4_padded_n45.c`](solver/md4_padded_n45.c) | 8T | **5 / 5** | **`322.35 s` med** (`122.16–571.55 s`) |

## Summary of Results

### 1. 1-Block Unpadded Compression (`md4-compress`, 64 B, 17–45 steps)

One raw 64-byte block, standard MD4 IV (`0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476`),
no padding, no feed-forward, physical `(A, B, C, D)` register order (see
[Target Conventions](#target-conventions) below; note that at `N = 40` and `N = 44`, `N % 4 == 0`, so physical
and rolling register layouts coincide).

| Steps | Targets solved | Blocks in `preimages.json` | Target origin | Method |
|---|---:|---:|---|---|
| 17–29 | 1 per step | 13 | Reachable (`seed=20260830`) | Bit-exact SAT (CaDiCaL 1.5.3) |
| 30 | 1 | 1 | Reachable (`seed=20260830`) | Bit-exact SAT (CaDiCaL 1.0.3) |
| 31 | 1 | 1 | Reachable (`seed=20260830`) | 15-pivot Q-state AIG bit-lift (Kissat 4.0.4) |
| **32** | **3 / 3** | 5 | Uniform 128-bit (`Random(202609270432 + 1000*t)`) | Register group `Q12..26 = Q28` + exact 1-word sweep (`Q27`) |
| **33** | 1 | 5 | Uniform 128-bit (`Random(202609270833)`) | Register group `Q12..26 = Q29` + exact 1-word sweep (`Q27`) |
| **34** | **9 / 9** (`5` phys + `4` roll) | **9** | Uniform 128-bit (`Random(202609270834)` + `zero` + `SHA-256`) | Register group `Q12..26 = Q31 / v` + exact 1-word sweep (`Q27`, `solver/md4_n34.c`, zero SAT, `0.47 s` med 8T) |
| **35** | 1 | 1 | Uniform 128-bit (`Random(202609270835)`) | `Q12..25 = 0`, `Q26 = 0x729b05a0` + exact 1-word sweep (`Q27`) |
| **36** | 1 | 1 | Uniform 128-bit (`Random(202609270836)`) | Shifted group `M+4 = c` (`Q16..30 = 0x00000001`) + borrow bit-DP (`Q31` sweep) |
| **37** | 1 | 1 | Uniform 128-bit (`Random(202609270837)`) | Shifted group `M+4 = c` (`Q16..30 = 0x00000001`) + borrow bit-DP (`Q31` sweep) |
| **38** | 1 | 1 | Uniform 128-bit (`Random(202609270838)`) | Shifted group `M+4 = c` (`Q16..30 = 0x3c6ef373`) + borrow bit-DP (`Q31` sweep) |
| **39** | **5 / 5** (+ `20 / 20` repl.) | **6** | Unified `SHA-256` (`iacr-2026-bench-0..4`) + `Random(202612130039 + i)` | Shifted group `M+4 = c` + minimized 5-step Kogge–Stone borrow bit-DP (`2.63 s` med 8T) |
| **40** | **5 / 5** (+ `4` phys, `9` roll) | **9** | Unified `SHA-256` (`iacr-2026-bench-0..4`) + `md4-phys-n40-0..3` | Round-1 10-binding family `G40W` (`solver/md4_n40.c`, $2^{32.0}$ sweep, `1.17 s` med 8T) |
| **41–43** | **15 / 15** (+ `24 / 24` prior) | **39** | Unified `SHA-256` (`5/5` per `N`) + canonical zero + prior `SHA-256` | Round-1 11-binding family `G44W` (`solver/md4_g44w.c`, NEON, $2^{32.0}$ sweep, `1.59–3.82 s` med 8T) |
| **44** | **10 / 10** (`5` phys + `5` roll, +`10` prior) | **15** | Unified `SHA-256` (`5/5` phys + `5/5` roll) + prior `SHA-256` | Round-1 11-binding family `G44W` (`solver/md4_g44w.c`, NEON, $2^{32.0}$ sweep, `1.42 s` phys / `2.99 s` roll med 8T) |
| **45** | **5 / 5** (+ `5` prior) | **10** | Unified `SHA-256` (`iacr-2026-bench-0..4`) + prior `SHA-256` | `G45W-MITM` step-28 bucketed MITM (`solver/md4_g45w.c`, NEON, `104.48 s` med 8T) |

Notes on runtime and reproducibility:
- Original discovery runs (2026-09-27, 1 thread on Intel Xeon E5-2650 v2): N32 11.9–12.2 s per target (full $2^{32}$ domain), N33 20.87 s, N34 3.52 s SAT (0.42 s encode), N35 27.52 s (full $2^{32}$ domain).
- Local reproduction on Apple Silicon (1 thread, original generated C): N32 6.7–7.1 s per target, N33 17.9 s, N34 48.2 s (CaDiCaL 1.5.3), N35 28.5 s.
- Portable C11 solvers in [`solver/`](solver/) on Apple M1 Max:
  - **N32, N33, N34, N35** (`md4_solve` & `solver/md4_n34.c`, full $2^{32}$ domain, zero SAT): N32 4.38 s (1T) / 0.70 s (10T), N33 7.39 s (1T) / 1.40 s (10T), N34 6.92 s (1T) / 1.02 s (10T; `0.47 s` phys / `1.05 s` roll med on 8T), N35 11.65 s (1T) / 2.14 s (10T).
  - **N36–N39** (`solver/solver_n36_39.c`, ARM64 NEON): `preimages.json` hits solved in **6.21 s – 56.09 s** (4T), and a **20-target random N39 benchmark** solved **20/20 (100%)** on 8T in **4.56 s median / 5.96 s mean / 28.55 s max** (`422 M–738 M Q31/s`; `31.62 s` median on 5 targets at 1T).
  - **N40 compression** (`solver/md4_n40.c`, `G40W`, $2^{32.0}$ work): **4/4** random `physical_no_feedforward` targets solved on Apple M1 Max 8T in **`0.025 s, 1.699 s, 2.984 s, 4.740 s`** (plus 9/9 `rolling_with_feedforward` targets in `1.2–15.9 s`, `4.26 s` median on 4T).
  - **N40–N44 compression** (`solver/md4_g44w.c`, `G44W`, 4-lane NEON, $2^{32.0}$ work): **4/4** random `physical_no_feedforward` targets at `N = 44` (**91.67%**) solved on Apple M1 Max 8T in **`0.356 s, 2.214 s, 2.216 s, 3.325 s`** (`2.215 s` median, `1.31–1.40 B/s`), plus **4/4** random `rolling_with_feedforward` targets in **`0.997 s, 1.338 s, 3.080 s, 7.041 s`** (`2.209 s` median, `1.02–1.17 B/s`) and canonical all-zero targets in both modes.
  - **N45 1-block unpadded compression** (`solver/md4_g45w.c`, `G45W-MITM`, 4-lane NEON, step-28 bucketed MITM): 5/5 targets at `N = 45` (93.75%) solved on Apple M1 Max 8T in `18.064 s`–`333.069 s` (`132.920 s` median): canonical zero (`132.920 s`), 2/2 random `physical_no_feedforward` (`18.064 s, 333.069 s`), and 2/2 random `rolling_with_feedforward` (`33.399 s, 319.976 s`).
  - **N40 1-block padded full hash** (`solver/md4_1blk_padded_n40.c`, `G40W-1BLK-PAD`, 4-lane NEON, 55 B, `< 1 KB` RAM): 3/3 random `SHA-256` targets at `N = 40` (83.33%) solved on Apple M1 Max 8T in `72.274 s, 126.006 s, 224.450 s` (`126.006 s` median, `6.14–6.21 B/s`); since `40 % 4 == 0`, every 55-byte message satisfies both `rolling_with_feedforward` and `physical_with_feedforward` identically.
  - **N40–N45 2-block padded full hash** (`solver/md4_padded_n45.c`, `G45W-PAD` + `G45W-MITM`, 4-lane NEON, 119 B): 3/3 random `SHA-256` targets at `N = 45` (93.75%) solved on Apple M1 Max 8T in `187.605 s, 298.123 s, 580.164 s` (`298.123 s` median); `N = 44` (`solver/md4_padded_n44.c`): 3/3 random targets in `80.159 s, 107.222 s, 158.031 s` (`107.222 s` median); `N = 40` (`solver/md4_n40.c`): 2/2 random targets in `35.645 s` (8T) and `82.314 s` (6T); see [`logs/BENCHMARKS.md`](logs/BENCHMARKS.md).
- Every block for N17–N31 is bytewise distinct from the `seed=20260830` source block used to generate its target. Targets for N32–N45 were drawn directly as uniform/random 128-bit targets (or canonical zero) without a source block.

### Comparison at 39–45 Steps (`md4-compress`)

| Work | Steps | Method / Solver | Targets | Solve Rate | Avg / Median Time | Max Time |
|---|---:|---|---|---:|---:|---:|
| Semenov et al. (LMCS 2020, Table 8, `rho_1`) | 39 | MiniSAT 2.2 (SAT, CPU) | 500 random 128-bit | 65% | 12 s mean | 80 s |
| Semenov et al. (LMCS 2020, Table 8, `rho_2`) | 39 | MiniSAT 2.2 (SAT, CPU) | 500 random 128-bit | 75% | 46 s mean | 250 s |
| **This repository (`solver_n36_39.c`)** | 39 | Algebraic `M+4=c` + Kogge–Stone bit-DP (C11 + NEON, M1 Max 8T) | 5 unified (+ 20 repl.) | **100% (5/5, 20/20)** | **2.63 s med** (`4.56 s` on 20/20) | **5.47 s** |
| **This repository (`md4_n40.c`)** | **40** | Round-1 10-binding family `G40W` ($2^{32.0}$ sweep, C11, M1 Max 8T) | 5 unified (`phys`) | **100% (5/5)** | **1.17 s median** | **8.12 s** |
| **This repository (`md4_g44w.c`)** | **44** | Round-1 11-binding family `G44W` ($2^{32.0}$ sweep, C11 + NEON, M1 Max 8T) | 5 unified (`phys`) | **100% (5/5)** | **1.42 s median** | **3.73 s** |
| **This repository (`md4_g45w.c`)** | **45** | `G45W-MITM` step-28 bucketed MITM (C11 + NEON, M1 Max 8T) | 5 unified (`phys`) | **100% (5/5)** | **104.48 s median** | **411.06 s** |

## Standalone C11 Solvers (N32–N45)

[`solve.py`](solve.py) compiles [`solver/`](solver/) automatically on Linux (`x86_64` / `arm64`, GCC/Clang) and macOS (`-O3 -std=c11 -pthread`, zero external dependencies) and verifies every recovered block or padded message against [`verify.py`](verify.py) (including `N ± 1` and 1-bit-flip negative controls). Pass any raw 32-hex digest, `--target-text "your string"`, or `--random`:

```bash
python3 solve.py --steps 44 --target-text "your-own-test-2026"             # live 44-step compression on your own target
python3 solve.py --steps 39 --random --mode physical                       # live 39-step compression on fresh random target
python3 solve.py --setting 1blk-padded --steps 40 --target-text "my-test"  # live 40-step 55 B padded full hash
python3 solve.py --setting 2blk-padded --steps 44 --target-text "my-test"  # live 44-step 119 B padded full hash
python3 solve.py --steps 32 3758cdda792621e95566ba7ee1d2ca9c
python3 solve.py --steps 39 b72233e2e8acad8cfef6ea69f736b5e0 --mode physical
```

For **40–45-step MD4** (`solver/md4_g44w` for `N = 40..44` compression, `solver/md4_g45w` for `N = 45` compression, `solver/md4_1blk_padded_n40` for `N = 40` 55-byte 1-block padded full hash, `solver/md4_padded_n44` for `N = 40..44` 119-byte 2-block padded full hash, `solver/md4_padded_n45` for `N = 45` 119-byte 2-block padded full hash, and `solver/md4_n40` for `N = 40`):

```bash
make -C solver all test
./solver/md4_g44w 44 physical 7144f953125938380e55732998ce9713 8 1
./solver/md4_g45w physical ef5f03abacb177b9a78404f6af40f1ac 8 3 8
./solver/md4_g45w rolling  70e7ffe80d58d98056a743a82721fb28 8 3 8
./solver/md4_1blk_padded_n40 60c9c6413732a5d56bae6f57d9a5e965 8 0
./solver/md4_padded_n44 44 979fa0778ba9c80c7c301b3ec3e57c60 8 3 16
./solver/md4_padded_n45 8b8b8866f5d96537f3149455eeba6518 8 4 16
```

### 2. 1-Block Padded Full Hash (`padded_full_hash`, 55 B, 40 steps)

| Steps | Message length | Target (`target_hex`) | Convention | Origin / measured time |
|---|---:|---|---|---|
| **40** | 55 bytes (1 block) | `60c9c6413732a5d56bae6f57d9a5e965` | `rolling_with_feedforward` (`= physical`) | Random `SHA-256` target `md4-1blk-padded-n40-0` (`md4_1blk_padded_n40.c` NEON, 8T: **`72.274 s`**, `6.14B/s`) |
| **40** | 55 bytes (1 block) | `b0b4ac07cd807493a0b8659f72b300ef` | `rolling_with_feedforward` (`= physical`) | Random `SHA-256` target `md4-1blk-padded-n40-1` (`md4_1blk_padded_n40.c` NEON, 8T: **`224.450 s`**, `6.21B/s`) |
| **40** | 55 bytes (1 block) | `2c4798b894fca899884245cc88bc84da` | `rolling_with_feedforward` (`= physical`) | Random `SHA-256` target `md4-1blk-padded-n40-2` (`md4_1blk_padded_n40.c` NEON, 8T: **`126.006 s`**, `6.17B/s`) |

### 3. 2-Block Padded Full Hash (`padded_full_hash`, 119 B, 35, 40, 44, and 45 steps)

| Steps | Message length | Target (`target_hex`) | Convention | Origin / measured time |
|---|---:|---|---|---|
| **35** | 119 bytes (2 blocks) | `1b3369935496ee904dec4eed88dbd35b` | `rolling_with_feedforward` | Deterministic target 0 (`469.64 s`, $1.68\times 10^9$ counted work) |
| **40** | 119 bytes (2 blocks) | `fa3784d9826a66a26675838b630fa423` | `rolling_with_feedforward` | Random `SHA-256` target `md4-padded-n40-0` (`md4_n40.c` NEON, 8T: **`35.645 s`**, `6.15B/s`) |
| **40** | 119 bytes (2 blocks) | `e8b031427b7a4a86dc504146c1a08360` | `rolling_with_feedforward` | Random `SHA-256` target `md4-padded-n40-1` (`md4_n40.c` NEON, 6T: **`82.314 s`**, `5.40B/s`) |
| **44** | 119 bytes (2 blocks) | `979fa0778ba9c80c7c301b3ec3e57c60` | `rolling_with_feedforward` | Random `SHA-256` target `md4-padded-n44-20261218-0` (`md4_padded_n44.c` NEON, 8T: **`158.031 s`**) |
| **44** | 119 bytes (2 blocks) | `d55fa6dd2cb4beb03614b149a1806989` | `rolling_with_feedforward` | Random `SHA-256` target `md4-padded-n44-20261218-1` (`md4_padded_n44.c` NEON, 8T: **`107.222 s`**) |
| **44** | 119 bytes (2 blocks) | `81f707cc3776209ff3ccdec915f609cb` | `rolling_with_feedforward` | Random `SHA-256` target `md4-padded-n44-20261218-2` (`md4_padded_n44.c` NEON, 8T: **`80.159 s`**) |
| **45** | 119 bytes (2 blocks) | `8b8b8866f5d96537f3149455eeba6518` | `rolling_with_feedforward` | Random `SHA-256` target `md4-padded-n45-0` (`md4_padded_n45.c` NEON, 8T: **`298.123 s`**) |
| **45** | 119 bytes (2 blocks) | `796c16df7f1e48288cad97add20cdfa7` | `rolling_with_feedforward` | Random `SHA-256` target `md4-padded-n45-1` (`md4_padded_n45.c` NEON, 8T: **`187.605 s`**) |
| **45** | 119 bytes (2 blocks) | `3f7b9cbf52a209777f706d7dd55748c5` | `rolling_with_feedforward` | Random `SHA-256` target `md4-padded-n45-2` (`md4_padded_n45.c` NEON, 8T: **`580.164 s`**) |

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

- Both 1-block unpadded compression and 2-block padded full-hash preimages reach **45 steps (93.75%)**: `5/5` compression targets in `18.1–333.1 s` (median `132.9 s`, `solver/md4_g45w.c`) and `3/3` random 119-byte padded targets in `187.6–580.2 s` (median `298.1 s`, `solver/md4_padded_n45.c`). `N = 46+` remains open for standard IV.
- Technical derivations for the register-group families, `M+4 = c` Kogge–Stone borrow DP, `G40W`, `G44W`, `G45W-MITM` (`N = 45` compression), `G44W-PAD` (`N = 40..44` padded), and `G45W-PAD` (`N = 45` padded) are in [`METHOD.md`](METHOD.md).

## Files

- [`verify.py`](verify.py) — zero-dependency RFC 1320 MD4 verifier + negative controls (149/149 preimages)
- [`solve.py`](solve.py) — unified live arbitrary-target CLI wrapper (`N = 32..45`, `compress`, `1blk-padded`, `2blk-padded`; compiles into `/tmp` and verifies via `verify.py`)
- [`solver/`](solver/) — standalone portable C11/NEON solvers (`Makefile`, `main.c`, `md4_ref.c`, `solver_n{32,33,35}.c`, `md4_n34.c`, `solver_n36_39.c`, `md4_n40.c`, `md4_1blk_padded_n40.c`, `md4_g44w.c`, `md4_padded_n44.c`, `md4_g45w.c`, `md4_padded_n45.c`)
- [`logs/BENCHMARKS.md`](logs/BENCHMARKS.md) — reproducible timings, throughput, and algebraic summary
- [`preimages.json`](preimages.json) — 117 verified 1-block unpadded compression preimages (N17–N45, zero SAT at N32–N45)
- [`padded_preimages.json`](padded_preimages.json) — 32 verified padded full-hash preimages (8 × 1-block 55 B at N40 + 24 × 2-block 119 B at N35, N40, N44, N45)
- [`genomes/`](genomes/) — binding genomes for N32–N35 compression
- [`METHOD.md`](METHOD.md) — algebraic derivation and method description
- [`CITATION.cff`](CITATION.cff) — citation metadata
- [`LICENSE`](LICENSE) — MIT License (Nikolaos Ioannidis)

## Related Repositories

- [`aimbit-ni/step-reduced-hash-preimages`](https://github.com/aimbit-ni/step-reduced-hash-preimages) — unified 44-family archive (696 verified preimages, 80 live solvers, single-file `mini_verify.py`)

## Citation

See [`CITATION.cff`](CITATION.cff) (or GitHub's *Cite this repository* button). To reference a specific result, cite the commit SHA:

```bibtex
@misc{ioannidis2026md4,
  title={Preimages for Step-Reduced {MD4}},
  author={Ioannidis, Nikolaos},
  year={2026},
  publisher={GitHub},
  howpublished={\url{https://github.com/aimbit-ni/md4-step-reduced-preimages}}
}
```

## License

MIT, see [`LICENSE`](LICENSE).
