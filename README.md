# MiniMax H3 on a single RTX 3090 (24 GB)

**English** | [简体中文](./README.zh.md)

Measured wall-clock times and VRAM peaks for MiniMax H3 video generation with the
pi-H3 1.5 step-distilled adapters, run in ComfyUI on one RTX 3090.

Everything here was produced on the same machine with the same prompt and seed.

每天一条实测，正结果和负结果都发（中文）：[@xiyou392372](https://x.com/xiyou392372)。

## Start here: reproduce a number in three steps

Grab the packed kit instead if you prefer a download: **[repro kit v1.0.0](https://github.com/yanbangqing-beep/h3-3090-bench/releases/latest)** — 4 workflows, 11 scripts, `results.jsonl`, and the evidence map.

1. Load `workflow-544x960-124f-2step-spark.json` into ComfyUI (API format, 17 nodes,
   uses the pi-H3 2-step adapter and the Spark sparse-attention node).
2. Submit it from the command line, which prints the wall clock and the output file:

   ```
   python3 tools/run-hyperflow.py --url http://127.0.0.1:8188 --steps 2 --prefix my2step --seed 1209
   ```

   The script is named after the first third-party LoRA it was written for, but it takes
   `--lora` and `--steps`, so it runs any H3 LoRA: pass
   `--lora minimax_h3_dmd_ref2va_8step_turbo_pruned.safetensors --steps 8` for the DMD
   turbo route. It rewires the decode to a plain `VAEDecode` because a third-party LoRA
   has no DWD head.
3. Compare two outputs frame by frame (motion energy, loudness, per-frame PSNR, SSIM):

   ```
   python3 tools/compare.py a.mp4 b.mp4 --motion --json
   ```

   PSNR here is measured in RGB and reads 1–2 dB lower than `ffmpeg`'s PSNR on Y. Do not
   mix the two columns in one table.

## At a glance

| Case | Wall clock | VRAM peak |
|---|---|---|
| 5 s 544×960, 2-step + sparse | **18.0 s** warm / 36.0 s cold | 23.3 GB |
| 5 s 768×1344, 2-step | **58.0 s** | 23.2 GB |
| 10 s 544×960, 2-step | 54.9 s | 22.5 GB |
| 15 s 768×1344, 2-step | 94.1 s | 22.2 GB |
| 5 s ~16 GB card (soft cap) | 38.0 s | 17.4 GB |

Every row above is a `label` in `results.jsonl` with its `render_s` and `vram_peak_gb`;
`notes/claims-and-evidence.md` maps each public number to the run it came from.

Three things that are easy to get wrong elsewhere: sparse attention is 2.1× at 8 steps
and saves **time, not memory**; the 2-step adapter and a 4-bit checkpoint are mutually
exclusive; and a 16 GB soft cap costs 6% wall clock, not a rejected run.

**Two timings, not one.** "Restart ComfyUI" does not clear the OS file cache, so the same
run costs very different wall-clock time depending on whether the weights are already in
memory:

- **warm / resident** — weights already in VRAM or page cache: 18.0 s for 544x960, 5 s
- **cold start** — first run after a restart with the disks not cached: 36.0 s

Every table below reports the **run time as measured**, and where it matters the text
says which. If you compare against a number from a fresh machine, expect the cold-start
figure. See *The cache trap* below for the other way timings lie.

## 2026-12-11 的六条结论（中文速览）

给从 X 转过来的读者：下面每条都有两个 seed 或两次配置，单次的没写进来。

| 结论 | 数字 | 详细 |
|---|---|---|
| 时间码准不准由**切点间隔**决定，不是点数 | 间隔 2.0 秒两 seed 全中（偏 1–3 帧）；1.6 秒第三刀必丢（4.8 → 6.08 / 5.17）；0.8 秒整体重排 | `notes/h3-timestamp-cuts.md` |
| 声音锚点可以钉在任意位置，误差不随时长放大 | 5 / 10 / 15 秒片，起点误差 ≤0.03 秒；13.30 秒的锚实测 13.30 | `notes/h3-audio-anchor.md` |
| 一条片能挂两个声音锚 | 目标 3.0 / 7.0 秒 → 实测 2.96 / 6.96，各偏 0.04 秒；代价 +10 秒渲染 | 同上 |
| **挂了参考视频，时间码就废** | seed 42 变渐变染色、seed 7 完全不动；不挂参考视频时两 seed 都是硬切 | 同上 |
| 同一 seed 是可复现的抽签号 | 同 seed 两次跑切点完全相同（2.04 / 4.12 / 6.12），md5 不同 | `notes/h3-timestamp-cuts.md` |
| 省显存的加速器在 24 GB 卡上是**买时间**不是省钱 | CodecOPSD 剪枝：48.0 秒 vs 不启用 36.0 秒（同尺寸 5 秒 4 步）；UltraFrame 在 2K 冷启动 156.1 秒 / 23.1 GB | 本仓库结果表 |

另加一条 2026-12-13 的：**竖屏 1080p 不是按面积涨价**，且长片比高分辨率更贵——720×1280 15 秒（362 帧）dense 4 步 837.1 秒（13.9 分钟）、spark 340.2 秒（5.7 分钟，省 59%），峰值 23.9 G 不 OOM；帧数只 ×2.92，dense 时间却 ×5.89。同一段 5 秒片从 544×960 升到 720×1280（像素 ×1.76），dense 4 步 66.0 → 142.1 秒（×2.15）、spark 4 步 36.0 → 82.3 秒（×2.29），峰值显存都是 23.8 G 上下——多付 22%–30% 的是算力，不是显存。详见 `notes/h3-vertical-720x1280.md`。

还有两条负结果，省得别人再踩：三锚大会链式接法会报 `list index out of range`（可用接法见笔记）；DMAD 8 步是 4 步的 2.06 倍耗时（70.1 秒 vs 34.0 秒）。

## Controlled experiments (2026-12-09)

Same reference image, same seed (1209), 544×960, 4 steps. One variable per run, and every
pair compared frame by frame, so the numbers below are differences between two outputs
of this model, not general claims about video models.

| One variable changed | What happened |
|---|---|
| motion adverb (`slowly` → `quickly`) | frame-to-frame difference 8.80 → 18.06 (**2.05×**); at 2 steps only 9.16 → 13.42 (**1.47×**) — the distilled step count flattens prompt control |
| 4 steps → 2 steps | PSNR 14.2 dB (Y), SSIM 0.39 — same order as changing the seed (12.6 dB / 0.32) |
| 3 s → 6 s | PSNR 12.3 dB from frame 0 on: a 3-second run does **not** preview a longer one |
| audio words only (`ambient` → `drums`) | picture re-sampled to 10.6 dB; loudness pinned at −14.0 dB in every variant |
| third-party 8-step LoRA (HyperFlow) | 544×960×124f: 8 steps 60.0 s, 4 steps 36.0 s, 2 steps 24.0 s — pi-H3's 2-step still wins at 18.0 s; `DWD Decode` fails without the LakonLab adapter patch |
| first frame supplied | frame 0 at 29.0 dB / SSIM 0.978, drifting to 16.5 dB by frame 72 (unrelated-clip baseline 8.6 dB) |
| prompt detail added (robe hem, window light, dust, room tone) | frame-to-frame difference 8.52 → 4.95 (**−42%**) at seed 1209 and 6.95 → 5.02 (**−28%**) at seed 1210; the detailed variant lands at 4.95 / 5.02 across the two seeds while the one-liner swings 8.52 / 6.95 — detail both damps motion and cuts seed variance; loudness −14.0 dB in all four runs |
| long prompt, motion words instead of scene detail | same length as the damped variant but frame-to-frame difference **8.20** vs **4.95** — a long prompt only damps motion when its extra words are static scenery, not when they describe the action |
| same seed, second draw (1209 vs 1210, identical prompt) | baseline motion 8.52 → 6.95 (**−18%**) — compare prompt variants only within one seed |

Practical reading: steps, duration and audio description are **re-draws, not refinements**.
Changing any of them gives you a different clip, so a cheap short/low-step run can only
tell you whether a prompt produces anything at all — it cannot preview the expensive run.
First-frame conditioning is the one hard constraint, and it only pins frame 0.

The local API also refuses `first_frame` together with `reference_images`
(`Choose either first/last frames or reference images.`), so "which one wins" has no
measurable answer on this path.

## Reproducing the numbers

`tools/compare.py` runs the same measurements the tables above come from:

```bash
/usr/bin/python3 tools/compare.py a.mp4 b.mp4            # motion, loudness, per-frame PSNR, SSIM
/usr/bin/python3 tools/compare.py a.mp4 --motion         # motion + loudness only
```

It resizes both clips to 544×960 RGB, so numbers are comparable across resolutions.
PSNR here is computed in RGB; `ffmpeg -filter_complex psnr` reports Y-only and reads
1–2 dB higher on the same pair — the notes always say which one a number is.

## Reproducing community prompts

The prompt library [awesome-minimax-h3](https://github.com/ZeroLu/awesome-minimax-h3) collects community cases with their original prompts. I re-ran two of them here verbatim (only `@` handles and hashtags removed), then ran one controlled variant of the second, all at 544×960, 10 s, 4 steps, seed 1209, T2VA:

| prompt | frame-to-frame diff | audio mean | speech-band RMS (300–3400 Hz) | transcription |
|---|---|---|---|---|
| `x-mm-h3-03` cliff-city speeder chase | **21.69 / peak 53.18** | −14.0 dB | — | instrumental |
| `x-mm-h3-02` street photographer | 15.90 / 40.09 | −14.5 dB | −19.99 dB | speaks the quoted line, then invents dialogue |
| `x-mm-h3-02` with only the camera language rewritten | **18.79 / 57.94** | −14.0 dB | −18.70 dB | invents even more dialogue |
| `x-mm-h3-02` with `Nobody speaks and there is no dialogue…` | 15.77 / 37.63 | −15.7 dB | −20.04 dB | still transcribes into full English sentences |

Three things this says: camera language is the strongest motion lever (same scene, +18% mean and +45% peak from rewriting only the camera moves); loudness wobbles in a 0.5 dB band regardless of dialogue or camera strength; and **explicitly forbidding speech does not remove the voice** — to get a clean track you have to swap the reference audio or replace the track afterwards.

## Timestamps: pacing tool, not a clock

Community advice says to write every shot with 0.1 s timestamps. Same content, same seed, 10 s at 544×960, 4 steps — one version with `0.0-1.5s … 5.0-7.0s slash …`, the other with the same five beats in plain prose:

| second | with timestamps | plain prose |
|---|---|---|
| 5 | **12.29** | 6.52 |
| 6 | **16.25 / peak 25.36** | 14.67 / peak 23.15 |
| whole clip | **7.87** | 6.66 |

Both versions peak at second 6, so timestamps did not move the beat — the model already paces by event order. What they did do is **pack it**: seconds 5–6 sum to 28.5 vs 21.2 (+35%). Write a time window when you want one move compressed and harder; write plain order when you just want the sequence. Per-second numbers come from `tools/motion_profile.py`, full write-up in `notes/h3-timestamps-pacing.md`.

Also visible in the same pair: more beats over more seconds *lowers* mean motion (3 s one-liner 8.52 vs this 10 s version 6.66) — a long take dilutes motion per frame, so keep shots short if you need density.

## Dialogue: the speaker label is the switch

`x-mm-h3-08` from the community library is five lines of dialogue on a couch. Verbatim, 5/5 lines come back exactly, split into five segments at 0.00 / 1.68 / 4.18 / 6.34 / 8.24 s. Rewrite the *same sentences* as flowing prose — no `JOEY:` / `CHANDLER:` labels, no `DIALOGUE:` block — and 0/5 lines survive: pronouns flip (`you`→`him`), `let's`→`How do I`, and the clip collapses to two segments.

| | `NAME: "line"` block | same words as prose |
|---|---|---|
| lines verbatim | **5 / 5** | 0 / 5 |
| segments | 5 | 2 |
| frame-to-frame diff | 2.63 / peak 7.01 | 2.16 / peak 5.14 |

Same dialogue at **2 steps** keeps all five lines verbatim too (frame diff 2.16 vs 2.63, audio −25.6 vs −20.0 dB) — dialogue does not need 4 steps, so talking-heads shots cost half the time. This also explains two earlier results: the street-photographer prompt quoted one line inline with no speaker → it spoke that line and invented the rest; and `Nobody speaks and there is no dialogue…` failed to mute the voice, because it never said who speaks what. Write `NAME: "..."` lines to lock a script; to silence the track you have to drop the quoted lines *and* use a mute reference audio. Full write-up in `notes/h3-dialogue-block-structure.md`.

## What 2 steps actually costs

`pi-H3` at 2 steps is not a degraded copy of 4 steps — it is a different take at half the wall time, and the loss is narrower than folklore says. Same prompt, same seed, 544×960×124:

| prompt type | 4 steps | 2 steps | change |
|---|---|---|---|
| camera-driven (cliff city chase) | 21.69 / peak 53.18 | **22.70 / 55.44** | **+4.7% motion** |
| dialogue (Joey & Chandler) | 2.63, lines 5/5 | 2.16, lines **5/5** | −18% motion, script intact |
| pacing adverbs (slowly→quickly) | 8.80→18.06 (**2.05×**) | 9.16→13.42 (**1.47×**) | **−28% control range** |

So motion and dialogue survive; **control precision is what degrades**. And 2 vs 4 steps at the same seed diverge to PSNR 12.31 dB / first-frame SSIM 0.39 — different composition, so never mix step counts inside one sequence. Details in `notes/h3-two-step-losses.md`.

## Is the audio actually synced? Measure it

`tools/av_sync.py` correlates per-frame pixel change with per-frame audio RMS on the same 24 fps grid, and reports the lag that maximises the correlation (pure Python, no numpy):

| clip | content | r (lag 0) | best |
|---|---|---|---|
| cliff city chase | fast camera and object motion | **+0.556** | +0.556 @ 0 |
| timestamp test, version A | a person's actions | +0.240 | +0.414 @ −9 |
| Joey & Chandler dialogue | static, talking heads | +0.100 | +0.171 @ −6 |
| street photographer | slow camera, ambience | **+0.040** | +0.173 @ −12 |

Sync is a property of the content, not of the model: fast physical action glues sound to motion, ambient scenes score near zero, and talking heads score low because a mouth moving barely changes pixels. Write the physical interactions if you want the sound to stick. Details in `notes/h3-av-sync-score.md`.

## Shot counts are advice; beats are control

A 5-second burst-cut montage asked for *exactly 9 shots, 8 hard cuts, one cut every 0.55 s* (community template
`x-mm-h3-07`, cut down to our 124-frame size; 544×960, 4 steps, seed 1401, text only). Cut detection is frame-diff
spikes (`bench-tools/cuts.py`): six spikes at 48.7–76.7, the next cluster only 22.6–27.2, so the threshold is not in doubt.

| asked | delivered |
|---|---|
| 9 shots / 8 hard cuts | **7 shots / 6 hard cuts** at 1.08, 1.67, 2.29, 3.08, 3.42, 4.25 s |
| one cut per ≈0.55 s | 0.59 / 0.62 / 0.79 / **0.34** / 0.83 s |
| cuts land on the music | **5 of 6 within 10–100 ms of an audio onset, median 40 ms** |
| 3 environments | yes — brightness per 20 frames 62.9 → 63.3 → 52.0 → 43.4 → 35.8 → 45.0 → 97.7 |

Shot counts, timestamps and other hard integers are approximations; rhythmic language is obeyed. Write the beat, not the count.
A second run repeated the same prompt plus the community trick `each cut reveals a distinct pose already in place`
(no motion started at or carried across a cut): **6 shots / 5 cuts** instead of 7/6 — still not 9, and the beat alignment held
(4 of 5 cuts within 10–50 ms, median 40 ms). So the structural phrasing does not make shot counts obey either.
One seed, one run, 5 s; onset detection is a 16.7 ms RMS-flux approximation, so the single 600 ms miss may be detection rather
than the model. Details in `notes/h3-shot-count-vs-beat.md`.

## Reading map

**New (2026-12-08):** a second engine on the same box — [tela vs ComfyUI](#cross-engine-tela-v051-on-the-same-machine-2026-12-08).
Short version: int8 + 2-step adapter runs at the same speed as ComfyUI; the 11.8 GB int4
checkpoint saves 7.6 GB of VRAM but cannot take a step adapter, and pays it back in VAE decode.


- `h3-3090-cheat-sheet-v2.png` — every measured config in one table, plus the three negative
  results and the two questions still open. Regenerated by `make-cheat-sheet-v2.py`.
- `notes/dwd-ultraframe-3090.md` — first 3090 run of DWD UltraFrame 1.1: 1080p 124 frames in
  106.6 s, peak 23.3 GB, and the install traps that cost two failed submissions.
- `tools/x-status.js` / `tools/x-reply.js` / `tools/x-thread-advance.js` / `tools/x-pin.js` — ego-browser scripts for reading follower counts, posting a verified reply, auto-advancing the pinned thread from `notes/x-thread-h3-3090.md` (counts `article` on the root tweet before/after), and pinning it.
- `notes/x-ui-gotchas.md` — driving x.com from a script: replies vs. new posts, why the
  tweet button "intercepts pointer events", and the two confirmation dialogs hiding in
  replacing a pinned post.
- `notes/h3-av-sync-score.md` — motion/loudness correlation separates content types (0.556 action vs 0.040 ambient).
- `notes/h3-two-step-losses.md` — 2 steps keeps motion (+4.7% on a chase) and every dialogue line, but cuts the adverb control range from 2.05× to 1.47× and yields a different take (PSNR 12.31 dB).
- `notes/h3-dialogue-block-structure.md` — the `NAME: "line"` block is what makes H3 read a script verbatim (5/5 vs 0/5 when rewritten as prose).
- `notes/h3-timestamps-pacing.md` — do 0.1 s timestamps move the motion peak? No: they compress it (+35% over the beat) while the peak stays where plain prose put it. Adds `tools/motion_profile.py`.
- `notes/h3-timestamp-cuts.md` — timestamps are the working control for shot count: four requested cuts produced four detected cuts, but positions drift to 1.12× the requested time (0.38 s late by the fourth cut), so the trick is relative spacing, not absolute timing. A 10.12 s render with the same timestamps produced the same four cuts (0.83/1.75/2.67/3.62 s), so the 1.12× gain is independent of clip length and the remaining 6.5 s stays one shot.
- `notes/h3-shot-count-vs-beat.md` — "exactly 9 shots" produced 7; adding the community's "each cut reveals a pose already in place" produced 6. Beat alignment survived both (median 40 ms), so rhythmic language is the reliable control.
- `notes/prefixstream-install-log.md` — PrefixStream installed and wired on the pi-H3 2-step graph: it runs, but the prefix is not consumed (continuation frame is further from the fed-overlap frame than from the previous clip's last frame) and no DiT KV cache is enabled.
- `notes/h3-montage-prompt-anatomy.md` — 拆 @aimikoda 20 镜模板：每镜中位 22.5 词、16/20 带显式运镜动词，给出「镜数兑现靠每镜密度」的待测假设。
- `notes/x-handoff-2026-12-10.md` — **交接单**：当前粉丝/关注、50 粉为何本次不可达（渠道对照数据）、明天七条队列的执行顺序、必须人工做的两件事。
- `notes/x-runbook.md` — @qing392372 运营手册：每天几点做什么、回复目标怎么选（互动量优先）、回复/置顶/关注三处「成功」怎么核对、失败即停规则，以及 12-07–12-10 的渠道效果证据表。
- `notes/x-cadence.md` — 22 天动作与粉丝变化的对照表：原创帖和 QT 都不分发，主动关注回关率约 9% 且被限流，回复别人帖子是唯一稳定通道（隔夜 +5）；附明天 4 条已排队的发帖时间和 `tools/x-send.sh`。
- `notes/h3-third-party-lora.md` — a third-party I2V anime LoRA loaded fine on the 2/4-step distilled adapter and changed the picture (per-frame diff 32 at 2 steps, 50 at 4, vs 16.7 for in-clip motion) yet did not shift style (saturation flat, 20% fewer colors) and cost +50% wall clock.
- `notes/h3-voice-differentiation.md` — `(S1)`/`(S2)` speaker tags do not split voices: two men tagged S1/S2 but undescribed came out 125.0 vs 124.0 Hz, while the same two lines with timbre words were 182/115 Hz. Add `tools/pitch_segments.py` for per-window F0.
- `notes/h3-official-guide-vs-measured.md` — lightx2v ships the writing guide its prompt rewriter was trained on; its `<d>[Language] …</d>` + `(Sx)` dialogue syntax and `At MM:SS.mmm` cut times work verbatim in our graph (6/6 lines exact, cuts within 40 ms), so it replaces our homemade `NAME:` convention rather than contradicting it.
- `notes/claims-and-evidence.md` — every number quoted from this account, with the run
  label it came from. Author-reported figures are marked as such.

## Hardware

| | |
|---|---|
| GPU | RTX 3090, 24 GB |
| RAM | 32 GB DDR4 |
| Driver / stack | CUDA 12.x, ComfyUI 0.46, PyTorch 2.x |
| Sampling | `nvidia-smi` polled at 1 Hz for VRAM / power / temp |

## Models

| Role | File |
|---|---|
| Text/vision encoder | `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` |
| Video UNet (fl2va) | `minimax_h3_fl2va_pruned_int8_convrot.safetensors` |
| Video UNet (ref2va) | `minimax_h3_ref2va_pruned_int8_convrot.safetensors` |
| Step adapter (2 / 4 step) | `pi_h3_1_5_{2,4}step_dwd_adapter_int8_convrot.safetensors` |
| Video VAE | `minimax_h3_video_vae_int8_convrot.safetensors` |
| Audio VAE | `minimax_h3_audio_vae_fp32.safetensors` |
| Sparse attention | `MiniMaxH3SparkAttentionSM86`, `topk_ratio=0.2`, `topk_blocks=228`, `min_tokens=12288`, video side only |

`dense` = no sparse attention. `spark` = the sparse attention node above.

## Results

### 544×960, 124 frames (5 s), seed 42

| Family | Steps | Attention | Time | VRAM peak |
|---|---|---|---|---|
| fl2va | 2 | dense | 48.0 s | 23.31 GB |
| fl2va | 2 | spark | **18.0 s** (warm) | 23.33 GB |
| fl2va | 4 | dense | 66.0 s | 23.29 GB |
| fl2va | 4 | spark | **30.0 s** | 23.33 GB |
| ref2va | 4 | dense | 64.0 s | 23.47 GB |
| ref2va | 4 | spark | 36.0 s | 23.37 GB |
| ref2va | 8 | dense | 132.1 s | 23.35 GB |
| ref2va | 8 | spark | 62.0 s | 23.37 GB |

Sparse attention is worth **2.1×** at 8 steps and 1.7–2.7× at 2–4 steps. It saves time,
not memory: VRAM is flat at ~23 GB either way.

Timings in this table are the flat **warm** case (weights resident). Add about 18 s the
first time you run after a restart; the ratio between the rows does not change.

### Resolution trade-off (ref2va, 8 steps, dense, 124 frames)

| Resolution | Time | VRAM peak |
|---|---|---|
| 480×832 | 92.1 s | 23.44 GB |
| 544×960 | 132.1 s | 23.35 GB |
| 720×1280 | 313.0 s | 23.30 GB |

### Longer clips (fl2va, spark)

| Length | Frames | 2 steps | 4 steps | 4-step cost |
|---|---|---|---|---|
| 5 s | 124 | 18.0 s (warm) | 30.0 s (warm) | 1.67× |
| 10 s | 243 | 54.9 s | 94.1 s | 1.71× |
| 15 s | 362 | 94.1 s | 136.1 s | **1.45×** |

Longer clips amortise the extra steps: going 10 s → 15 s adds 42 s of render but
5 s of footage. Rendering long and cutting beats assembling many 5 s clips.

### 768p (768×1344, 124 frames, fl2va, spark)

| Steps | Time | VRAM peak |
|---|---|---|
| 2 | **58.0 s** | 23.19 GB |
| 4 | **70.0 s** | 22.63 GB |

A single 3090 does 768p 5 s in 58 s — **not** in "under 40 s". Claims in that range are
usually a shorter clip, a smaller resolution, or a warm cache.

### What happens on 16 GB

ComfyUI started with `--reserve-vram 8` (8 GB held back, ~16 GB usable), same graph,
cold cache:

| Setting | Time | VRAM peak |
|---|---|---|
| 544x960, 2-step + sparse, 24 GB, first run after restart | 36.0 s | 23.33 GB |
| 544x960, 2-step + sparse, 24 GB, weights already resident | **18.0 s** | 23.20 GB |
| 544x960, 2-step + sparse, ~16 GB, first run after restart | **38.0 s** | 17.42 GB |

It runs, and the cost is small: **about 1.06x** against the same cold-start baseline —
GPU utilisation drops to 54% while weights stream from system RAM, but the wall clock
barely moves. This is a software cap, not a real 16 GB card, so treat it as a lower
bound on what 16 GB allows.

### Residency (can an LLM live next to H3?)

Measured with models loaded and the card idle for 20 s after a render:

- **15.4 GB resident**, 25 W idle → 8.6 GB still free, enough for an 8B Q4 LLM
- **23.2 GB peak during a render** → ~0.8 GB left

So on 24 GB the two models are **time-shared, not co-resident**: the LLM must be swapped
out before a shot starts. A 32 GB 5090 is what makes true co-residency possible — the
difference between the cards is headroom, not speed.

## The cache trap

ComfyUI reuses node results when the graph and inputs are byte-identical. A re-run then
finishes in seconds and the number is meaningless — one of our own rows recorded
**8.0 s for a 15 s clip** that way, with VRAM at 13.7 GB, i.e. nothing was actually rendered.
Interrupted jobs poison the next measurement too.

Rules learned the hard way:

1. Restart ComfyUI between runs (`systemctl --user restart pi-h3-comfyui`) and let
   `/system_stats` answer before submitting.
2. Change the seed or the output prefix when re-running the same graph.
3. Treat any result that is faster than a shorter clip at the same settings as suspect.

`16-fl2va-4step-spark-15s` in `results.jsonl` is kept as `ok=false`-adjacent evidence:
its label says 4 steps but the run used 2, and the timing was a cache hit. Use
`18-fl2va-4step-spark-15s` instead.

## Other limits worth knowing

- **The 8-step adapter does not exist for fl2va.** `17-fl2va-8step-dense-10s-firstframe`
  fails with `value_not_in_list: pi_h3_1_5_8step_dwd_adapter_int8_convrot.safetensors`.
  Only ref2va has an 8-step adapter in this setup.
- **Video-reference generation caps output at 258 048 pixels** (448×576). Attempting
  544×960 is rejected: `Maximum pixel area for a video reference is 258048`. The
  keyframe/text path has no such cap and reaches 544×960 with audio.
- Text encoder + UNet + two VAEs on 24 GB leaves no room for a second model while
  rendering.

## Same prompt at 3 / 5 / 10 seconds (2026-12-10)

Two prompts, seed 1209, 2 steps, 544×960, only `length` changed (73 / 124 / 243 frames).
Frame-diff density came out 16.06 / 12.99 / 12.48 for a parkour shot but 5.24 / **3.68** / 4.89 for
a slow taiji/courtyard shot — the second set is non-monotone, so duration is not a density knob;
the 20–30% swing sits at the same scale as changing seed. What did replicate in both sets is the
cost structure: 3 s costs the same as 5 s (24.0/26.0 s and 36.1/28.0 s of wall clock) while 10 s
costs about twice (48.1/50.1 s). Probe at 5 s, and change content — not duration — when a shot
feels too static. `notes/h3-duration-density.md`, `bench-tools/density.py`, card
`output/x-cards/duration-density.png`.

## Cross-engine: tela v0.5.1 on the same machine (2026-12-08)

Same prompt, same seed (1007), 544x960, 124 frames, 2 sampling steps. tela is a
single-binary C++/CUDA engine, so "no Python node graph" is the only structural difference.

| Engine | Weights | Steps | Step adapter | Wall | Engine-internal | VRAM peak |
|---|---|---|---|---|---|---|
| ComfyUI 0.46 + Spark | int8 20.97 GB | 2 | pi-H3 DWD 2-step | 40–41.5 s | — | 23.4 GB |
| ComfyUI 0.46 + Spark | **w6a8 15.98 GB** | 2 | pi-H3 DWD 2-step | **34.3 s** | 21.98 dB vs int8 | 23.5 GB |
| tela | int8 20.97 GB | 2 | pi-H3 DWD 2-step (`:fold`) | 42 s | 29.0 s (DiT 14.5, encode 4.9, decode 0.2) | 23.2 GB |
| tela | int4/W4A8 11.77 GB | 2 | **none** — cannot be folded | 36 s | 27.0 s (DiT 16.0, encode 4.2, decode 6.7) | **15.8 GB** |

Two things fall out of this table:

1. **The 2-step adapter and the 4-bit checkpoint are mutually exclusive.** pi-H3's DWD
   adapters rewrite DiT weights, so they only fold into an unquantized INT8/BF16 base.
   On the pre-quantized W4A4 file `self_contained=true` leaves nothing to fold:
   `--dwd-adapter` answers *":fold LoRAs cannot be applied to a pre-quantized W4A4
   checkpoint"*, and `:branch` answers *"requires ':fold' on an INT8/BF16 base"*.
   Choosing 11.8 GB therefore means giving up 2-step sampling.
2. **The memory win is real, the speed win is context-dependent.** int4 saves 7.6 GB
   but pays a full INT8 VAE decode (6.7 s vs 0.2 s with the DWD head). Net wall clock is
   36 s vs 42 s — not the 2.4–3.2x the engine's 4090 chart suggests.

Other tela numbers worth having: FL2VA with int8 + 2-step adapter 33.1 s;
1080p (1920x1088, 124 frames) 163.6 s, i.e. 31.7 s per output second;
`--lora ...:fold` on int8 18.6 s / `:branch` on W4A4 14.4 s for a 48-frame clip;
image mode fails on this install (`blocks.0.attn.qkv_proj.weight has shape [21504, 2688],
expected [21504, 5376]`).

Details and the full capability matrix: [notes/tela-3090.md](notes/tela-3090.md),
[notes/tela-modes-lora-provenance.md](notes/tela-modes-lora-provenance.md).

## Files

- `results.jsonl` — every run, one JSON object per line, fields explained above
- `workflow-544x960-124f-2step-spark.json` — the exact ComfyUI graph, importable
- `post-length-cost.png` / `post-length-cost-en.png`, `post-coresidency.png` — summary cards

## Reproducing

Load the workflow JSON, check the model filenames against your install, restart ComfyUI,
then submit once. Times are wall-clock from submit to the last frame written, including
model load; a warm run is much faster and not comparable.

Measured 2026-12-07; cross-engine section 2026-12-08. Hardware and numbers only — no cherry-picking of seeds; seed 42 throughout.

## Notes

- [claims-and-evidence.md](notes/claims-and-evidence.md) — every number quoted here and on X, mapped to the run label it came from. Rows marked *author* are someone else's measurement, not ours.
- [tela-3090.md](notes/tela-3090.md) — the tela timeline: install, the 4.88 GB stall, the truncated-text-encoder trap, and the adapter/4-bit incompatibility.
- [tela-modes-lora-provenance.md](notes/tela-modes-lora-provenance.md) — capability matrix, LoRA fold vs branch results, and where each weight file actually came from (checked by exact byte size).
- [helio-h3-ultra.md](notes/helio-h3-ultra.md) — the Helio sub-3-bit H3 release, its real VRAM caps, and the 7.80 GB emulation trick.

## License

Scripts, workflow JSON and the generator in `tools/` are MIT, see [LICENSE](LICENSE).
Measured tables, notes and the cards under this repo are CC BY 4.0 — reuse with a link
back here.
