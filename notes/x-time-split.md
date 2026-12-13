# 一条片的时间都花在哪（2026-12-13，节点级拆分）

方法：连 ComfyUI 的 `/ws` 收 `executing` 事件，按节点起点算每段耗时（`/history` 只给总时长，不给节点）。脚本 `/home/hunter/bench-h3/split_run.py`、`split480.py`。纯标准库实现 WebSocket 握手，家里没装 websocket-client。

## 720×1280、124 帧、dense 2 步、seed 42（热机）
| 节点 | 秒 | 占比 |
|---|---|---|
| SamplerCustomAdvanced | 47.5 | 70% |
| VAEDecode（视频） | 14.9 | 22% |
| SaveVideo | 4.9 | 7% |
| VAEDecodeAudio | 0.2 | — |
| 合计 | 67.6 | |

## 480×832 同配置（冷启动，含 9.2 秒模型/条件装载）
| 节点 | 秒 |
|---|---|
| MiniMaxH3ReferenceToVideo（装载） | 9.2 |
| SamplerCustomAdvanced | 20.2 |
| VAEDecode | 7.6 |
| SaveVideo | 3.5 |
| 合计 | 40.8 |

## 结论
- **解码 + 存盘固定吃掉 25–30%**：720p 是 29%，480p 是 28%（折算掉装载后）。所谓「不算 VAE 解码的秒数」和实际出片是两个数，比时间必须说清是哪一段。
- 像素 ×2.3（0.40M → 0.92M）→ 采样 ×2.35、解码 ×1.96，解码比采样更接近线性。
- 之前记的 2 步 84.5 秒（`results.jsonl` 里 `44-ref2va-2step-dense-720x1280`）是冷启动口径；热机重跑 67.6 秒。**报时间要标冷/热**，差 25%。
- 想让 2 步更快，先看这 22% 的解码（换更快 VAE / 降输出分辨率），继续压步数的边际收益已经很小（4→8 只 +4% 运动量那条）。

