# Spark attention on top of DWD UltraFrame at 1080p: +4%, nothing else

Date: 2026-12-07 16:57 CST
Setup: `05_DWD_UltraFrame_RTX3090_24GB_Starter.json` (1920×1088, 124 frames, 2+1 Fast) with `MiniMaxH3SparkAttentionSM86` injected between the int8 UNet loader and `DWDUltraFrameLoader`:

```
2 UNETLoader -> 24 MiniMaxH3SparkAttentionSM86 -> 3 DWDUltraFrameLoader -> ...
mode=speed, steps=3, warmup_ratio=0, topk_mode=topk_ratio, topk_ratio=0.2,
topk_blocks=228, dense_layers=0, min_tokens=12288, strict=true,
dense_backend=inherit, tail_granularity=query, reblock_layout=q_reuse_k,
sparse_scope=target-video, producer_chunk=16384, chunk_path=none
```

## Result

| run | wall time (cold start) | peak VRAM |
|---|---|---|
| UltraFrame, dense attention | 106.6 s | 23864 MiB |
| UltraFrame + Spark | **102.1 s** | 23852 MiB |

The node did engage — ComfyUI log:

```
[Spark-H3] installed ComfyUI-native producer on 50 H3 blocks (profile speed, mode full,
sparse scope target-video, producer chunk 16384, chunk path none, tail dense,
anchor float32, approximation query, midpoint legacy, reblock q_from_k, Top-K 20%,
warmup 0%, dense backend inherit, dense blocks none, KJ low-VRAM off)
```

So the 2.1× that sparse attention buys on the 8-step dense 544×960 path (132.1 → 62.0 s) does **not** carry over here: at 1080p with a 3-step sampler, attention is a small slice of the wall clock, and the remaining cost is int8 GEMMs, the second-stage upscale+refine, the text encoder pass and the fixed cost of loading 19.5 GiB of weights. Peak VRAM is identical — the sparse path saves FLOPs, not weights.

## Caveat

`topk_blocks=228` is a fixed budget tuned on 10 s 768p. At 1080p × 124 frames the block count is much larger, so the effective ratio is below 20% — i.e. this run is a *lower* bound on the sparse ratio, and it still barely moves. Raising `topk_ratio` to 0.5 would trade fidelity for a few more seconds; not tested.
