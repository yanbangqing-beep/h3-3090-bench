# H3 traps that cost us a run

Every entry here is something that actually happened on this machine, with the number
that shows it and a link to the note or run it came from. Symptom first, because that is
what you search for.

## `value_not_in_list: pi_h3_1_5_8step_dwd_adapter_int8_convrot.safetensors`

The bench script derives the adapter filename from the step count, so asking for 8 steps
asks for an 8-step file that is not in `models/loras/` (only the 2-step and 4-step DWD
adapters were downloaded). Fix: run 2 or 4 steps, or download the 8-step adapter first.
If you are writing a wrapper, fall back to the VAE decode path when the adapter is
missing instead of crashing.

Came from [`notes/h3-spark-vs-dense.md`](notes/h3-spark-vs-dense.md).

## The first render is about twice as slow, and restarting ComfyUI does not fix it

Same graph, same seed: **36.0 s** cold, **18.0 s** warm at 544×960 / 124 frames. The cost
is the OS page cache reading the weights from disk, not ComfyUI state, so restarting the
app keeps you warm. Compare runs only after the configuration has run once.

This trap also shows up inside a single node. First measurement of the CodecOPSD decode
switch was 7.06 s against 1.02 s for the alternative; on a warm card both were **1.02 s**.
The 6 s was `CLIPLoader` pulling a 15.7 GB text encoder for the first time.

Came from [`notes/h3-codecopsd.md`](notes/h3-codecopsd.md) and
[`HARDWARE.md`](HARDWARE.md).

## Everyone assumes a 16 GB card cannot run this. Ours finished

Started with `--reserve-vram 8` (~16 GB usable), the 5-second 544×960 run still finished
in **38.0 s** with a **17.4 GB** peak, 6% slower than the cold baseline on a full card.
H3's memory floor is the INT8 UNet, so capping headroom cost time rather than success.
That is a soft cap on a 24 GB card, not an 8 GB card; we have not run this on 8 GB.

Came from [README §What happens on 16 GB](README.md#what-happens-on-16-gb).

## "Peak VRAM does not grow with clip length" is only true for the runs we tried

Four runs peaked in a **22.2 to 23.3 GB** band and the 15-second clip did not peak above
the 5-second one on our prompt and seed. That is one prompt per row; do not read it as a
rule. Measure your own prompt before assuming a longer clip is free.

Came from [`results.jsonl`](results.jsonl) runs `06`, `15`, `20`.

## DWD saves the decode, not the DiT

The DWD UltraFrame head is usually introduced as a memory fix, because on 8 GB cards it
is what lets a 1080p single shot run at all. Those are other people's cards; what we can
show is ours: 1920×1088 / 124 frames with the head still peaks at **23.3 GB** on the 3090,
so the INT8 UNet, not the decoder, sets the floor at this size. Treat "DWD saves memory"
as "DWD moves the OOM further out", and expect to need quantised weights as well on any
card below 24 GB.

Came from [`notes/dwd-ultraframe-3090.md`](notes/dwd-ultraframe-3090.md).

## Timestamp cuts stop firing once a reference video is mounted

Without a reference video the cuts land at **2.04 s** and **4.12 s** against targets of
2.0 and 4.0. With one mounted, seed 42 turns the hard cut into a gradient tint (red 1.25 →
peak 2.0 → gone by 2.75) and seed 7 ignores the cut entirely. Two seeds plus one control.
If a cut has to land on the beat, do not mount a reference video for that shot.

Came from [`notes/h3-timestamp-cuts.md`](notes/h3-timestamp-cuts.md).

## `(S1)` / `(S2)` do not split voices

Two men tagged S1 and S2 came out at **125.0 Hz** and **124.0 Hz**, effectively one voice.
The same two lines with timbre words instead of tags measured **182 Hz** and **115 Hz**.
The label is a switch for the dialogue block, not a speaker selector: describe the voice.

Came from [`notes/h3-voice-differentiation.md`](notes/h3-voice-differentiation.md).

## A re-run gives the old result

ComfyUI reuses node results when the graph and inputs are byte-identical, so editing only
a comment or re-clicking Queue can leave you looking at the previous output. Change the
seed or a prompt character to force a fresh execution, and check the timestamp on the
output file.

Came from [README §The cache trap](README.md#the-cache-trap).

## An LLM next to H3 is time-shared, not co-resident

With H3 loaded the card sits at **15.4 GB** resident and 25 W idle, leaving 8.6 GB, enough
for an 8B Q4 model. During a render it peaks at **23.2 GB**, leaving ~0.8 GB. On 24 GB the
LLM has to be swapped out before a shot starts; true co-residency needs a 32 GB card.

Came from [README §Residency](README.md#residency-can-an-llm-live-next-to-h3).

## `comfy_aimdo` malloc graph errors (reported by other users, cause read in source)

Not our crash, but we traced it: `comfy_aimdo/malloc_graph.py` raises whenever any
`malloc_graph_*` call returns false, and `comfy/ldm/minimax/model.py` calls
`malloc_graph_begin` with a buffer allocated by `empty_like`, so step 2 replays step 1's
graph. Narrow test switch: `--disable-comfy-compiler` (in `comfy/model_prefetch.py` the
`else` branch just returns the graph). Proper fix inside a node:
`comfy.model_prefetch.pause_malloc_graph()`, which `model_animate2.py` already uses.

Came from [our comment on T8#33](https://github.com/T8mars/comfyui-minimax-h3-audio-T8/issues/33#issuecomment-7671566043).
