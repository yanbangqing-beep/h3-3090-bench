# X web UI gotchas hit while posting these benchmarks

Recorded 2026-12-07 while driving x.com with a headless browser. All of these cost a wasted post or a silent no-op.

## Posting

- `x.com/compose/post` always creates a **new** post. A reply needs `https://x.com/intent/post?in_reply_to=<id>&text=<urlencoded>`, which opens the composer already threaded.
- `page.click('button[data-testid="tweetButton"]')` throws `ElementResolutionError: <div> intercepts pointer events`. Reliable path: `page.evaluate(() => { const b = document.querySelector('button[data-testid="tweetButton"]'); b.disabled = false; b.click(); })`.
- `Control+Enter` does not submit; it leaves you on the composer.
- Attach images with `page.setInputFiles('input[data-testid="fileInput"] >> nth=0', path)`, wait ~6 s for the preview blob, then insert the text. Typing first and attaching later sometimes drops the text.
- The button stays `disabled` while the character counter is over the limit. Our English text counts 1 per char, CJK 2 per char, so ~140 Chinese characters is the practical ceiling without a subscription.
- After submitting, read the id from the current URL. Going back to the profile to "find" the post can return a stale cached id.

## Pinning

Replacing the pinned post is a two-step dance and **each step has its own confirmation sheet**:

1. Old post → `button[data-testid="caret"]` → menu item `Unpin from profile` → `button[data-testid="confirmationSheetConfirm"]` (label reads `Unpin`).
2. New post → caret → `Pin to your profile` → `confirmationSheetConfirm` (label reads `Pin`).

Skipping either confirm dialog looks successful in the script and changes nothing. X also allows only one pinned post, so pinning without unpinning silently fails.

## Deleting

Caret → menu item matching `^Delete` → `confirmationSheetConfirm`. Deleting a post with replies also deletes the thread under it.

## Reply via intent URL: wait 6 s, then verify the URL changed

`https://x.com/intent/post?in_reply_to=<id>&text=...` sometimes lands on Home (posted) and sometimes stays on the intent URL with the composer filled and nothing sent. The difference is timing, not the button: after `goto`, wait **6000 ms**, confirm `composer true`, then click `tweetButton`. After the click, read `location.href` — if it is still `x.com/intent/post?...` the reply did **not** go out; retrying from scratch works. Waiting only 1500 ms produced two silent failures in the same session (verified by opening each target thread and checking for our handle).

## Image + text posts: click the textarea before typing

With an image attached, `keyboard.insertText` right after `setInputFiles` can silently drop most of the body — one post went out carrying only the trailing URL. Click `div[data-testid="tweetTextarea_0"]` first, then `insertText`, then read back `innerText.length` and refuse to publish if it looks truncated. Caret menus (`Pin to your profile` / `Unpin from profile`) work via `page.evaluate` clicking `button[data-testid="caret"]`; `page.$` does not exist in this harness.

## Over-limit drafts: the Post button stays disabled and forced clicks do nothing

A Chinese tweet of 277 characters is ~500 weight (CJK counts 2), well past the 280 limit. In that state `button[data-testid="tweetButton"]` is `disabled`, and setting `b.disabled=false` then clicking is silently reverted by React — the page just stays on `x.com/compose/post`. Always compute the weight first (CJK/emoji = 2, ASCII = 1) and keep replies under 270.

## Video posts: `setInputFiles` on the dialog input, CDP text entry, CDP click

A video in the composer covers the editor with an overlay: `page.click('div[data-testid="tweetTextarea_0"]')` times out with `<div> intercepts pointer events`, and clicking `Remove media` fails the same way. Two identical `input[data-testid="fileInput"]` nodes exist (modal + inline composer), so a bare `input[type="file"]` selector is ambiguous. Working sequence:

1. `page.setInputFiles('div[role="dialog"] input[data-testid="fileInput"]', absPath)` — attaches without any pointer action.
2. `page.evaluate(() => document.querySelector('div[role="dialog"] div[data-testid="tweetTextarea_0"]').focus())`.
3. Type with `page.cdp("Input.insertText", { text })` per line and `page.cdp("Input.dispatchKeyEvent", { type: "keyDown"/"keyUp", key: "Enter", ... })` for newlines. `keyboard.insertText` after a programmatic focus raised a spurious `file chooser cancelled` error here; CDP input does not.
4. Poll `button[data-testid="tweetButton"]` until `disabled === false` (video processing keeps it disabled, ~20 s for a 2 MB clip).
5. Click with `Input.dispatchMouseEvent` mouseMoved/mousePressed/mouseReleased at the button's centre from `getBoundingClientRect()`. Afterwards `location.href` becomes `https://x.com/home`; confirm the post exists by loading the profile and reading the newest `article`.

## File channel 3090 → Mac exists: `scp ubuntu-home:...`

Earlier rounds treated the remote as shell-only and shipped 1080p crops through base64 in tool output. Not needed: `~/.ssh/config` has `Host ubuntu-home` (`Port 22222`, ProxyCommand through the Seoul relay), so `scp -o BatchMode=yes ubuntu-home:'/media/hunter/文档/pi-H3/videos/x.mp4' ./x.mp4` works from the Mac shell. Third-party hosts were tried first and failed or annoyed: `0x0.st` → 503, `tmpfiles.org` API accepts the upload but its `/dl/` link returns an HTML viewer page, `litterbox.catbox.moe` → 500.

## 置顶（pin）切换不生效（2026-12-09）
- 在帖子详情页点 caret → `Pin to your profile`，菜单项文本出现、点击返回成功，但主页 `article` 首条仍是旧置顶，且原帖菜单里依然显示 `Unpin from profile`（说明 pin 状态没变）。
- 用 `page.mouse.click` 真实坐标点（caret 701,65；菜单项 565,165）同样无效；先 Unpin 旧置顶再 Pin 新帖，主页仍显示旧置顶。
- 影响：换置顶这个动作目前不可用。别再重复尝试，需要时改为在简介或新帖里引用旧帖链接。

## Cloudflare 安全验证页（2026-12-09 18:50）
- 症状：任何 x.com 路径都 302 到 `/account/access`，页面只有文字「正在进行安全验证」，截图全白、无复选框可点。
- reload 6 次、换根路径、等 30 秒都不过；Ray ID 每次不同。触发点大概是短时间大量页面加载 + 关注/发帖。
- 处置：不要连续重试（可能加重风控），隔 10–20 分钟再试，或让用户在 ego 浏览器里手动过验证。

## 机器人检测与频率（2026-12-09 教训 → 2026-12-10 解除）
- 触发经过：18:4x 连续做「发帖 → 关注 2 个 → 反复 goto 同一路径 → 每 15 秒重试」共约 6 次导航，18:50 起全部路径跳 `/account/access`，页面从「正在进行安全验证」变成「Scan code with a phone camera to continue」→ 手机扫码人机验证。
- 解除：隔夜（约 14 小时后）自动恢复，未做任何额外操作。
- **新频率纪律**：
  1. 每条互动动作之间留 10–20 分钟；每小时最多 1 条帖或 2 条回复。
  2. 一次任务只导航 1–2 次页面；不要在脚本里循环 goto 同一路径（我犯的错：每 15 秒重试 6 次）。
  3. 关注分批 ≤5 人/批，批间 ≥30 分钟，且必须先互动过。
  4. 社群发帖算一次「发帖额度」，当天不超过 2 条。
  5. 出现 `/account/access` 立刻停手，不再重试，隔夜再看。

## 新帖按钮 disabled：是发帖限流，不是字数限制（2026-12-10 11:00–11:25）
- 现象：弹窗正文已插入（`innerText.length` 229 与 344 两种都试过），`button[data-testid="tweetButton"]` 连续 40 秒保持 disabled，无 toast。
- 反证：同一时段**回复**按钮第一轮轮询就是 `disabled=false`，一条 142 字回复秒发成功（https://x.com/qing392372/status/2130865834709123477 ）。
- 结论：被限的是**顶层新帖**，不是 composer、不是字数。当日已发 3 条新帖（09:37 / 09:59 / 11:19），第 4 条开始卡。
- 处理：新帖 disabled → 当天不再发新帖，改用回复；第二天再发。不要反复重试（每次重试都是一次新 composer 提交）。
- 另一个真坑：`keyboard.type` 只在对话框真正获得焦点时才写入，用 `evaluate` 里的 `focus()/click()` 之后接 `keyboard.type` 可能整段丢失，结果只发出去后面 `insertText` 的那段。**正文一律用一次 `keyboard.insertText` 写整段**，发送前回读 `innerText` 首句校验。

## 回复弹窗的按钮与两个编辑框（2026-12-10）
- 点主帖 `button[data-testid="reply"]` 会打开**弹窗**，发送按钮是 `button[data-testid="tweetButton"]`（`disabled=false` 才可点）；`tweetButtonInline` 是行内小框的按钮，此时常常一直 disabled。**只轮询 Inline 会误判成限流。**
- 页面可能同时存在**两个** `div[data-testid="tweetTextarea_0"]`（另一个是残留的行内草稿），直接 click 会报 ambiguous；用 `page.evaluate` 取第一个 `focus()`，再 `page.keyboard.insertText(整段)`，最后点弹窗的 `tweetButton`。
- 回复被限流的表现：编辑器有字、`tweetButton` 也 disabled，且页面没有任何提示文案。恢复时间实测约 1.5 小时（12:51 → 14:18）。

## 回复额度的实际窗格（2026-12-10 全天样本）
| 时间 | 动作 | 结果 |
|---|---|---|
| 11:23 / 11:45 / 12:06 / 12:29 / 12:48 / 12:51 | 回复 ×6 | 全部成功 |
| 13:11 | 回复 | disabled |
| 14:18 / 14:29 | 回复 ×2 | 成功（距上次被拒 67 分钟） |
| 15:26 | 回复 | 成功 |
| 15:36 | 回复（第 4 条，距 14:18 起 78 分钟内第 3 条） | **disabled 45 秒以上 → 再被限** |

结论：**回复额度更像「约 1.5 小时滚动窗口 + 每窗口 2–3 条」**，不是按自然小时重置。被拒后不要连试，等 60–90 分钟。

## 回复额度的恢复窗口（2026-12-10 实测）
- 13:11 首次被拒 → 14:18 恢复（约 67 分钟）；当天共发 6 条。
- 15:36 被拒 → 16:06 仍被拒 → **16:28 恢复**（约 52 分钟）；当天第 10 条发出（https://x.com/qing392372/status/2130942792025493845）。
- 结论：撞额度后**别在 30 分钟内重试**，按 **50–60 分钟**等；一天 10 条左右是上限，第 11 条起基本过不去。
- 被拒的表现固定：编辑器里有字、`button[data-testid="tweetButton"]` 一直 `disabled`、页面没有任何提示。

## 带配图发帖的可靠路径（2026-12-10 18:24 定稿）
`page.locator` / `page.setInputFiles('input[data-testid="fileInput"]')` / `filechooser` 三条路都不通（前者不存在，后两者分别报 ambiguous 和 20 秒超时）。能用的只有 CDP：

```js
const doc = await page.cdp('DOM.getDocument', { depth: 2 });
const q = await page.cdp('DOM.querySelectorAll', { nodeId: doc.root.nodeId, selector: 'input[data-testid="fileInput"]' });
for (const id of q.nodeIds) {                       // 必须两个都设，只有一个生效
  await page.cdp('DOM.setFileInputFiles', { files: [absPath], nodeId: id });
  await new Promise(r => setTimeout(r, 2500));
}
```
判定附图成功：对话框里出现 `Edit / Tag people / Add description` 且 `img[src^="blob:"]` 存在。**不要**用中文「Ready」判据——中文界面里根本没有这个词。

## 中文帖的字数上限（踩坑 2026-12-10）
对话框底部若出现 `You have exceeded the character limit by N`，说明超限；**中文按 2 个权重、ASCII 按 1 个**，上限 280 → 中文正文只能约 140 字。带配图也照样算正文。
发帖前先用脚本算权重：`sum(2 if ord(c)>0x2000 else 1 for c in text) <= 275`。

## feed 里点按钮：`page.click` 会 ambiguous（2026-12-10 19:31）
- 帖子详情页里有 7 个 `[data-testid="reply"]`（正文 + 一串回复），`page.click` 直接报 `ElementResolutionError: … matched 7 elements`。
- 可靠写法：在 `page.evaluate` 里先按正文片段找到目标 `article`，再点它内部的按钮：
  ```js
  await page.evaluate(() => {
    const arts = [...document.querySelectorAll('article')];
    const target = arts.find(a => a.innerText.includes('句子片段')) || arts[0];
    target.querySelector('[data-testid="reply"]').click();
  });
  ```
- 同一处输入正文也可以用 `document.execCommand("insertText", false, text)` 在 `evaluate` 里完成，比 `keyboard.insertText` 少一步焦点管理；回读 `innerText.length` 校验即可。

## 两个可见编辑器：会发错那一个（事故，2026-12-10 19:38）
- 回复对话框里同时存在 2 个 `div[data-testid="tweetTextarea_0"]` 且 `offsetParent !== null` 都为真（一条是残留草稿）。
  往 `areas[0]` 写、点 `tweetButton` 发送 → 发出去的是另一个编辑器里的内容，正文被截掉前半段（带数字那段丢了）。
- 硬规则：
  1. 只往**可见**列表里的那个写：`[...document.querySelectorAll('div[data-testid="tweetTextarea_0"]')].filter(a => a.offsetParent !== null)`；
  2. 发前回读**头 12 字**（不是只看长度）：`vis[0].innerText.slice(0,12)`；
  3. 发后到 `/with_replies` 回读正文头 24 字 + 段落数，确认没被截；
  4. 已经发错就别删，直接在下面补一条数据回复（删帖会丢时间线曝光）。

## 自建线程：连发第 3 条开始静默失败（事故，2026-12-10 19:45）
- 用「发一条 → 打开该条 → 回复」的方式串 11 条线程。第 1、2 条成功（`2130992041937207544`、`2130992195364671742`），
  第 3 条开始：对话框有字、`button[data-testid="tweetButton"]` 是 `disabled:false`、点下去**没有 toast、没有新帖、没有报错**。
- 重试一次仍然如此（19:46）。判断：**对自己推文连续回复被静默限流**（X 防刷线程），不是按钮/编辑器问题。
- 应对：
  1. 线程首次失败就停，别重试第三次（会加深限流）；
  2. 次日以 ≥60 秒间隔续写：`https://x.com/<self>/status/<上一条>` → 回复 → 等 6–8 秒 → 回 profile 确认出现再继续；
  3. 期间不要在 10 分钟内再发新帖或别的回复，给窗口留白。
- 线程稿：`notes/x-thread-h3-3090.md`（11 段，已发 1–2）。

## 2026-12-10 20:20 更正：「点了没反应」多数是核对方式错了

- 19:39 我判定续写第 3 条「静默失败」并停手。20:19 用只读脚本数线程根节点下的 `article` 才发现**第 3 条其实发出去了**（`2130992254877843613`）。当时我是在编辑框关掉后凭页面变化猜的。
- 正确核对：打开线程**根推文** URL，数 `article[data-testid="tweet"]` 的条数；发前发后各数一次，条数 +1 才算成功。回复所在的子推文页只显示局部，数不准。
- 20:22–20:29 用这个办法连续补 9 条（第 4–12 条），每条都 `POSTED`，间隔 45 秒，没有触发任何限流。**上次的「限流」结论作废。**
- 置顶：推文 `⋯` 菜单 → `Pin to your profile`；回读 profile 出现 `Pinned` 标签即成功（12:30 之前那条旧置顶被替换）。

## 脚本化的 API 坑（ego-browser nodejs）

- `page.$` / `page.locator` / `setInputFiles` 都不存在：点元素用 `page.click(selector, { label })`，回车输入用 `page.cdp("Input.insertText", { text })`，上传图片仍用 `DOM.setFileInputFiles`。
- TaskSpace 名一旦用过就归用户所有，同名再开会报 `belongs to the user`；每次跑脚本用带时间戳的新名字（`x run HHMMSS`）。
- `task.finish({ keep: true })` 会报错，要写 `{ keep: "all" }` 或标签数组。
- 时间线/线程页要 `page.waitForSelector('article[data-testid="tweet"]')` 再读，否则读到空数组。
- 推文里 `a[href*="/status/"]` 可能带 `/analytics` 尾巴，拼 URL 前先剥掉。

## 两个配置文件路径别弄混

- `tools/x-status.js` 读 **`/tmp/x-task.json`**；`tools/x-follow.js` 读 **`/tmp/x-follow.json`**（单账号 `{"handle": "..."}`，不接受数组）。
- 写了错的路径不会报错，脚本会去访问 `https://x.com/undefined` 并返回 `stats: {}`、`url: https://x.com/undefined` —— 看到这个就是配置文件没被读到。

## 回复/发帖的「成功」核对该认哪一页

- 父帖页（`/status/ID`）在回复发出后经常 3–10 秒内还渲染不出新回复，直接读会得到 0 命中 → 假阴性（今晚 20:53 与 21:23 各一次）。
- **可靠核对顺序**：先父帖页文字命中 → 没命中就查自己 `/<handle>/with_replies` 首页文字命中。两者都 0 才是真失败。
- 线程续写仍按线程根节点下的 `article` 条数核对（那页会加载全部子孙）。

## 置顶（pin）在自动化下永远是 no-op —— 2026-12-10 21:19 定案

**现象**：点击推文 `...` 菜单里的「Pin to your profile」/「Unpin from profile」，菜单关闭、无 toast、无报错，但**状态不变**。用四种方式都复现：

1. `element.click()`（evaluate 内合成 click）
2. CDP `Input.dispatchMouseEvent`（mousePressed/mouseReleased，带 mouseMoved）
3. 完整 pointer 序列（pointerover/enter/down + mousedown + pointerup/mouseup/click，`PointerEvent`/`MouseEvent` 都发）
4. 移动端 UA（`mobile.x.com` 直接重定向回桌面版）

**判真伪的唯一方法**：重新打开该推文的 `...` 菜单，看第一屏是否有「Unpin from profile」。有＝仍置顶，没有＝已取消。**不要用主页时间线里的「Pinned」标签判断**，SPA 缓存会让它保持旧值 10 分钟以上。

**教训**：2026-12-07 和 12-10 20:29 两次记录「已置顶成功」都是假阳性（当时只看了 toast/未复核菜单）。目前账号置顶仍是 12-07 的 3090 总表，12 条线程没有置顶。**要换置顶只能在 X 客户端手动操作。**

**影响**：主页首屏展示的是 12-07 那张总表（内容仍然有效），线程靠回复和搜索引流，不依赖置顶。
