#!/usr/bin/env python3
"""labs/py 全量验证器 —— 逐实验跑 --verify,全过 exit 0。
用法: python labs/py/run_all.py [域过滤子串, 如 t0]"""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAT = sys.argv[1] if len(sys.argv) > 1 else ""
EXPERIMENTS = sorted(p for p in ROOT.glob("t*/e[0-9][0-9]_*.py") if PAT in str(p))


def main() -> int:
    if not EXPERIMENTS:
        print("no experiments matched")
        return 1
    results: list[bool] = []
    t0 = time.monotonic()
    for exp in EXPERIMENTS:
        rel = exp.relative_to(ROOT)
        r = None
        try:
            r = subprocess.run(
                [sys.executable, str(exp), "--verify"],
                capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=60,
            )
            ok = r.returncode == 0
        except subprocess.TimeoutExpired:
            ok = False
        print(f"[{'PASS' if ok else 'FAIL'}] {rel}")
        if not ok and r is not None:
            tail = (r.stdout or "")[-2000:] + (r.stderr or "")[-2000:]
            print(tail.rstrip() + "\n")
        results.append(ok)
    npass = sum(results)
    print(f"\n{npass}/{len(results)} passed in {time.monotonic()-t0:.1f}s")
    return 0 if npass == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
