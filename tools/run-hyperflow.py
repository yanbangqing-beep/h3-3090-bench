#!/usr/bin/env python3
"""Run MiniMax-H3 with the third-party HyperFlow 8-step LoRA instead of pi-Flow 2-step.

Rewires workflow-544x960-124f-2step-spark.json in place:
  * the pi-H3 adapter loader becomes a plain LoRA loader for HyperFlow
  * the pi-Flow scheduler becomes a BasicScheduler (simple, 8 steps)
  * sigma shift / spark attention stay as they were, spark told about 8 steps

Usage (on the ComfyUI host):
    python3 run-hyperflow.py --url http://127.0.0.1:8188 --prefix hyperflow --prompt-file p.txt
"""
import argparse, json, time, urllib.request, urllib.error, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent / "workflow-544x960-124f-2step-spark.json"
LORA = "minimax_h3_hyperflow_8step_v1.0_comfyui_pruned_bf16.safetensors"


def build(prompt=None, seed=None, steps=8, lora=LORA, prefix="hyperflow"):
    g = json.loads(BASE.read_text())["prompt"]
    g["6"] = {"class_type": "LoraLoaderModelOnly",
              "inputs": {"model": ["4", 0], "lora_name": lora, "strength_model": 1.0}}
    g["8"]["inputs"]["steps"] = steps
    # pi-H3's DWD decoder needs the LakonLab adapter patch; without it ComfyUI errors
    # "No DWD pixels for this latent", so decode through the plain video VAE instead.
    g["14"] = {"class_type": "VAEDecode", "inputs": {"samples": ["13", 0], "vae": ["2", 0]}}
    g["9"] = {"class_type": "BasicScheduler",
              "inputs": {"model": ["8", 0], "scheduler": "simple", "steps": steps, "denoise": 1.0}}
    g["17"]["inputs"]["filename_prefix"] = prefix
    if prompt:
        g["5"]["inputs"]["prompt"] = prompt
    if seed is not None:
        g["10"]["inputs"]["noise_seed"] = seed
    return g


def post(url, payload):
    req = urllib.request.Request(url + "/prompt", data=json.dumps({"prompt": payload}).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=60))
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode()[:2000], file=sys.stderr)
        raise


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8188")
    ap.add_argument("--prompt-file")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--steps", type=int, default=8)
    ap.add_argument("--prefix", default="hyperflow")
    ap.add_argument("--lora", default=LORA, help="LoRA filename in models/loras")
    a = ap.parse_args()
    prompt = pathlib.Path(a.prompt_file).read_text().strip() if a.prompt_file else None
    g = build(prompt, a.seed, a.steps, lora=a.lora, prefix=a.prefix)
    t0 = time.time()
    r = post(a.url, g)
    pid = r["prompt_id"]
    while True:
        time.sleep(2)
        try:
            h = json.load(urllib.request.urlopen(f"{a.url}/history/{pid}", timeout=30))
        except Exception:
            continue
        if pid in h:
            dt = time.time() - t0
            outs = h[pid].get("outputs", {})
            files = [v for o in outs.values() for v in o.get("images", []) + o.get("gifs", []) + o.get("videos", [])]
            print(json.dumps({"wall_clock_s": round(dt, 1), "outputs": files}, ensure_ascii=False))
            return
        if time.time() - t0 > 900:
            print("timeout", file=sys.stderr); sys.exit(1)


if __name__ == "__main__":
    main()
