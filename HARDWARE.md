# MiniMax H3 on consumer cards — measured rows

Every row here is one person's actual run, with the stack that produced it and a link to where the number
lives. **Five rows you can trace are worth more than fifty you can't**, so the rule is strict: a row needs
card, VRAM, ComfyUI + adapter + attention versions, a case (resolution × frames × steps), wall clock, and
`nvidia-smi` peak. If the raw line isn't published, the row doesn't belong here — which is why every
run id below is a link to the exact line in [`results.jsonl`](results.jsonl).

Currently **27 rows in [`results.jsonl`](results.jsonl)** — that sentence and every `#L<n>` link are checked by `tools/check-consistency.py`, so they cannot quietly drift apart.

To add yours: open an issue with the **Add a benchmark row** template (it asks for exactly those fields),
or send a PR editing this file. Numbers on a different stack are fine — H3's numbers move 2× between
step-distilled and stock sampling, so the column that matters most is the one naming the stack.

## RTX 3090 (24,122 MiB) — Ampere, sm_86

Linux, driver 620.73.04, 31 GB RAM, Ryzen 9 5900X. ComfyUI `0.46.0` (`a277b5b`), comfy-aimdo `0.6.0`
(DynamicVRAM active), torch `2.12.1+cu130`, ComfyUI-piFlow `1.4.3` (pi-H3 **1.5**), ComfyUI-Spark-H3 `0.2.0`.
Checkpoints: `fl2va_pruned_int8_convrot` + `qwen3vl_32b nvfp4_awq` + `pi_h3_1_5_2step_dwd_adapter_int8_convrot`.
"Warm" = weights already in the OS page cache; "cold" = first run after boot.

| case | steps | attention | wall | peak | run id (links to the line in `results.jsonl`) |
|---|---|---:|---|---:|---|
| 544×960, 124f (5.17 s) | 2 | Spark | **18.0 s** (warm) | 23.33 GB | [`06-fl2va-2step-spark`](https://github.com/yanbangqing-beep/h3-3090-bench/blob/master/results.jsonl#L2) |
| 544×960, 124f | 2 | Spark | 36.0 s (cold) | 22.68 GB | [`23-…-coldctl`](https://github.com/yanbangqing-beep/h3-3090-bench/blob/master/results.jsonl#L24) |
| 544×960, 124f | 2 | dense | 48.0 s | 23.31 GB | [`05-fl2va-2step-dense`](https://github.com/yanbangqing-beep/h3-3090-bench/blob/master/results.jsonl#L1) |
| 544×960, 124f | 4 | Spark | 30.0 s | 23.33 GB | [`08-fl2va-4step-spark`](https://github.com/yanbangqing-beep/h3-3090-bench/blob/master/results.jsonl#L4) |
| 544×960, 124f | 4 | dense | 66.0 s | 23.29 GB | [`07-fl2va-4step-dense`](https://github.com/yanbangqing-beep/h3-3090-bench/blob/master/results.jsonl#L3) |
| 768×1344, 124f | 2 | Spark | 58.0 s | 23.19 GB | [`19-…-768x1344`](https://github.com/yanbangqing-beep/h3-3090-bench/blob/master/results.jsonl#L20) |
| 768×1344, 124f | 4 | Spark | 70.0 s | 22.63 GB | [`20-…-768x1344`](https://github.com/yanbangqing-beep/h3-3090-bench/blob/master/results.jsonl#L21) |
| 544×960, 243f (10.1 s) | 2 | Spark | 54.9 s | 22.45 GB | [`13-…-10s-firstframe`](https://github.com/yanbangqing-beep/h3-3090-bench/blob/master/results.jsonl#L13) |
| 544×960, 362f (15.08 s) | 2 | Spark | 94.1 s | 22.17 GB | [`15-…-15s`](https://github.com/yanbangqing-beep/h3-3090-bench/blob/master/results.jsonl#L15) |
| 544×960, 362f (15.08 s) | 4 | Spark | 136.1 s | 22.60 GB | [`18-…-15s`](https://github.com/yanbangqing-beep/h3-3090-bench/blob/master/results.jsonl#L19) |
| 544×960, 124f, `--reserve-vram 8` | 2 | Spark | 38.0 s | 17.01 GB | [`21-…-16g-emul`](https://github.com/yanbangqing-beep/h3-3090-bench/blob/master/results.jsonl#L22) |
| ref2va, 544×960, 124f | 8 | dense → Spark | 132.1 → 62.0 s | 23.35 GB | [`01`](https://github.com/yanbangqing-beep/h3-3090-bench/blob/master/results.jsonl#L5), [`04`](https://github.com/yanbangqing-beep/h3-3090-bench/blob/master/results.jsonl#L8) |

Three notes that the table does not show, all of which cost us a re-run to learn:

- **Peak VRAM is not a function of duration.** 5 s sits at 23.33 GB, 15 s at 22.17 GB. Sizing a card for
  the 15 s case and then running 5 s clips is how you OOM.
- **Cold vs warm is a 2× factor** and restarting ComfyUI does not reset it — it is the OS page cache, not
  the process.
- The `--reserve-vram 8` row is what a **physical 16 GB card** would see as a lower bound: it completes, at
  roughly the cold-start wall clock. It is an emulation on a 24 GB card, not a measurement on 16 GB silicon.
- **Every row above was taken with the GPU otherwise idle.** On 2026-12-13 we re-timed the same stack at
  864×480 / 124 frames while another model was resident (18.7 GB held by the ComfyUI process) and got
  **42.4 s** and **40.9 s** on two consecutive runs — versus **18.0 s** for 544×960 / 124 frames on an idle
  card, i.e. fewer pixels but 2.3× the wall clock, and no cold/warm split at all because the model was
  evicted between runs. Those two runs are **not** in `results.jsonl`: a shared card changes the number.
  If you are comparing against this table, check `nvidia-smi` first — an idle card is part of the config.
  On 12-13 the block was a separate long-lived process (`pi-h3/.venv/bin/python`, 14.9 GB) sitting outside
  ComfyUI, so freeing ComfyUI's own cache would not have been enough — check `--query-compute-apps`, not just
  the ComfyUI queue.

## A cost curve, so you can predict your own case

Four warm runs on the same stack (2-step DWD + Spark, standard prompt, weights in page
cache) fit `render ≈ 1.07e-11 × (pixels × frames)^1.57`, within ±7% over a 3× range:

| case | measured | fit |
|---|---:|---:|
| 544×960, 124f | 18.0 s | 18.6 s |
| 544×960, 243f | 54.9 s | 53.5 s |
| 544×960, 362f | 94.1 s | 99.9 s |
| 768×1344, 124f | 58.0 s | 54.2 s |

`python3 tools/scaling-fit.py` reproduces it. The practical multipliers are the useful part,
because they are bigger than people expect:

- **Double the clip length → 3.05× the time**, not 2× (124f → 243f: 18.0 → 54.9 s).
- **Double the pixels → 3.22× the time** (544×960 → 768×1344 at the same 124f: 18.0 → 58.0 s).

So "15 s is 3× a 5 s clip" is right, and "1080p costs 2× 540p" is wrong by half again. Half
of every budget question here is a resolution question.

## Other published numbers (not re-verified here)

Listed because they exist and are traceable; we have not reproduced them, and they are on different stacks,
so do not put them in the same column as the rows above without reading them first.

- **RTX 5070 12 GB**, pi-H3 1.0 on ComfyUI 0.45.6/0.47.1, 42-run A/B + 768p baselines + LPIPS:
  [Lakonik/ComfyUI-piFlow#52](https://github.com/Lakonik/ComfyUI-piFlow/issues/52)
- **8 GB laptop** class, VRAM traps and workarounds: official
  [`h3-8gb-traps`](https://github.com/MiniMax-AI/awesome-minimax-h3-integration) entry
- **22 GB Turing (sm_75)**, W4A8 mixed + Turbo 4-step: [`minimax-h3-turing`](https://github.com/IvenKooLab/minimax-h3-turing)

## Why this file exists

The H3 discourse is full of numbers that were measured on a different card, a different step count, or with
a cold cache, and then repeated as if they were comparable. The cheap fix is a table where the stack is part
of the row. If you run H3 on a card that is not here, yours is the row that someone with the same card will
search for.
