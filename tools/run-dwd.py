#!/usr/bin/env python3
"""Run a ComfyUI UI-format workflow through the HTTP API.

Generic converter: reads /object_info, maps widgets_values positionally to the
widget-type inputs (required then optional, in declaration order), resolves
links to [node_id, slot], skips MarkdownNote-style nodes, then submits and
polls while sampling VRAM. Point BASE at your server (default 127.0.0.1:8188).

Usage:
  python3 run-dwd.py WORKFLOW.json --label a \
      --set '8:0=3+1 Cinema (4 steps — Max Quality)' \
      --set '8:6=48' --set '23:0=dwd_ultraframe/threepone_a' \
      [--vae-decode-from 20]   # replace node 20 with VAEDecode(from its samples)
"""
import argparse
import json
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8188"


def get(path):
    return json.load(urllib.request.urlopen(BASE + path, timeout=30))


def post(path, payload):
    req = urllib.request.Request(
        BASE + path,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        return json.load(urllib.request.urlopen(req, timeout=60))
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        raise SystemExit(f"HTTP {e.code} {path}: {body[:4000]}")


LINK_TYPES = {
    "MODEL", "CLIP", "VAE", "LATENT", "IMAGE", "VIDEO", "NOISE", "GUIDER",
    "SAMPLER", "SIGMAS", "CONDITIONING", "AUDIO", "MASK", "CLIP_VISION",
}
SKIP_NODES = {"MarkdownNote", "Note"}


def is_widget(spec_type):
    if isinstance(spec_type, list):
        return not (spec_type and spec_type[0] in {"IMAGE", "VIDEO", "AUDIO"})
    if spec_type in LINK_TYPES:
        return False
    # newer ComfyUI declares combos as ["COMBO", {options, ...}]
    if spec_type in {"COMBO", "COMFY_DYNAMICCOMBO_V3", "COMFY_AUTOGROW_V3_DUMMY"}:
        return True
    if spec_type.startswith("COMBO_"):
        return True
    if spec_type.startswith("COMFY_") or spec_type.startswith("AUTOGROW"):
        return False  # autogrow sockets are links, not widgets
    return spec_type in {"INT", "FLOAT", "STRING", "BOOLEAN"}


def build_api(workflow, info):
    links = {}
    for link in workflow.get("links", []):
        # [link_id, from_node, from_slot, to_node, to_slot, type]
        links[link[0]] = (link[1], link[2])

    api = {}
    for node in workflow.get("nodes", []):
        ntype = node["type"]
        if ntype in SKIP_NODES:
            continue
        spec = info.get(ntype)
        if not spec:
            raise SystemExit(f"node type not installed: {ntype}")
        inputs = {}
        # linked inputs first
        for inp in node.get("inputs") or []:
            if inp.get("link") is not None and inp["link"] in links:
                src, slot = links[inp["link"]]
                inputs[inp["name"]] = [str(src), slot]
        # widget inputs in schema order
        widgets = list(node.get("widgets_values") or [])
        wpos = 0
        schema = spec["input"]
        for section in ("required", "optional"):
            for name, decl in (schema.get(section) or {}).items():
                if not is_widget(decl[0]):
                    continue
                # widget slots are stored in widgets_values even when the socket
                # is linked (the UI keeps both), so always consume the slot.
                if name in inputs:
                    wpos += 1
                    continue
                if wpos < len(widgets):
                    inputs[name] = widgets[wpos]
                    wpos += 1
                elif section == "required":
                    opts = decl[0] if isinstance(decl[0], list) else decl
                    raise SystemExit(f"{ntype}.{name} has no widget value (have {widgets})")
        api[str(node["id"])] = {"class_type": ntype, "inputs": inputs}
    return api


def apply_set(api, expr):
    node_slot, value = expr.split("=", 1)
    node_id, slot = node_slot.split(":")
    entry = api.get(node_id)
    if entry is None:
        raise SystemExit(f"no node {node_id}")
    if not slot.isdigit():
        if slot not in entry["inputs"]:
            raise SystemExit(f"node {node_id} has no input {slot!r}; has {list(entry['inputs'])}")
        entry["inputs"][slot] = value
        return slot
    spec_inputs = list(entry["inputs"])
    idx = int(slot)
    key = spec_inputs[idx] if idx < len(spec_inputs) else None
    if key is None:
        raise SystemExit(f"node {node_id} has only {spec_inputs}")
    entry["inputs"][key] = value
    return key


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workflow")
    ap.add_argument("--label", default="run")
    ap.add_argument("--set", action="append", default=[], metavar="NODE:SLOT=VALUE")
    ap.add_argument("--vae-decode-from", default=None,
                    help="replace this DWDUltraFrameDecode node with VAEDecode")
    args = ap.parse_args()

    info = get("/object_info")
    wf = json.load(open(args.workflow))
    api = build_api(wf, info)

    for expr in args.set:
        key = apply_set(api, expr)
        print(f"set {expr.split('=')[0]} -> {key}={expr.split('=',1)[1][:60]}")

    if args.vae_decode_from:
        nid = args.vae_decode_from
        samples = api[nid]["inputs"]["samples"]
        api[nid] = {"class_type": "VAEDecode", "inputs": {"samples": samples, "vae": ["5", 0]}}
        print(f"node {nid} -> VAEDecode(samples={samples}, vae=node5)")

    peak = [0]
    stop = threading.Event()

    def sample():
        while not stop.is_set():
            try:
                out = subprocess.run(
                    ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                    capture_output=True, text=True, timeout=5,
                ).stdout.strip()
                if out:
                    peak[0] = max(peak[0], int(out.splitlines()[0]))
            except Exception:
                pass
            time.sleep(0.5)

    t0 = time.time()
    threading.Thread(target=sample, daemon=True).start()
    res = post("/prompt", {"prompt": api})
    pid = res["prompt_id"]
    print("queued", pid)
    while True:
        time.sleep(3)
        hist = get(f"/history/{pid}")
        if pid in hist:
            break
        if time.time() - t0 > 3600:
            raise SystemExit("timeout")
    stop.set()
    wall = time.time() - t0
    entry = hist[pid]
    status = entry.get("status", {})
    print(json.dumps({
        "label": args.label,
        "prompt_id": pid,
        "wall_s": round(wall, 1),
        "peak_mib": peak[0],
        "status": status.get("status_str"),
        "completed": status.get("completed"),
        "outputs": entry.get("outputs", {}),
    }, ensure_ascii=False, indent=1)[:3000])


if __name__ == "__main__":
    main()
