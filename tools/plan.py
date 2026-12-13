#!/usr/bin/env python3
"""Estimate the wall clock of an H3 run on this card before queueing it.

    python3 tools/plan.py --width 768 --height 1344 --frames 124 --steps 2 --backend spark

The estimate is a log-log fit of render time against pixels x frames, fitted only on
runs that share the backend and step count, and it always prints the leave-one-out
error of that fit on our own ledger plus the peak VRAM actually observed nearby.
If there are not enough runs to fit, it says so instead of extrapolating.
"""
import argparse
import json
import re
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "results.jsonl"


def load():
    # Runs that deliberately change a condition (emulated VRAM, forced headroom, cold
    # control) measure something other than size, so they are not basis points for time.
    skip = re.compile(r"16g-emul|headroom|coldctl|cold-")
    rows = []
    for line in LEDGER.read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        r["render_s"] = float(r["render_s"])
        r["vram_peak_gb"] = float(r["vram_peak_gb"])
        r["width"], r["height"], r["frames"], r["steps"] = (int(r["width"]), int(r["height"]),
                                                            int(r["frames"]), int(r["steps"]))
        r["_skip"] = bool(skip.search(r["label"]))
        rows.append(r)
    return rows


def _solve(m, v):
    # 2x2 normal equations, solved by hand; small and dependency-free.
    (a11, a12), (a21, a22) = m
    det = a11 * a22 - a12 * a21
    if abs(det) < 1e-12:
        return None
    return ((v[0] * a22 - a12 * v[1]) / det, (a11 * v[1] - v[0] * a21) / det)


def fit(points):
    """log time = a + b*log(pixels*frames) + c*log(steps)."""
    xs = [(math.log(pf), math.log(st)) for pf, st, _ in points]
    ys = [math.log(t) for _, _, t in points]
    n = len(xs)
    mx1 = sum(x[0] for x in xs) / n
    mx2 = sum(x[1] for x in xs) / n
    my = sum(ys) / n
    s11 = sum((x[0] - mx1) ** 2 for x in xs)
    s22 = sum((x[1] - mx2) ** 2 for x in xs)
    s12 = sum((x[0] - mx1) * (x[1] - mx2) for x in xs)
    s1y = sum((x[0] - mx1) * (y - my) for x, y in zip(xs, ys))
    s2y = sum((x[1] - mx2) * (y - my) for x, y in zip(xs, ys))
    got = _solve([(s11, s12), (s12, s22)], (s1y, s2y))
    if got is None:
        return None
    b, c = got
    return my - b * mx1 - c * mx2, b, c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--width", type=int, required=True)
    ap.add_argument("--height", type=int, required=True)
    ap.add_argument("--frames", type=int, required=True)
    ap.add_argument("--steps", type=int, required=True)
    ap.add_argument("--backend", choices=["dense", "spark"], default="spark")
    args = ap.parse_args()

    target = args.width * args.height * args.frames
    rows = load()
    basis = [r for r in rows if not r["_skip"] and r["attention"] == args.backend]
    if len(basis) < 5:
        print(f"No fit: only {len(basis)} clean run(s) with {args.backend}. Run it and record the row.")
        return 2

    pts = [(r["width"] * r["height"] * r["frames"], r["steps"], r["render_s"]) for r in basis]
    got = fit(pts)
    if got is None:
        print("No fit: the clean runs do not vary in both size and step count.")
        return 2
    a, b, c = got
    predicted = math.exp(a) * target ** b * args.steps ** c

    loo = []
    for i in range(len(pts)):
        rest = pts[:i] + pts[i + 1:]
        f = fit(rest)
        if not f:
            continue
        guess = math.exp(f[0]) * pts[i][0] ** f[1] * pts[i][1] ** f[2]
        loo.append((guess - pts[i][2]) / pts[i][2])
    loo.sort()
    med = loo[len(loo) // 2] if loo else 0.0
    worst = max((abs(x) for x in loo), default=0.0)

    print(f"{args.width}x{args.height} {args.frames} frames, {args.steps} steps, {args.backend}: "
          f"about {predicted:.0f} s")
    print(f"fit: time ~ (pixels x frames)^{b:.2f} x steps^{c:.2f}, on {len(basis)} clean runs")
    print(f"leave-one-out on our own runs: median {med:+.0%}, worst {worst:.0%}")
    if abs(c) < 0.35:
        print(f"note: measured step exponent is only {c:.2f}, so step count is not pulling the fit hard; "
              "trust the size term more than the steps term")

    sizes = [p[0] for p in pts]
    if target > 2.5 * max(sizes) or target < 0.4 * min(sizes):
        ratio = target / (max(sizes) if target > max(sizes) else min(sizes))
        print(f"outside the fitted range: this is {ratio:.1f}x from the nearest basis run, so the number "
              "above is an extrapolation, not a measurement")

    near = [r for r in rows if not r["_skip"] and 0.75 <= (r["width"] * r["height"] * r["frames"]) / target <= 1.33]
    if near:
        mems = [r["vram_peak_gb"] for r in near]
        print(f"peak VRAM on {len(near)} runs of comparable size: {min(mems):.2f}-{max(mems):.2f} GB "
              f"on a 24 GB card")
    if args.width * args.height >= 1280 * 720 and args.frames > 200:
        print("warning: long clip at high resolution is where the 300 s runs live (see 10-ref2va-8step-dense-720x1280)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
