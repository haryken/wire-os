#!/usr/bin/env python3
"""Download + decrypt Living.AI EMO CDN assets from the public gist inventory.

Decrypt formula (avi/mp3): out[i] = (in[i] - (213 ^ (i & 170))) & 0xFF
.mot / .json are left as-is.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HOSTS = [
    "https://res-us-east-1.living.ai",
    "https://res-ap-southeast-1.living.ai",
    "https://res-eu-central-1.living.ai",
]
GIST_DEFAULT = (
    "https://gist.githubusercontent.com/0xD34D/"
    "1eaf3f6825729bfc4349707944e16615/raw"
)

# out[i] = (in[i] - (213 ^ (i & 170))) & 0xFF  — period 256
_DECRYPT_KEY = bytes((213 ^ (i & 170)) & 0xFF for i in range(256))


def decrypt(data: bytes) -> bytes:
    key = _DECRYPT_KEY
    out = bytearray(len(data))
    for i, b in enumerate(data):
        out[i] = (b - key[i & 255]) & 0xFF
    return bytes(out)


def load_jobs(manifest: dict) -> list[tuple[str, str, str]]:
    sd = manifest["updates"]["sd"]
    jobs: list[tuple[str, str, str]] = []
    for kind in ("avi", "mp3", "mot", "json"):
        d = sd.get(kind) or {}
        base = d.get("0", "")
        for k, name in d.items():
            if k == "0":
                continue
            jobs.append((kind, base + name, name))
    return jobs


def _quote_path(path: str) -> str:
    # Keep slashes; encode spaces and other unsafe chars in filenames.
    return urllib.parse.quote(path, safe="/")


def fetch(url: str, timeout: float = 60.0) -> bytes:
    last: Exception | None = None
    for host in HOSTS:
        if url.startswith("http"):
            path = "/" + "/".join(url.split("/", 3)[3:])
        else:
            path = url if url.startswith("/") else "/" + url
        cand = host + _quote_path(path)
        try:
            with urllib.request.urlopen(cand, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            continue
    raise RuntimeError(f"fetch failed {url}: {last}")


def process_one(
    kind: str,
    path: str,
    name: str,
    enc_dir: Path,
    dec_dir: Path,
    skip_existing: bool,
) -> tuple[str, str, int, str]:
    enc_path = enc_dir / kind / name
    dec_path = dec_dir / kind / name
    if skip_existing and enc_path.exists() and enc_path.stat().st_size > 0:
        raw = enc_path.read_bytes()
        status = "cached"
    else:
        raw = fetch(path)
        enc_path.parent.mkdir(parents=True, exist_ok=True)
        enc_path.write_bytes(raw)
        status = "downloaded"
    if kind in ("avi", "mp3"):
        out = decrypt(raw)
    else:
        out = raw
    dec_path.parent.mkdir(parents=True, exist_ok=True)
    dec_path.write_bytes(out)
    return kind, name, len(out), status


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--out",
        type=Path,
        default=Path("/mnt/c/Users/LEGION/Downloads/living-ai-cdn"),
    )
    ap.add_argument("--manifest", type=Path, default=None)
    ap.add_argument("--workers", type=int, default=24)
    ap.add_argument("--kinds", default="avi,mp3,mot,json")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--no-skip", action="store_true")
    args = ap.parse_args()

    if args.manifest:
        manifest = json.loads(args.manifest.read_text())
    else:
        with urllib.request.urlopen(GIST_DEFAULT, timeout=60) as r:
            manifest = json.loads(r.read().decode())

    jobs = load_jobs(manifest)
    want = {k.strip() for k in args.kinds.split(",") if k.strip()}
    jobs = [j for j in jobs if j[0] in want]
    if args.limit:
        jobs = jobs[: args.limit]

    enc_dir = args.out / "encrypted"
    dec_dir = args.out / "decoded"
    enc_dir.mkdir(parents=True, exist_ok=True)
    dec_dir.mkdir(parents=True, exist_ok=True)
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2))

    print(f"jobs={len(jobs)} out={args.out} workers={args.workers}", flush=True)
    ok = fail = 0
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {
            ex.submit(
                process_one,
                kind,
                path,
                name,
                enc_dir,
                dec_dir,
                not args.no_skip,
            ): (kind, name)
            for kind, path, name in jobs
        }
        for i, fut in enumerate(as_completed(futs), 1):
            kind, name = futs[fut]
            try:
                k, n, sz, st = fut.result()
                ok += 1
                if i % 25 == 0 or st != "cached":
                    print(f"[{i}/{len(jobs)}] {st} {k}/{n} {sz}", flush=True)
            except Exception as e:  # noqa: BLE001
                fail += 1
                print(f"[{i}/{len(jobs)}] FAIL {kind}/{name}: {e}", flush=True)
    dt = time.time() - t0
    print(f"done ok={ok} fail={fail} in {dt:.1f}s", flush=True)
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
