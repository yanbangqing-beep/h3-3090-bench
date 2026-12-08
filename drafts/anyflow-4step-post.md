# 草稿 E：tela v0.5.8 的 AnyFlow 2.0 四步（已实测，已作为回复发到 @hancai_hm 公告帖）

## 事实（已核）
- tela v0.5.8 (abi v5) 于 2026-12-08T01:06Z 发布；PR #154 `feat(h3): add NVIDIA AnyFlow 2.0 4-step continuous-horizon basis distiller`（作者 @FrancescoSaverioZuppichini）。
- 二进制：`tela-linux-x86_64-cu134.tar.gz` 481,874,752 B，sha256 `ab84b6710b3d9aa44eea64bbae48359defa85a2e14bf0a6ed428a0d4b47b66b1`（与 release digest 一致）。
- LoRA：`sfumato-ai/AnyFlow2-H3-safetensors` 的 `anyflow2_h3_ref2va_33b_4step_bf16.safetensors` 2,781,163,424 B，sha256 `edd7064a18d9d491…`（HF LFS oid 一致）。
- LoRA 头：`__metadata__ = {horizon_steps: 4, horizon_basis: triangular, horizon_final_step_scale: 0.6}`，628 个张量，rank 256（`lora_A [256, 5376]`），bf16。
- 官方 preset `presets/anyflow2-ref2va.txt`：`sampler=euler / cfg=1.0 / shift=12/3 / steps=4 / spark=on / lora=…:1.0:fold`。
- 装 0.5.8 踩到一处：VAE 现在必须放在 `models/tela/vae/`（真实文件在 `models/vae/`），不建软链直接报 `video VAE decoder not found`。

## 实测（3090 24 GB，ref2va int8_convrot，544×960×124f，seed 1007，同 prompt）
| 档 | WALL | 内部 total | DiT | encode | decode | 峰值 |
|---|---|---|---|---|---|---|
| AnyFlow 4 步（euler + LoRA fold） | 54.6 s | 41.0 s | 29.7 s | 3.95 s | 6.76 s | 22,259 MiB（外测 23,141） |
| euler 2 步（同 checkpoint，无 LoRA） | 39.2 s | 27.5 s | 15.1 s | 4.24 s | 6.73 s | 23,126 MiB |
（冷启 WALL 59.5 s 含加载；表内为热跑）

## 判断
- 四步不是省时间的手段：每步仍是 ~7.4 s，4 步就是 2 步的近两倍。
- `spark=on` 没让 decode 走 DWD head（0.23 s 那档只在 piflow+DWD 组合出现），所以 decode 固定 ~6.8 s。
- 峰值两档一样（22.3 GB）：显存由「换入换出的水位」决定，不受步数影响。
- AnyFlow 的价值在「4 步相对少步画质」，不在「4 步比 2 步快」。

## 帖骨架
1. tela 0.5.8 加了 AnyFlow 2.0 四步蒸馏，一个 LoRA + 一个 preset 就能跑。
2. 我们 3090 上：四步 54.6 s / 2 步 39.2 s / 峰值都是 22.3 GB——四步不省时间。
3. 一句判断：四步买的是画质，不是速度；24 GB 上真正的省时还是 2 步 + DWD。
