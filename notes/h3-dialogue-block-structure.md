# 台词能不能原样念出来？取决于有没有「角色名：台词」这个结构块

社区提示词库 `awesome-minimax-h3` 里的 `x-mm-h3-08`（Joey & Chandler 坐沙发上聊「AI 能不能替代我们」）是这批里对白最整齐的一条：五句台词，一句一行，前面带 `JOEY:` / `CHANDLER:`。

我把它原样跑了一遍，然后**只做一件事**：把这五句台词从 `DIALOGUE:` 结构块改成连贯叙述（`Joey asks if AI could replace them. Chandler tells him AI cannot replace him…`），内容、人物、场景、风格一个字没少，只是不再逐行标注说话人。

## 结果

| | A 版：`JOEY:` / `CHANDLER:` 结构块 | B 版：同样的内容写成叙述 |
|---|---|---|
| 转写 | `Could A.I. replace us?` / `Joey, A.I. cannot replace you.` / `Nothing can replace you.` / `Because I'm too good.` / `Sure, let's go with that.` | `AI could be replacing.` / `AI cannot replace him.` / `Nothing can replace him.` / `Oh, when that is because he is too good.` / `How do I go with that?` |
| 台词还原 | **5 / 5 句逐字** | 0 / 5 句完整，代词全错（you→him、let's→How do I） |
| 切分 | 5 段，起止 0.00 / 1.68 / 4.18 / 6.34 / 8.24 s | 只有 2 段，0–5 s 和 5–10 s |
| 帧差 | 2.63 / 峰值 7.01 | 2.16 / 峰值 5.14 |
| 音量 | −20.0 dB | −18.7 dB |

## 结论

1. **「角色名：台词」是硬开关。** 同样的文字，标了说话人 → 五句一字不差、还按说话顺序切成五段；改成叙述 → 代词和语气全丢，只剩大意。
2. **不是「引号」也不是「长短」决定的。** A、B 两版都引号都有、字数接近；差别只有 `NAME:` 前缀和独立成行的 `DIALOGUE:` 块。
3. **每句的时长是被句子长度自然决定的**：A 版五段 1.68 / 2.50 / 2.16 / 1.90 / 1.84 秒，念完一句接一句，没有留白、没有抢话。
4. **对话类片子动作极低**：帧差 2.63，是我测过最低的一档（追车 21.69、街拍 15.90）。要看人物表演就写对白，想看运动就别指望对话戏。

## 之前的两个观察，在这里被解释清楚

- 街拍那条（`x-mm-h3-02`）的台词是**引号里一句带过**，没有说话人标签 → 模型念了引号那句，剩下的自己编。
- 否定测试里写 `Nobody speaks and there is no dialogue…` 关不掉人声 —— 因为它没给「谁在说、说什么」，模型只能继续自产台词。

**要让模型闭嘴，正确做法是删掉所有引号内容并给一条无对白的参考音轨；要让台词精确，写成 `NAME: "..."` 逐行块。** 光写否定句没用。

## 跑法

544×960、10 秒（243 帧 24 fps）、4 步、seed 1209、T2VA、无参考图；提示词逐字照抄（只去掉原帖里的 `@` 和 hashtag）；转写用本机 Whisper（`transcribe_media`，en）。

产物：`tmp/lib-case08/joey-chandler.mp4`（2,082,270 B）、`tmp/lib-case08/joey-prose.mp4`（1,969,510 B）。
