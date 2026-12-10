#!/usr/bin/env python3
"""Per-second motion profile for one or more clips.

Why: a single mean frame-difference hides *when* the motion happens. If a prompt
uses explicit timestamps ("0.0-1.5s turn head, 5.0-7.0s slash"), the interesting
question is whether the motion peaks land on those beats or whether the model
just spreads the same amount of movement evenly.

Usage:
  /usr/bin/python3 tools/motion_profile.py clip_a.mp4 [clip_b.mp4 ...] [--fps 24] [--json]

Prints one row per second: mean and peak RGB frame difference inside that second.
Same RGB decoding as tools/compare.py (ffmpeg -> rgb24 at 544x960 if the clip has
that aspect, otherwise its own size), so numbers are comparable with compare.py's
"motion mean/peak" line for the whole clip.
"""
import json
import subprocess
import sys

WIDTH = 544
HEIGHT = 960
FRAME_BYTES = WIDTH * HEIGHT * 3


def decode(path, fps):
    cmd = [
        "ffmpeg", "-v", "error", "-i", path,
        "-vf", f"fps={fps},scale={WIDTH}:{HEIGHT}",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // FRAME_BYTES
    return [raw[i * FRAME_BYTES:(i + 1) * FRAME_BYTES] for i in range(n)]


def frame_diff(a, b):
    # mean absolute difference over RGB bytes, cheap and monotone with motion
    total = 0
    for i in range(0, len(a), 3):
        total += abs(a[i] - b[i]) + abs(a[i + 1] - b[i + 1]) + abs(a[i + 2] - b[i + 2])
    return total / (len(a) / 3) / 3


def profile(frames, fps):
    diffs = [frame_diff(frames[i - 1], frames[i]) for i in range(1, len(frames))]
    per_second = []
    bucket = []
    for i, d in enumerate(diffs):
        bucket.append(d)
        if len(bucket) == fps:
            per_second.append({"t": len(per_second), "mean": sum(bucket) / len(bucket), "peak": max(bucket)})
            bucket = []
    if bucket:
        per_second.append({"t": len(per_second), "mean": sum(bucket) / len(bucket), "peak": max(bucket)})
    overall_mean = sum(diffs) / len(diffs) if diffs else 0.0
    overall_peak = max(diffs) if diffs else 0.0
    return {"seconds": per_second, "mean": overall_mean, "peak": overall_peak,
            "frames": len(frames), "fps": fps}


def main(argv):
    as_json = "--json" in argv
    fps = 24
    if "--fps" in argv:
        fps = int(argv[argv.index("--fps") + 1])
    paths = [a for a in argv[1:] if not a.startswith("--") and not a.isdigit()]
    out = {}
    for p in paths:
        prof = profile(decode(p, fps), fps)
        out[p] = prof
        if as_json:
            continue
        print(f"\n{p}")
        print(f"  whole clip: mean {prof['mean']:.2f}  peak {prof['peak']:.2f}  ({prof['frames']} frames @ {fps} fps)")
        print("  t(s)  mean   peak  bar")
        top = max((s["mean"] for s in prof["seconds"]), default=1) or 1
        for s in prof["seconds"]:
            bar = "#" * int(round(40 * s["mean"] / top))
            print(f"  {s['t']:>4}  {s['mean']:5.2f}  {s['peak']:5.2f}  {bar}")
    if as_json:
        print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv)
