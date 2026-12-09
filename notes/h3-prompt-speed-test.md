# H3 速度副词对运动幅度的影响（3090，2026-12-09）

## 目的

验证「戒慢词」这条流传的说法：提示词里的慢速副词会不会真的把动作压小。

## 方法

- 同一张角色参考图 `ast_1987df0c4d8c4f918246ae439e728749`（灰袍青年，全身）。
- 同一 seed（1209）、同 4 步、544×960、3 秒、gen 参数全同。
- 唯一变量是动作副词：
  - A：`walks slowly and gently toward the camera, calm and deliberate steps`
  - B：`walks quickly and sharply toward the camera, urgent fast steps`
- 指标：相邻帧灰度绝对差均值（缩放到 272×480 后计算），脚本 `/tmp/motion_energy.py`。

## 结果

| 条件 | 帧数 | 相邻帧差均值 | 峰值 |
|---|---|---|---|
| slowly, gently | 73 | 8.45 | 15.32 |
| quickly, sharply | 73 | 17.90 | 40.19 |

比值 **2.1 倍**。构图、人物身份、镜头位置基本不变，变化集中在动作幅度和节奏上。

## 结论与限制

- 速度副词是可测量的旋钮，不是玄学；「戒慢词」的说法在 H3 上成立。
- 只测了一组 seed、一个动作（向前走），不能外推到奔跑、打斗或运镜。
- 帧差均值同时包含主体运动、噪点和光影抖动，不等于「动作速度」；比值比绝对值更有意义。
- 产物：`tmp/prompt-speed/slow.mp4`、`fast.mp4`、`cmp.mp4`（左右拼接 + 标签）。
