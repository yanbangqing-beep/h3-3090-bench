# X 帖子排版规范（2026-12-08 用户指出「太乱」后立）

## 为什么立这条
12-08 上午连发的几条把参数挤成一行：`12 steps / 48f / 544x960 = 38.4 s, 21.3GB peak`，
再混 `—`、`·`、括号和英文缩写，读者要自己去拆。图和文字各写一套，无法复用。

## 语言：一律中文（2026-12-08 用户第二次强调）
正文和图片上的标题、指标标签、脚注全部用中文。模型名、LoRA 名、触发词、参数名保留原文。
此前用英文发帖属于违反，本文件与 AGENTS.md 都已写明。

## 文字：三段式，最多三块
1. **结论一行**：做了什么 + 在什么硬件上（一条帖子只讲一个结论）。
2. **数据一块**：每行只放同一类信息，单位紧贴数字。
   ```
   12 步，48 帧，544×960
   耗时 38.4 秒，峰值 21.3 GB
   ```
3. **限制一行**：这个数在什么前提下成立（没有就删掉）。

硬规则：
- 数字与中文单位之间留一个空格：`38.4 秒`、`21.3 GB`、`12 步`；分辨率写 `544×960`。
- 不混用分隔符。同一行内用逗号，跨行用换行，**不用** `·`、`|`、`—`、`/` 串参数。
- 不写英文句子；专有名词保留原文即可。
- 不写「32 GB 显存也……」这类和本条无关的旁证；一条一个主张。
- 线程每条同构：编号 + 名称 + 一句它干什么 + 一句它挑食在哪。

## 图片：统一卡片，`bench/h3-3090/card.py` 生成
- 尺寸 1080×1350（4:5），背景 `#0E0E10`，正文 `#F0F0F2`，次要 `#96989E`，强调 `#EB785A`。
- 左边距 72，标题 58 粗体（最多两行），副标题 32，指标行 30/48，脚注 26。
- 指标 **2–4 行**，标签在左、值右对齐；不许塞第五行。
- 不再用「拼图 + 默认字体小标签」的临时对比图；要对比就左右各一张同尺寸卡片，或一张卡里写两列数值。

## 禁止项（前几条踩过）
- 手搓 `ImageFont.load_default()` 拼图 → 中文字形和字号全不一致。
- 把五张抽帧塞进一条 1920×424 的长条，手机上看不清任何一帧。
- 一条帖里同时给「耗时 / 显存 / PSNR / 分辨率」四类数，读者记不住。

## 首次按新规范发布（2026-12-08 13:00）
- 360 Orbit，带 73 帧成片视频：https://x.com/qing392372/status/2130165673435246770
  配数据卡自回：https://x.com/qing392372/status/2130165944571879693
- Wushu v7，带 12 步成片视频：https://x.com/qing392372/status/2130165788078113190
  配数据卡自回：https://x.com/qing392372/status/2130165888418476242
- 带视频发布时上传校验：`button[data-testid="tweetButton"]` 的 `aria-disabled` 在视频未转码完成前是 `true`（有时是 `null`），不能拿它当唯一判据，按固定等待 8 秒再点也能成功。

## 13:07 中文六连推 + 两条中文回复
- 串首（H3 小 LoRA 按 24GB 可用性排）：https://x.com/qing392372/status/2130167456228630964
  1 https://x.com/qing392372/status/2130167490361635011 （Prompt-Rewriter）
  2 https://x.com/qing392372/status/2130167525430243586 （风格迁移 Style-Transfer）
  3 https://x.com/qing392372/status/2130167558552932820 （360 Orbit）
  4 https://x.com/qing392372/status/2130167591117230449 （Pika Flex Turbo 三档）
  5 https://x.com/qing392372/status/2130167623400784006 （Wushu v7，唯一自测）
- 回 @superfang119 的低显存索引（24GB 档补数）：https://x.com/qing392372/status/2130167825990144042
- 回 @Pudding20210820 的 AnyFlow 四步（3090 实测 54.6 秒）：https://x.com/qing392372/status/2130167858722398231

## 带视频发帖的可靠判据（2026-12-08 修正）
不要用 `aria-disabled` 或固定等 8 秒。正确做法是轮询对话框内文出现 `: Ready` 且按钮 `aria-disabled !== 'true'`：
```js
let ready=false;
for (let i=0;i<15;i++){ await page.waitForTimeout(2000);
  ready = await page.evaluate(()=>{const d=document.querySelector('div[role="dialog"]');
    const b=d&&d.querySelector('button[data-testid="tweetButton"]');
    return !!b && b.getAttribute('aria-disabled')!=='true' && /Ready/.test(d.innerText);});
  if(ready) break; }
```
上传中对话框会显示 `<文件名>: Processing`，转码完成变 `<文件名>: Ready`。失败案例：只等 9 秒、20 秒都会在 Processing 上点不动。
另一坑：`input[data-testid="fileInput"]` 会命中 2 个隐藏 input，必须 `>> nth=0`。
