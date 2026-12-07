# Veo/Gemini 结构化提示词喂给 H3（2026-12-07）

来源：X 上的 Veo 3 提示词库 `songguoxs/awesome-video-prompts`（案例 50 = @azed_ai 的赛博公寓全息界面，案例 46 = @azed_ai 的黏土定格比尔博）。这两个案例在 Gemini/Antigravity 圈被当作「结构化提示词模板」流传，结构是 `shot / subject / scene / visual_details / cinematography / audio / dialogue` 七段 JSON。

## 关键结论

H3 不接受这套 JSON 结构，只接受三行式：`integrated_multimodal_description`（连续镜头描述）、`overall_soundscape`、`non_diegetic_music`。要把 Veo 提示词搬过来，必须做**结构降维**：镜头与主体合成一段叙事，audio 段拆成环境声与配乐两行，dialogue 改成描述里的引号台词（H3 不读独立的 dialogue 字段）。

内容本身可以原样保留——七段 JSON 的每一段都能找到 H3 对应位置，代价是丢掉「每个参数单独可控」的能力。

## 实测（现网 ComfyUI 0.46.0 / 8188，minimax_h3_fl2va int8 + Spark 2 步 + DWD 解码）

| 案例 | 配置 | 耗时 | 峰值 | 输出 |
| --- | --- | --- | --- | --- |
| 案例50 赛博公寓 | 544×960×124f / 2 步 / seed 2042 | 39.9 s | 23401 MiB | `gemini_case50_00001_.mp4` 2.2 MB，带 AAC 音轨 |
| 案例46 黏土比尔博 | 544×960×124f / 2 步 / seed 2046 | 29.0 s | 23409 MiB | `gemini_case46_00001_.mp4` 3.9 MB，带 AAC 音轨 |

两条都是 `mp4a` 音轨 + `avc1` 视频轨，说明 soundscape 行确实被渲染成音频。

## H3 改写要点（两个案例的成品见 /tmp/wf-case50.json、/tmp/wf-case46.json 的 node 5）

- 保留 `lens` / `camera_movement` / `frame_rate` 的具体值写进描述句（24mm 广角、50mm 环绕、90mm 微距、dolly + tilt up），这些是 H3 能吃的细节。
- `audio.music` → `non_diegetic_music`；`audio.ambient` + `sound_effects` 合并成 `overall_soundscape` 一句。
- `dialogue.line` 不要单独给，写进描述："...says, \"I smell you, thief...\""，H3 会在对白里说出来。
- 明确写 "no text on screen" 一类限制词可省，H3 本来就不爱出字。

帖：https://x.com/qing392372/status/2129922971238068238
