# H3 prompt tooling, as shipped

Notes on prompt-enhancement models for MiniMax H3, and what their ComfyUI workflows
actually require. No weights are vendored here.

## Gemma4-12B PE (Wuli-art)

<https://huggingface.co/Wuli-art/Gemma4-for-MiniMax-H3-Prompt-Extend>

A Gemma4-12B-IT fine-tune that rewrites a user request into the three-field H3 prompt
(`integrated_multimodal_description` / `overall_soundscape` / `non_diegetic_music`),
with separate FL2VA and Ref2VA ComfyUI workflows and BF16 / FP8 / Int8 weights
(13.0 GB for int8).

### What the workflow asks of your install

From `minimax_h3_gemma4_pe_fl2va.json` (32 nodes):

| Node | Note |
|---|---|
| `TextGenerateV2` | a text-generation node, **not** in a Nov 18 2026 ComfyUI checkout |
| `CLIPLoader` type `gemma4` + `stable_diffusion` | needs a ComfyUI new enough to know Gemma4 as a text encoder |
| `ComfyMathExpression`, `StringFormat`, `StringTrim` | for the duration / resolution prompt scaffolding |
| `MiniMaxH3ImageToVideo`, `MiniMaxH3SigmaShift`, `pi-Flow` sampler chain | the H3 side |

A `git log -1` on our benchmark install (a277b5b, Nov 18 2026) has neither
`TextGenerateV2` nor a `gemma4` CLIP type, so this workflow does not load there as-is.
Check your version before downloading 13 GB.

### The interesting part: the system prompt

The workflow carries the full rewriting spec in a `StringFormat` node (~8.3k chars).
It reads as a list of the things H3 punishes. The parts worth stealing even if you
never run the model:

- **Exact output shape.** Three fields, in order, nothing else. No headings, no
  markdown, no generation parameters.
- **Alignment line is quoted verbatim.** For FL2VA the first line must state that
  Picture 1 aligns with 0.00 s and Picture 2 with the final timestamp, two decimals.
- **`overall_soundscape`** is one English paragraph, 1–4 sentences, of ambient sound,
  physical action sounds and non-verbal human/animal sounds. It must not repeat
  dialogue, singing or diegetic music.
- **`non_diegetic_music`** is instrumentation, tempo, rhythm and dynamics only.
  Abstract mood words are explicitly banned, and music a subject can hear belongs in
  the description field instead.
- **Dialogue** goes in `<d>[Language] exact words</d>`, verbatim, never translated or
  corrected; speaker IDs `(S1)` are labels and only for characters that actually
  vocalise.
- **Shots**: `[Shot 1]` carries no timestamp; later shots need a strictly increasing
  timestamp inside the requested duration; add a cut only when it carries new
  information, otherwise use continuous camera motion.
- **Cross-cut speech** uses `<scenetrans>`, truncation by the video end uses `<cutoff>`.

## lightx2v 27B rewriter

<https://huggingface.co/lightx2v/MiniMax-H3-Prompt-Rewriter-Qwen3.8-27B-Ref2VA>

Qwen3.8-27B SFT, served with vLLM on its own GPU, 32768-token context including
reference image/frame tokens. It numbers references by array order (`image 1`,
`video 1`), samples 8 frames per video by default, and caps images + sampled frames at
50 per request.

## Why this matters on one 24 GB card

Measured on the 3090 in this repo: H3 sits at **15.4 GB idle** and peaks at **23.2 GB**
during a render, which leaves ~0.8 GB while rendering. A 12B PE (int8 ≈ 12 GB) and a
27B rewriter both exceed that, so prompt enhancement is a separate step: enhance,
unload, render.

Prompt length itself is nearly free: a 1466-character prompt cost **2.1 s** more than a
two-line one in the same cold-start setup (36.0 s → 38.1 s).
