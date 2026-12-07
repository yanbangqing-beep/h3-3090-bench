# An H3 prompt skeleton you can paste

Distilled from the rewriting spec that ships inside the Gemma4 PE ComfyUI workflow
(see `README.md` here) and from MiniMax's own H3 writing guide. Three fields, in this
order, nothing else.

```
integrated_multimodal_description:
[Shot 1] <visual style>. <subject and wardrobe, described once and kept>. <initial
composition: framing, lens feel, light direction>. <the action, as a continuous path
through the shot, paced to fill the whole duration>. <camera behaviour: motion type,
and only then amplitude/speed if they matter>. <diegetic sound tied to what is visible>.
[Shot 2] At 00:04.200, <what the cut reveals that the previous shot could not>.
<action and camera as before>.

overall_soundscape:
<one paragraph, 1–4 sentences: room tone and ambience, the physical action sounds, and
non-verbal human/animal sounds. No dialogue, no singing, no music.>

non_diegetic_music:
<1–3 sentences of instrumentation, tempo, rhythm, dynamics. No mood adjectives. Use
N/A if there is none.>
```

## The rules that actually cost you renders

1. **Field order is fixed.** `integrated_multimodal_description`, then
   `overall_soundscape`, then `non_diegetic_music`. No headings, no bullet lists, no
   parameters mixed in.
2. **`[Shot 1]` takes no timestamp.** Every later shot starts with a strictly
   increasing `At 00:03.500,` that lies inside the requested duration.
3. **Cut only when it buys information** — a new viewpoint, place, time, state or
   story beat. Otherwise keep one continuous camera move. Dissolves and wipes must be
   asked for explicitly.
4. **`overall_soundscape` is not the music field.** Ambience, impacts, cloth, breath,
   footsteps. Dialogue and music are excluded from it.
5. **`non_diegetic_music` describes sound, not feeling.** "Slow solo cello over a
   sustained low drone, 68 BPM, rising in the last four seconds" — not "melancholic".
   Music a character can hear belongs in the description instead.
6. **Speaker IDs are labels, not new characters.** `(S1)`, `(S1,S2)` for simultaneous
   speech; do not assign one to a character who never vocalises.
7. **Dialogue is quoted, never rewritten:** `<d>[Chinese] 原话</d>`. Language tag plus
   the exact words, unchanged in spelling and punctuation. Voiceover states that the
   on-screen character's lips stay closed.
8. **Speech across a cut** gets `<scenetrans>` on both sides; speech cut off by the end
   of the video gets `<cutoff>`.
9. **Keyframes bind at their timestamp only.** For FL2VA the first line must say which
   picture aligns with which time; the rest of the shot derives style from the
   reference rather than contradicting it.
10. **Length is nearly free.** On one 3090 a 1466-character prompt cost 2.1 s more than
    a two-line one (36.0 s → 38.1 s cold start). Write the detail; it is not the
    bottleneck.

## Worked example (5 s, single continuous shot)

```
integrated_multimodal_description:
[Shot 1] Photoreal handheld documentary look, 35 mm, shallow depth of field. A woman
in her early thirties, dark bob, olive raincoat over a grey sweater, walks away from
camera down a narrow hutong alley after rain. Wet brick and puddles hold the last of
the afternoon light; a single bare bulb above a door on the left is already on. She
steps around a puddle, glances up at the bulb, and keeps walking until she reaches the
alley mouth. The camera follows behind her at shoulder height, slight sway, slowing as
she slows, and holds on her back as she stops. Footsteps in shallow water, a bicycle
bell far behind, water dripping from an awning.

overall_soundscape:
Rainwater ticking off tiled eaves into puddles, her footsteps shifting from brick to
water and back, the soft rub of the raincoat, a distant bicycle bell, and one door
closing somewhere off-screen.

non_diegetic_music:
A low sustained cello drone at 60 BPM, joined by sparse muted piano notes every second
beat, both fading out over the final second.
```
