#!/usr/bin/env python3
"""Compare two H3 clips: per-frame PSNR/SSIM, motion energy, loudness.

  /usr/bin/python3 tools/compare.py a.mp4 b.mp4
  /usr/bin/python3 tools/compare.py a.mp4 --motion        # motion/loudness only
  /usr/bin/python3 tools/compare.py a.mp4 b.mp4 --json

All numbers come from ffmpeg + numpy on 544x960 RGB frames. Uses system python3 (numpy).

Metric note: PSNR here is computed in RGB, while `ffmpeg -filter_complex psnr`
reports Y-only and usually reads a few dB higher (step2 vs slow: 12.9 dB here vs
14.2 dB "PSNR Y" in the notes). The notes label which one they quote — do not mix
the two when comparing across documents.
"""
import argparse
import io
import json
import subprocess
import sys

import numpy as np
from PIL import Image

W, H = 544, 960


def frames(path):
    """Decode every frame as a WxH RGB array."""
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{H}", "-f", "rawvideo",
         "-pix_fmt", "rgb24", "-"],
        capture_output=True, check=True).stdout
    n = len(raw) // (W * H * 3)
    arr = np.frombuffer(raw[: n * W * H * 3], dtype=np.uint8).reshape(n, H, W, 3)
    return arr.astype(np.float64)


def psnr(a, b):
    mse = float(((a - b) ** 2).mean())
    return float("inf") if mse == 0 else 10 * np.log10(255.0 ** 2 / mse)


def ssim_luma(a, b):
    ga, gb = a.mean(axis=2), b.mean(axis=2)
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    ma, mb = ga.mean(), gb.mean()
    va, vb, cov = ga.var(), gb.var(), ((ga - ma) * (gb - mb)).mean()
    return float(((2 * ma * mb + c1) * (2 * cov + c2)) /
                 ((ma ** 2 + mb ** 2 + c1) * (va + vb + c2)))


def motion(fr):
    diff = np.abs(np.diff(fr.mean(axis=3), axis=0))
    per = diff.mean(axis=(1, 2))
    return {"mean": round(float(per.mean()), 3), "peak": round(float(per.max()), 3)}


def loudness(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "volumedetect",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    vals = {}
    for line in out.splitlines():
        if "mean_volume:" in line:
            vals["mean_db"] = float(line.split("mean_volume:")[1].split("dB")[0])
        if "max_volume:" in line:
            vals["peak_db"] = float(line.split("max_volume:")[1].split("dB")[0])
    return vals


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b", nargs="?")
    ap.add_argument("--motion", action="store_true", help="motion + loudness only")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    res = {"a": args.a, "a_motion": motion(frames(args.a)), "a_audio": loudness(args.a)}
    if args.b:
        res["b"] = args.b
        res["b_motion"] = motion(frames(args.b))
        res["b_audio"] = loudness(args.b)
        if not args.motion:
            fa, fb = frames(args.a), frames(args.b)
            n = min(len(fa), len(fb))
            curve = [round(psnr(fa[i], fb[i]), 2) for i in range(n)]
            res["frames"] = n
            res["psnr_mean"] = round(float(np.mean(curve)), 2)
            res["psnr_curve"] = {str(i): curve[i] for i in (0, 12, 24, 36, 48, 60, 72) if i < n}
            res["ssim_frame0"] = round(ssim_luma(fa[0], fb[0]), 3)

    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        print(f"{args.a}: motion {res['a_motion']} audio {res['a_audio']}")
        if args.b:
            print(f"{res['b']}: motion {res['b_motion']} audio {res['b_audio']}")
            if not args.motion:
                print(f"PSNR mean {res['psnr_mean']} dB over {res['frames']} frames; "
                      f"SSIM frame0 {res['ssim_frame0']}")
                print("PSNR curve:", res["psnr_curve"])


if __name__ == "__main__":
    sys.exit(main())
