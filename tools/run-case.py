#!/usr/bin/env python3
"""Submit one API-format workflow, time it, sample VRAM, print a results.jsonl line.

This is the minimal harness behind the numbers in results.jsonl: no ComfyUI client
library, no plugins, just `/prompt` and `/history`, plus `nvidia-smi` polled while the
job runs. Runs on the ComfyUI host.

    python3 tools/run-case.py workflow-864x480-124f-2step-spark.json \
        --label 27-fl2va-2step-spark-864x480 --steps 2 --attention spark

`render_s` is wall clock from POST to finished history entry, which is what the README
tables quote. Cold and warm runs differ by 2x on the same config, so say which one you
are doing: `--note cold` / `--note warm` ends up in the label, not silently in the number.
"""
import argparse
import json
import pathlib
import subprocess
import sys
import threading
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent


def post(url, payload):
    req = urllib.request.Request(url + "/prompt", data=json.dumps({"prompt": payload}).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


def history(url, pid):
    with urllib.request.urlopen(f"{url}/history/{pid}") as r:
        return json.loads(r.read())


def sample_vram(stop, out):
    """Peak `memory.used` in MiB, polled at 100 ms — the same interval the tables quote."""
    peak = 0.0
    while not stop.is_set():
        try:
            txt = subprocess.run(
                ["nvidia-smi", "--query-gpu=memory.used,power.draw,temperature.gpu",
                 "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=5).stdout.strip().split("\n")[0]
            mem, power, temp = [float(x) for x in txt.split(",")]
            peak = max(peak, mem)
            out["power_peak_w"] = max(out.get("power_peak_w", 0.0), power)
            out["temp_peak_c"] = max(out.get("temp_peak_c", 0.0), temp)
        except Exception:
            pass
        time.sleep(0.1)
    out["vram_peak_gb"] = round(peak / 1024, 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workflow")
    ap.add_argument("--url", default="http://127.0.0.1:8188")
    ap.add_argument("--label", required=True)
    ap.add_argument("--steps", type=int)
    ap.add_argument("--attention", default="spark")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--note", default="")
    ap.add_argument("--timeout", type=float, default=1800)
    args = ap.parse_args()

    g = json.loads(pathlib.Path(args.workflow).read_text())
    g = g.get("prompt", g)
    for node in g.values():
        ins = node.get("inputs", {})
        if args.steps is not None and "steps" in ins:
            ins["steps"] = args.steps
        if args.seed is not None and "noise_seed" in ins:
            ins["noise_seed"] = args.seed

    out = {}
    stop = threading.Event()
    sampler = threading.Thread(target=sample_vram, args=(stop, out), daemon=True)
    t0 = time.time()
    pid = post(args.url, g)["prompt_id"]
    sampler.start()
    entry = None
    while time.time() - t0 < args.timeout:
        h = history(args.url, pid)
        if pid in h and h[pid].get("status", {}).get("completed"):
            entry = h[pid]
            break
        time.sleep(0.2)
    stop.set()
    sampler.join(timeout=2)

    # Wall clock comes from ComfyUI's own execution timestamps, not from the POST: if the
    # queue was busy, POST-to-finish includes the wait and the number stops being comparable
    # to the rest of results.jsonl. Fall back to POST-to-finish only when they are missing.
    span = {}
    for name, payload in (entry or {}).get("status", {}).get("messages", []):
        if name in ("execution_start", "execution_success") and isinstance(payload, dict):
            span[name] = payload.get("timestamp")
    if span.get("execution_start") and span.get("execution_success"):
        wall = round((span["execution_success"] - span["execution_start"]) / 1000, 1)
        basis = "execution_start→execution_success"
    else:
        wall = round(time.time() - t0, 1)
        basis = "post→finish (no timestamps in history)"

    cfg = g["5"]["inputs"] if "5" in g else {}
    row = {
        "label": args.label + (f"-{args.note}" if args.note else ""),
        "family": "fl2va",
        "steps": args.steps,
        "attention": args.attention,
        "width": cfg.get("width"),
        "height": cfg.get("height"),
        "frames": str(cfg.get("length", "")),
        "seed": args.seed,
        "render_s": wall,
        "power_peak_w": round(out.get("power_peak_w", 0.0), 2),
        "temp_peak_c": round(out.get("temp_peak_c", 0.0), 2),
        "secs": round(cfg.get("length", 0) / 24, 2),
        "vram_peak_gb": out.get("vram_peak_gb"),
    }
    print(json.dumps(row, ensure_ascii=False))
    print(f"timing basis: {basis}", file=sys.stderr, flush=True)
    print("append with:  echo '<line above>' >> results.jsonl", flush=True)


if __name__ == "__main__":
    main()
