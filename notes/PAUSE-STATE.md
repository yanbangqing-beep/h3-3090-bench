# 暂停状态（2026-12-07 22:59，第 100 轮）

目标已暂停：X 账号 @qing392372 冲 50 粉，当前 **6 粉**，第 100/256 轮时用户要求「这个测试完先暂停」。

## 这次测试已完成的部分
- **tela v0.5.1 落地**：`/home/hunter/tela`，`doctor` 认 `RTX 3090 (sm_86)`；TE `qwen3vl_32b_minimax_h3_int4.safetensors` 14.7 GB 下完，sha256 `55aa13b2…6ac0a6b` 与 HF LFS oid 一致。
- **有效 A/B（544×960×124f、2 步、seed 1007、case50 提示词）**：
  - tela int8 + `--dwd-adapter` fold：墙钟 42 s、内部 29.0 s（DiT 14.47 / encode 4.93 / decode 0.23）、峰值 23,203 MiB
  - ComfyUI int8 + 2 步 Spark 基线：39.9 / 41.5 s、23.4–23.6 GB
  - tela int4 W4A4 裸跑：墙钟 36 s、内部 27.0 s（DiT 16.01 / encode 4.19 / decode 6.67）、峰值 15,803 MiB
- **作废数据**：int4 4 步 / 8 步（llama-server 抢显存导致中断，peak 23.8 GB 是叠加读数）。
- **产物**：`output/h3-tela/tela-int8-2step.mp4`、`tela-int4-bare-2step.mp4`、四张 PNG 帧；3090 侧在 `/media/hunter/文档/pi-H3/videos/tela/`。
- **未发帖**：tela 实测帖还没发——等用户看帧确认画面正常。已发的最后一条是互斥发现 https://x.com/qing392372/status/2129942433429606647

## 恢复时先做
1. `nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader` 确认 24 GB 空闲（llama-server 与 tela/ComfyUI 互斥）。
2. 用户确认帧后发 tela 帖（数字已经齐了，不需要重跑）。
3. 可选：补 int4 在 4/8 步的数（要独占 GPU）；MiniMini vs int8 的 PSNR 对照仍没做。
4. 待办积压：@fanju_ai 的 5090 列未到、PENDING-post5、Colab €50.28 退款回信、小红书 CORE 规则。

## 可复用入口
- `bash /home/hunter/tela/tela-ab.sh int8|int4 [prompt.txt]`
- `bash /home/hunter/tela/ab-all.sh`（先 `POST /free` 卸 ComfyUI 再跑两条）
- 下载：`/tmp/pdl2.py`（零块扫描续传 + 端点轮换）
