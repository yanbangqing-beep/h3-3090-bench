#!/usr/bin/env python3
"""Keep HARDWARE.md honest about results.jsonl.

Two failure modes this catches, both of which have bitten this repo before:

1. A number in the prose drifts from the run it claims to describe (the 768x1344 incident:
   a table said 768x1344 where the measured run was 544x960).
2. `results.jsonl` gets reordered or a line inserted, and every `#L<n>` link in HARDWARE.md
   now points at a neighbouring run — silently, because the link still resolves.

    python3 tools/check-consistency.py      # exit 1 on drift
"""
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results.jsonl"
HARDWARE = ROOT / "HARDWARE.md"

lines = RESULTS.read_text().splitlines()
labels = {}
for i, line in enumerate(lines, 1):
    if line.strip():
        labels[i] = json.loads(line)["label"]
total = len(labels)

text = HARDWARE.read_text()
problems = []

# 1. The stated row count must match the file.
stated = re.search(r"(\d+)\s+rows? in \[`results\.jsonl`\]", text)
if stated and int(stated.group(1)) != total:
    problems.append(f"HARDWARE.md says {stated.group(1)} rows, results.jsonl has {total}")

# 2. Every linked run id must land on a line whose label contains it.
link_re = re.compile(r"\[`([^`]+)`\]\([^)]*results\.jsonl#L(\d+)\)")
for shown, ln in link_re.findall(text):
    ln = int(ln)
    label = labels.get(ln)
    if label is None:
        problems.append(f"link to L{ln} for `{shown}`: line is empty or missing")
        continue
    probe = shown.replace("…", "|").split("|")
    ok = all(p in label for p in probe if p)
    if not ok:
        problems.append(f"link to L{ln} says `{shown}` but that line is `{label}`")

# 3. Any run id mentioned in backticks inside the table must be linked.
for row in text.splitlines():
    if not row.startswith("|") or "results.jsonl" in row and "case" in row:
        continue
    if "[`" in row:
        continue
    for tok in re.findall(r"`([^`]+)`", row):
        if re.match(r"^[0-9]{2}-", tok):
            problems.append(f"unlinked run id `{tok}` in a table row")

# 4. The "Citing this data" table is a promise: every row must match its run.
by_label = {}
for line in lines:
    if line.strip():
        r = json.loads(line)
        by_label[r["label"]] = r

CITE = ROOT / "README.md"
CITE_ZH = ROOT / "README.zh.md"
row_re = re.compile(r"^\|\s*([0-9]+)×([0-9]+)\s*\|\s*([0-9]+)\s*\|\s*(dense|spark)\s*\|\s*([0-9]+)\s*\|\s*([0-9.]+)\s*(?:s|秒)\s*\|\s*([0-9.]+)\s*GB\s*\|\s*`([^`]+)`")
for path in (CITE, CITE_ZH):
    if not path.exists():
        continue
    body = path.read_text()
    rows = [ln for ln in body.splitlines() if row_re.match(ln)]
    if not rows:
        problems.append(f"{path.name}: no citing table rows found (table moved or broken)")
        continue
    for row in rows:
        w, h, frames, attn, steps, secs, vram, label = row_re.match(row).groups()
        run = by_label.get(label)
        if run is None:
            problems.append(f"{path.name}: citing row names `{label}`, not in results.jsonl")
            continue
        want = (f"{run['width']}×{run['height']}", str(run["frames"]), run["attention"],
                str(run["steps"]), float(run["render_s"]), float(run["vram_peak_gb"]))
        got = (f"{w}×{h}", frames, attn, steps, float(secs), float(vram))
        if want != got:
            problems.append(f"{path.name}: citing row `{label}` says {got}, results.jsonl says {want}")

# 5. The shareable card (cheat-sheet-rows.json) must quote the same numbers as the ledger.
CARD = ROOT / "cheat-sheet-rows.json"
if not CARD.exists():
    problems.append("cheat-sheet-rows.json is missing; the card could be regenerated from stale numbers")
else:
    try:
        card_rows = json.loads(CARD.read_text())
    except Exception as e:
        problems.append(f"cheat-sheet-rows.json does not parse: {e}")
        card_rows = []
    linked = 0
    for row in card_rows:
        label = row.get("label")
        if not label:
            continue
        linked += 1
        run = by_label.get(label)
        if run is None:
            problems.append(f"cheat sheet row `{row['cfg']}` cites {label}, not in results.jsonl")
            continue
        secs = float(row["secs"].split()[0])
        mem = float(row["mem"].split()[0])
        if abs(secs - float(run["render_s"])) > 0.05 or abs(mem - float(run["vram_peak_gb"])) > 0.05:
            problems.append(f"cheat sheet row `{label}` says {secs} s / {mem} GB, results.jsonl says "
                            f"{run['render_s']} s / {run['vram_peak_gb']} GB")
    print(f"card: {linked} linked rows checked")

# 6. The planner's fit has to stay honest: refit without each run and predict it back.
try:
    import importlib.util
    spec = importlib.util.spec_from_file_location("h3plan", ROOT / "tools" / "plan.py")
    planner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(planner)
    by_backend = {}
    for r in planner.load():
        if r["_skip"]:
            continue
        by_backend.setdefault(r["attention"], []).append(r)
    loo_all = []
    for backend, basis in by_backend.items():
        pts = [(r["width"] * r["height"] * r["frames"], r["steps"], r["render_s"]) for r in basis]
        for i in range(len(pts)):
            rest = pts[:i] + pts[i + 1:]
            got = planner.fit(rest)
            if not got:
                continue
            guess = math.exp(got[0]) * pts[i][0] ** got[1] * pts[i][1] ** got[2]
            loo_all.append(abs(guess - pts[i][2]) / pts[i][2])
    if loo_all:
        loo_all.sort()
        med = loo_all[len(loo_all) // 2]
        worst = loo_all[-1]
        print(f"planner: leave-one-out median {med:.0%}, worst {worst:.0%}")
        if med > 0.30 or worst > 1.5:
            problems.append(f"planner fit degraded: leave-one-out median {med:.0%}, worst {worst:.0%} "
                            "(tools/plan.py no longer describes these runs)")
except Exception as e:
    problems.append(f"planner check could not run: {e}")

if problems:
    print("\n".join(problems))
    print(f"\nresults.jsonl: {total} runs")
    sys.exit(1)
print(f"OK — {total} runs, {len(link_re.findall(text))} run-id links all resolve to the right line")
