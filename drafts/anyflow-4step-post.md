# 草稿 E：tela v0.5.8 的 AnyFlow 2.0 四步（待实测后填数）

## 事实（已核）
- tela v0.5.8 (abi v5) 于 2026-12-08T01:06Z 发布；PR #154 `feat(h3): add NVIDIA AnyFlow 2.0 4-step continuous-horizon basis distiller`（作者 @FrancescoSaverioZuppichini）。
- 二进制：`tela-linux-x86_64-cu134.tar.gz` 481,874,752 B，sha256 `ab84b6710b3d9aa44eea64bbae48359defa85a2e14bf0a6ed428a0d4b47b66b1`（与 release digest 一致）。
- LoRA：`sfumato-ai/AnyFlow2-H3-safetensors` 的 `anyflow2_h3_ref2va_33b_4step_bf16.safetensors` 2,781,163,424 B，sha256 `edd7064a18d9d491…`（HF LFS oid 一致）。
- LoRA 头：`__metadata__ = {horizon_steps: 4, horizon_basis: triangular, horizon_final_step_scale: 0.6}`，628 个张量，rank 256（`lora_A [256, 5376]`），bf16。
- 官方 preset `presets/anyflow2-ref2va.txt`：`sampler=euler / cfg=1.0 / shift=12/3 / steps=4 / spark=on / lora=…:1.0:fold`。

## 待填（实测）
- WALL / PEAK_MIB / 内部 DiT 时间；与 2 步 piflow int8（42 s，内部 29.0 s）和 4 步 DWD 对照。
- 画质主观对比帧。

## 帖骨架
1. 版本号 + 一个 LoRA 就能 4 步，不需要改代码。
2. 我们 3090 上的 WALL/PEAK，和 2 步的对比。
3. 一句判断：4 步是否值得（时间 vs 画质）。
