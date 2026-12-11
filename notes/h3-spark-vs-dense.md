# spark vs dense：干净计时（12-11 14:00）

同一条片：544×960、124 帧、4 步、seed 42、fl2va，交替跑（spark,dense）×3，避免温度/占用漂移。

| 轮次 | spark | dense |
|---|---|---|
| 1 | 36.0 s | 42.0 s |
| 2 | 28.0 s | 44.0 s |
| 3 | 28.1 s | 44.0 s |

- 稳定值：spark ≈ 28.0 s、dense ≈ 44.0 s → **1.57×**。
- **首跑预热**：spark 第一次多 8 秒；只看第一轮会得出 1.17×，只看第 2/3 轮是 1.57×。
- 之前 4 步测出 1.39×、8 步 2.13×，都是单次测量 + 别的客户端占卡的产物，作废。
- 显存几乎无差：spark 23374–23867 MiB、dense 23846–23851 MiB（同一量级）。
- SM 时钟 1920–1980 MHz，跨度 3%，不足以解释 2 秒级差异。

## 8 步跑不了（12-11 14:02）

`bench.py` 按步数拼 DWD 适配器名，8 步要 `pi_h3_1_5_8step_dwd_adapter_int8_convrot.safetensors`，ComfyUI 适配器列表里没有 → `value_not_in_list`。当前 loras 目录只有 2/4 步适配器。要测 8 步得先补这个文件，或让 bench 在缺失时回退到 VAE 解码路径。

## 8 步数据的来路（14:08 核实）

`results.jsonl` 里 8 步都是 **ref2va** 家族、544×960×124：`01-ref2va-8step-dense` 132.1 s（SM 1965）、`04-ref2va-8step-spark` 62.0 s（1905）→ 2.13×。同配置换提示词再跑一次是 80.0 s（`14-wushu-8step-spark-5s`，1935）→ **同配置单次测量噪声 29%**。

fl2va 8 步跑不了，是因为 fl2va 路径要 DWD 解码、按步数拼 `pi_h3_1_5_8step_dwd_adapter_int8_convrot.safetensors`，而 loras 目录只有 2/4 步适配器。ref2va 路径不需要 DWD，所以 8 步数据是有效的。

## 14:09 8 步 ref2va 复测被抢占

想给 8 步做交替三次，只跑出第一轮 spark 82.1 s（SM 1965），后三跑全部 `HTTP 503 {"error": "GPU is reserved for speech. Retry shortly."}` —— 家里这台机器上有别的服务把卡留给了语音任务。8 步 dense 因此没有同批对照，2.13× 仍然只有单次测量。

要跑 8 步对照，得先确认语音服务不占卡（或在它空档跑）。
