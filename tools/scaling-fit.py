#!/usr/bin/env python3
"""Fit render time against pixels x frames on the warm runs in results.jsonl.

Only warm fl2va 2-step Spark rows with the standard prompt template are used: mixing
cold runs (2x slower for the same config) turns the fit into noise, which is exactly the
mistake this repository exists to avoid.

    python3 tools/scaling-fit.py
"""
import json, math, pathlib

WARM = {  # label -> (width, height, frames), all with the pi-H3 1.5 2-step DWD + Spark stack
    "24-fl2va-2step-spark-5s-warm-seed43": (544, 960, 124),
    "19-fl2va-2step-spark-768x1344": (768, 1344, 124),
    "13-fl2va-2step-spark-10s-firstframe": (544, 960, 243),
    "15-fl2va-2step-spark-15s": (544, 960, 362),
}

def main():
    rows = {json.loads(l)["label"]: json.loads(l) for l in open(pathlib.Path(__file__).parent.parent / "results.jsonl") if l.strip()}
    pts = [(w, h, f, float(rows[label]["render_s"])) for label, (w, h, f) in WARM.items()]
    xs = [math.log(w * h * f) for w, h, f, _ in pts]
    ys = [math.log(t) for *_, t in pts]
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    a = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    b = my - a * mx
    print(f"render = {math.exp(b):.3e} * (pixels * frames)^{a:.2f}   (n={n} warm runs)")
    for w, h, f, t in pts:
        pred = math.exp(b) * (w * h * f) ** a
        print(f"  {w}x{h} {f}f: {t:.1f}s  fit {pred:.1f}s  {pred / t - 1:+.0%}")
    print(f"\n864x480 124f would be {math.exp(b) * (864 * 480 * 124) ** a:.1f}s by this fit"
          " (upstream publishes 14.6 s for that case on an unlocked 3090)")

if __name__ == "__main__":
    main()
