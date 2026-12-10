#!/usr/bin/env python3
"""Audio/visual sync score for a clip: how well does loudness follow motion?

Why: people judge "音画同步" by ear, which is not reproducible. This turns it into a
number: take the per-frame pixel change (motion) and the per-frame audio RMS, then
report the Pearson correlation at lag 0 and the lag (in frames) that maximises it.
A synced clip (footsteps, impacts, whooshes) scores high; a clip with an unrelated
ambient bed scores near zero.

Usage:
  /usr/bin/python3 tools/av_sync.py clip.mp4 [clip2.mp4 ...] [--json]

Method: video decoded at 24 fps to 544x960 rgb24 (same path as compare.py), audio
decoded to 16 kHz mono s16le and binned to the same 24 fps grid. No numpy needed.
"""
import json
import math
import struct
import subprocess
import sys

FPS = 24
W, H = 544, 960
FRAME_BYTES = W * H * 3
AUDIO_RATE = 16000


def video_motion(path):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={FPS},scale={W}:{H}",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // FRAME_BYTES
    frames = [raw[i * FRAME_BYTES:(i + 1) * FRAME_BYTES] for i in range(n)]
    diffs = []
    for i in range(1, len(frames)):
        a, b = frames[i - 1], frames[i]
        total = 0
        for j in range(0, len(a), 3):
            total += abs(a[j] - b[j]) + abs(a[j + 1] - b[j + 1]) + abs(a[j + 2] - b[j + 2])
        diffs.append(total / (len(a) / 3) / 3)
    return diffs


def audio_rms(path, bins):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(AUDIO_RATE),
           "-f", "s16le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    samples = struct.unpack("<%dh" % (len(raw) // 2), raw)
    per_bin = max(1, AUDIO_RATE // FPS)
    out = []
    for b in range(bins):
        chunk = samples[b * per_bin:(b + 1) * per_bin]
        if not chunk:
            out.append(0.0)
            continue
        out.append(math.sqrt(sum(s * s for s in chunk) / len(chunk)))
    return out


def pearson(x, y):
    n = min(len(x), len(y))
    if n < 3:
        return 0.0
    x, y = x[:n], y[:n]
    mx, my = sum(x) / n, sum(y) / n
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    dx = math.sqrt(sum((a - mx) ** 2 for a in x))
    dy = math.sqrt(sum((b - my) ** 2 for b in y))
    if dx == 0 or dy == 0:
        return 0.0
    return num / (dx * dy)


def score(path, max_lag=12):
    motion = video_motion(path)
    rms = audio_rms(path, len(motion))
    base = pearson(motion, rms)
    best_lag, best = 0, base
    for lag in range(-max_lag, max_lag + 1):
        if lag == 0:
            continue
        m = motion[max(0, lag):]
        r = rms[max(0, -lag):]
        c = pearson(m, r)
        if abs(c) > abs(best):
            best, best_lag = c, lag
    return {"r_lag0": round(base, 3), "best_r": round(best, 3),
            "best_lag_frames": best_lag, "frames": len(motion),
            "motion_mean": round(sum(motion) / len(motion), 2) if motion else 0.0,
            "rms_mean": round(sum(rms) / len(rms), 1) if rms else 0.0}


def main(argv):
    as_json = "--json" in argv
    paths = [a for a in argv[1:] if not a.startswith("--")]
    out = {}
    for p in paths:
        s = score(p)
        out[p] = s
        if not as_json:
            print(f"{p}\n  r(lag 0) {s['r_lag0']:+.3f}   best {s['best_r']:+.3f} at {s['best_lag_frames']:+d} frames"
                  f"   motion {s['motion_mean']}  rms {s['rms_mean']}  ({s['frames']} frames)")
    if as_json:
        print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv)
