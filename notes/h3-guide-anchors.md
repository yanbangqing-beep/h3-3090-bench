# H3 切点靠 Add Guide 锚帧控制（2026-12-11 实测）

## 结论

提示词和 seed 都管不住切点；**`MiniMaxH3AddGuide` 能把指定帧锚成指定画面，切点就落在你给的帧号上**。

实测（`guide-spark`）：10 张纯色带数字图，锚在第 0/24/48/72/96/120/144/168/192/216 帧（24 fps = 每整秒），
544×960、243 帧、4 步、spark，`render_s 90.0`，峰值 23863 MiB，md5 `e577a7a1c37e2291eaa0c015cbdf15bd`。

- `cuts.py` 检出 19 个切点，全部落在整秒：0.04 / 1.00 / 1.04 / 2.00 / 2.04 / … / 9.00 / 9.04（每个切点被记两次，是 1 帧过渡）。
- 逐帧取锚点帧的平均色：0 帧 211,72,71 → 24 帧 208,152,62 → 48 帧 194,196,71 → … → 216 帧 217,90,165，
  与 10 张图的 HSV 色相序列一一对应，说明锚帧真的按 frame_idx 落位，不是巧合。

## 做法

1. 图放进 `ComfyUI/input/`（这里：`/home/hunter/Documents/Codex/2026-12-04/hi/work/pi-h3/ComfyUI/input/gNN.jpg`）。
2. 图节点 `MiniMaxH3AddGuide`：输入 `positive`（上一个 conditioning）、`latent`（ImageToVideo 的 LATENT 输出）、`frame_idx`、`vae`（视频 VAE）、`image`。
   返回 CONDITIONING，串联：第一张挂 `[i2v,0]`，之后每张挂上一个 AddGuide 的输出。
3. 最后一个 AddGuide 的输出接 `BasicGuider.conditioning`；`SamplerCustomAdvanced.latent_image` 仍然用 `[i2v,1]`。
4. 脚本：`/home/hunter/bench-h3/guide_run.py`（monkeypatch `bench.build`，参数 `<label> [seed] [attention]`），锚点清单 `/tmp/guides.json`。

## 踩过的坑

- **链接槽位必须是 int**：`[node_key, 0]`。写成 `[node_key, "0"]` 会 400 `prompt_outputs_failed_validation`，报错落在 `BasicGuider` 的 `guider` 输入上、`TypeError: list indices must be integers or slices, not str`，完全看不出是槽位类型问题（ComfyUI `execution.py` 里 `received_type = r[val[1]]`）。
- 长视频的 `length` 会吸附到 17k+5 网格：给 240 实际 243 帧（10.12 秒）。
- 引导图不必是真实画面：纯色 + 数字足够验证落位；要出片再换成分镜图。

## 非整秒锚点（12:00 实测）

锚点 0/30/66/100/140/180/210 帧（含末帧 243 的 10 秒片，`render_s 84.0`，md5 `4bc85430d252e714430be09678921a7b`）：

| 要求（秒） | 1.25 | 2.75 | 4.17 | 5.83 | 7.50 | 8.75 |
|---|---|---|---|---|---|---|
| 实测切点 | 1.29 | 2.75 / 2.79 | 4.21 | 5.83 / 5.92 | 7.50 / 7.54 | 8.75 / 8.83 |

- 偏差 1–2 帧，锚点帧都兑现了。
- **但片子里还有一层整秒切点**：1.08 / 2.08 / 3.08 / 4.08 / 5.08 / 6.08 / 7.08 / 8.08 / 9.08，即使锚点不在整秒上。
  提示词里那句「每个硬切落在整秒」的模型级节奏没有被锚帧盖掉，两层节奏叠在一起。
- 推论（待验）：要干净的切点布局，提示词里**不要写切点**，只给锚帧。

## 待验

- 提示词去掉切点描述后，是否只剩锚点这一层切点。
- 锚帧同时给音频（`audio` + `audio_vae`）能否把台词钉在指定帧。
- 锚帧同时给音频（`audio` + `audio_vae`）能否把台词钉在指定帧。
- 锚帧数量上限（这次 10 个没报错；`context_length`/显存上限未知）。

## 对照：提示词不写切点（12:03 实测）

`/tmp/p34-nocut.txt`（把「each hard cut on the whole second」换成「no fixed rhythm」，并删掉每镜的秒数），锚点仍是 0/30/66/100/140/180/210：

- `render_s 94.1`，md5 `2e4a161c19830e69a8824224f7b0dd3d`
- 检出 17 个切点：0.08 / 1.25 / 1.29 / 2.58 / 2.79 / 4.17 / 5.33 / 5.83 / 5.92 / 6.5 / 6.54 / 7.5 / 7.54 / 8.71 / 8.79 / 9.54
- **整秒那层切点（1.08/2.08/…）消失了**，说明整秒节奏来自提示词那句，不是模型固有。
- 6 个锚点全部兑现（1.25、2.75、4.17、5.83、7.5、8.75，误差 0–2 帧）。
- 但模型仍自己插了 4 刀：2.58、5.33、6.5、9.54。**锚帧保证你要的刀，不保证只有你的刀。**

注意：`guide_run.py` 里的提示词路径已被 sed 改成 `/tmp/p34-nocut.txt`，再跑其他稿要改回来。
