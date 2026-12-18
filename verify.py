#!/usr/bin/env python3
"""Verify preimages of step-reduced MD4 (17 to 45 steps compression, 35, 40, and 44 steps padded).

Implements RFC 1320 MD4 from scratch using only the Python 3 standard library.

Target conventions (documented explicitly because partial-step states differ when N % 4 != 0):
  1. Compression function (`preimages.json`, convention = "physical_no_feedforward"):
     One raw 64-byte block, standard MD4 IV, no padding, no feed-forward.
     Registers remain in their physical RFC 1320 slots (A, B, C, D): step i updates
     A (i % 4 == 0), D (i % 4 == 1), C (i % 4 == 2), or B (i % 4 == 3).
  2. Padded full hash (`padded_preimages.json`, convention = "rolling_with_feedforward"):
     Standard RFC 1320 Merkle-Damgard padding (0x80, zero bytes, 64-bit LE bit length),
     standard MD4 IV, feed-forward added after every block, every compression cut to
     `steps` steps using the rolling state convention (a, d, c, b) = (d, c, b, t) at
     each step (matching MD5's rolling loop; coincides with physical (A, B, C, D)
     whenever steps % 4 == 0, including full 48-step MD4).

Run:
  python3 verify.py
  python3 verify.py --steps 35 --block <128-hex> --target <32-hex>
  python3 verify.py --steps 35 --message <hex> --target <32-hex>
"""
from __future__ import annotations

import argparse
import json
import struct
from pathlib import Path

IV = (0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476)
MASK32 = 0xFFFFFFFF

WORD_INDICES = (
    0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15,
    0, 4, 8, 12, 1, 5, 9, 13, 2, 6, 10, 14, 3, 7, 11, 15,
    0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15,
)
SHIFTS = (
    3, 7, 11, 19, 3, 7, 11, 19, 3, 7, 11, 19, 3, 7, 11, 19,
    3, 5, 9, 13, 3, 5, 9, 13, 3, 5, 9, 13, 3, 5, 9, 13,
    3, 9, 11, 15, 3, 9, 11, 15, 3, 9, 11, 15, 3, 9, 11, 15,
)
ROUND_CONSTANTS = (0x00000000, 0x5A827999, 0x6ED9EBA1)

RFC1320_VECTORS = (
    (b"", "31d6cfe0d16ae931b73c59d7e0c089c0"),
    (b"a", "bde52cb31de33e46245e05fbdbd6fb24"),
    (b"abc", "a448017aaf21d8525fc10ae87aa6729d"),
    (b"message digest", "d9130a8164549fe818874806e1c7014b"),
    (b"abcdefghijklmnopqrstuvwxyz", "d79e1c308aa5bbcdeea8ed63df412da9"),
    (b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789",
     "043f8582f241db351ce627e153e7f0e4"),
    (b"1234567890" * 8, "e33b4ddc9c38f2199c3e7b164fcc0536"),
)


def rotl32(value: int, amount: int) -> int:
    value &= MASK32
    return ((value << amount) | (value >> (32 - amount))) & MASK32


def round_fn(round_index: int, x: int, y: int, z: int) -> int:
    if round_index == 0:
        return ((x & y) | ((~x) & z)) & MASK32
    if round_index == 1:
        return ((x & y) | (x & z) | (y & z)) & MASK32
    return (x ^ y ^ z) & MASK32


def md4_pad(message: bytes) -> bytes:
    bit_len = (len(message) * 8) & 0xFFFFFFFFFFFFFFFF
    padded = message + b"\x80"
    padded += b"\x00" * ((56 - len(padded) % 64) % 64)
    return padded + struct.pack("<Q", bit_len)


def md4_compress_physical(block: bytes, steps: int, cv: tuple[int, int, int, int] = IV,
                          feed_forward: bool = False) -> bytes:
    """RFC 1320 physical register slots (A, B, C, D); step i writes A, D, C, B in turn."""
    if len(block) != 64:
        raise ValueError(f"block must be 64 bytes, got {len(block)}")
    if not 0 <= steps <= 48:
        raise ValueError(f"steps must be in 0..48, got {steps}")
    m = struct.unpack("<16I", block)
    a, b, c, d = cv
    for step in range(steps):
        rnd = step // 16
        k = ROUND_CONSTANTS[rnd]
        w = m[WORD_INDICES[step]]
        s = SHIFTS[step]
        pos = step % 4
        if pos == 0:
            a = rotl32(a + round_fn(rnd, b, c, d) + w + k, s)
        elif pos == 1:
            d = rotl32(d + round_fn(rnd, a, b, c) + w + k, s)
        elif pos == 2:
            c = rotl32(c + round_fn(rnd, d, a, b) + w + k, s)
        else:
            b = rotl32(b + round_fn(rnd, c, d, a) + w + k, s)
    out = (a, b, c, d)
    if feed_forward:
        out = tuple((x + y) & MASK32 for x, y in zip(out, cv))  # type: ignore[assignment]
    return struct.pack("<4I", *out)


def md4_compress_rolling(block: bytes, steps: int, cv: tuple[int, int, int, int] = IV,
                         feed_forward: bool = True) -> bytes:
    """Rolling register convention: (a, d, c, b) <- (d, c, b, t) at every step."""
    if len(block) != 64:
        raise ValueError(f"block must be 64 bytes, got {len(block)}")
    if not 0 <= steps <= 48:
        raise ValueError(f"steps must be in 0..48, got {steps}")
    m = struct.unpack("<16I", block)
    a, b, c, d = cv
    for step in range(steps):
        rnd = step // 16
        k = ROUND_CONSTANTS[rnd]
        w = m[WORD_INDICES[step]]
        s = SHIFTS[step]
        t = rotl32(a + round_fn(rnd, b, c, d) + w + k, s)
        a, d, c, b = d, c, b, t
    out = (a, b, c, d)
    if feed_forward:
        out = tuple((x + y) & MASK32 for x, y in zip(out, cv))  # type: ignore[assignment]
    return struct.pack("<4I", *out)


def md4_padded(message: bytes, steps: int, rolling: bool = True) -> bytes:
    padded = md4_pad(message)
    cv = IV
    fn = md4_compress_rolling if rolling else md4_compress_physical
    for off in range(0, len(padded), 64):
        cv = struct.unpack("<4I", fn(padded[off:off + 64], steps, cv, feed_forward=True))
    return struct.pack("<4I", *cv)


def self_test() -> None:
    for msg, expected in RFC1320_VECTORS:
        got_phys = md4_padded(msg, 48, rolling=False).hex()
        got_roll = md4_padded(msg, 48, rolling=True).hex()
        assert got_phys == expected, f"RFC 1320 physical mismatch for {msg!r}: {got_phys} != {expected}"
        assert got_roll == expected, f"RFC 1320 rolling mismatch for {msg!r}: {got_roll} != {expected}"
    assert md4_compress_physical(bytes(64), 0, feed_forward=False) == struct.pack("<4I", *IV)
    assert md4_padded(b"", 0, rolling=True) == struct.pack("<4I", *((2 * x) & MASK32 for x in IV))
    print(f"self-test ok: 7/7 RFC 1320 Appendix A.5 vectors matched (physical & rolling at 48 steps)")


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify preimages of step-reduced MD4 (17 to 45 steps compression, 35, 40, and 44 steps padded).")
    ap.add_argument("--block", help="check a single 64-byte raw block (128 hex chars)")
    ap.add_argument("--message", help="check a single padded message (hex)")
    ap.add_argument("--steps", type=int, help="number of steps (0..48)")
    ap.add_argument("--target", help="expected 128-bit target (32 hex chars)")
    ap.add_argument("--convention", choices=("physical_no_feedforward", "rolling_with_feedforward"),
                    help="override convention for single-item check")
    args = ap.parse_args()

    self_test()

    if args.block is not None and args.message is not None:
        ap.error("pass either --block or --message, not both")

    if args.block is not None or args.message is not None:
        if args.steps is None or args.target is None:
            ap.error("--block / --message require --steps and --target")
        if args.block is not None:
            conv = args.convention or "physical_no_feedforward"
            raw = bytes.fromhex(args.block)
            if conv == "physical_no_feedforward":
                out = md4_compress_physical(raw, args.steps, feed_forward=False).hex()
            else:
                out = md4_compress_rolling(raw, args.steps, feed_forward=True).hex()
        else:
            conv = args.convention or "rolling_with_feedforward"
            raw = bytes.fromhex(args.message)
            out = md4_padded(raw, args.steps, rolling=(conv == "rolling_with_feedforward")).hex()
        ok = out == args.target.lower()
        print(json.dumps({"steps": args.steps, "convention": conv, "target_hex": args.target.lower(),
                          "output_hex": out, "match": ok}))
        return 0 if ok else 1

    root = Path(__file__).resolve().parent
    entries = json.loads((root / "preimages.json").read_text())
    ok_comp = 0
    for idx, e in enumerate(entries):
        steps = e["steps"]
        conv = e["convention"]
        assert conv in ("physical_no_feedforward", "rolling_with_feedforward"), f"unexpected convention {conv}"
        fn = (
            (lambda b, s: md4_compress_physical(b, s, feed_forward=False))
            if conv == "physical_no_feedforward"
            else (lambda b, s: md4_compress_rolling(b, s, feed_forward=True))
        )
        block = bytes.fromhex(e["block_hex"])
        assert len(block) == 64
        out = fn(block, steps).hex()
        hit = out == e["target_hex"]
        flipped = bytes([block[0] ^ 1]) + block[1:]
        ctrl_step = any(
            fn(block, n).hex() == e["target_hex"]
            for n in (steps - 1, steps + 1)
        )
        ctrl_bit = fn(flipped, steps).hex() == e["target_hex"]
        passed = hit and not ctrl_step and not ctrl_bit
        ok_comp += int(passed)
        print(f"compress[{idx:02d}] steps={steps}  conv={conv[:4]}  target={e['target_hex']}  output={out}  "
              f"neg(N+-1,1bit)={'OK' if not (ctrl_step or ctrl_bit) else 'FAIL'}  "
              f"{'OK' if passed else 'FAIL'}")
    print(f"{ok_comp}/{len(entries)} compression-function preimages verified")

    padded = json.loads((root / "padded_preimages.json").read_text())
    ok_pad = 0
    for idx, e in enumerate(padded):
        steps = e["steps"]
        conv = e["convention"]
        assert conv == "rolling_with_feedforward", f"unexpected convention {conv}"
        msg = bytes.fromhex(e["message_hex"])
        out = md4_padded(msg, steps, rolling=True).hex()
        hit = out == e["target_hex"]
        flipped = bytes([msg[0] ^ 1]) + msg[1:]
        ctrl_step = any(
            md4_padded(msg, n, rolling=True).hex() == e["target_hex"]
            for n in (steps - 1, steps + 1)
        )
        ctrl_bit = md4_padded(flipped, steps, rolling=True).hex() == e["target_hex"]
        passed = hit and not ctrl_step and not ctrl_bit
        ok_pad += int(passed)
        print(f"padded[{idx:02d}]   steps={steps}  len={len(msg)}B  target={e['target_hex']}  output={out}  "
              f"neg(N+-1,1bit)={'OK' if not (ctrl_step or ctrl_bit) else 'FAIL'}  "
              f"{'OK' if passed else 'FAIL'}")
    print(f"{ok_pad}/{len(padded)} padded-hash preimages verified (rolling_with_feedforward)")

    total_ok = ok_comp + ok_pad
    total = len(entries) + len(padded)
    print(f"TOTAL: {total_ok}/{total} PASS")
    return 0 if total_ok == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
