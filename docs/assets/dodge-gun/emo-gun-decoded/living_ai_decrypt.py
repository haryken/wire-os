#!/usr/bin/env python3
"""Decrypt Living.AI EMO sdcard blobs (avi/mp3). .mot is plaintext."""
from __future__ import annotations

import argparse
from pathlib import Path

_DECRYPT_KEY = bytes((213 ^ (i & 170)) & 0xFF for i in range(256))


def decrypt(data: bytes) -> bytes:
    key = _DECRYPT_KEY
    out = bytearray(len(data))
    for i, b in enumerate(data):
        out[i] = (b - key[i & 255]) & 0xFF
    return bytes(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=Path)
    ap.add_argument("dst", type=Path)
    args = ap.parse_args()
    raw = args.src.read_bytes()
    out = raw if args.src.suffix.lower() == ".mot" else decrypt(raw)
    args.dst.parent.mkdir(parents=True, exist_ok=True)
    args.dst.write_bytes(out)
    print(f"wrote {args.dst} ({len(out)} bytes)")


if __name__ == "__main__":
    main()
