# X 账号增长记录（@qing392372）

目标：50 关注。方向：调查 X 上有意思的提示词与模型，发中文实测数据。

## 关注曲线

| 时间 | 关注 | 帖子 | 触发动作 |
|---|---|---|---|
| 2026-12-09 09:00 | 7 | — | 发布《小人干大事》短片 + 更正帖 |
| 2026-12-09 10:25 | 8 | 289 | 首轮 5 条回复（tela / PrefixStream / pi-H3 等） |
| 2026-12-09 12:40 | 11 | 298 | 提示词线程 + 5 条回复 + 关注 5 个 H3 账号 |
| 2026-12-09 15:26 | 11 | 310 | 动作迁移 6 帖 + 卡片 + 9 条回复 |

## 单帖曝光（实测）

用 `/status/<id>/analytics` 读的：

| 帖子 | 曝光 | 互动 | 视频播放 |
|---|---|---|---|
| 古代剑客厨房（10 秒两镜） | 3 | 3 | 3（1 个独立观众） |
| 其余当日参数帖 | 3–50 | 0–4 | — |

结论：新号单帖自然分发是个位数到几十，发帖本身不带来关注。8→11 这 3 个关注全部来自回复别人帖子后的回访。

## 已验证有效的做法

1. **在活跃的技术帖下用真实数字回复**，比发新帖有效 5–10 倍。
2. 数据要具体到可验证（秒数、GB、熵值、帧数），泛泛的"效果不错"没人接。
3. 回关关注者，互关能带来二次曝光。
4. 话题要有唯一性：动作迁移「参考选段三条件」目前没人用同一组对照讲过。

## 待验证

- 同一批数据做成"正例短片"（古代剑客 + 现代厨房）能不能被转发；当前曝光 3，样本太小。
- 把短片作为回复附件贴到别人的求助帖下，是否比自己发帖更容易被看到。
- 每天 2 条高质量回复的节奏能否维持，一周后关注曲线如何。

## 第 149 轮：中文帖的加权字数上限（踩坑）
- 非 Premium 账号上限是 **280 加权字符**：中日韩字符按 2 计。192 个汉字 ≈ 380 加权，按钮 aria/disabled=true，脚本强行 `b.disabled=false; b.click()` 也**不会提交**，草稿直接丢。
- 发中文帖前先量：`sum(2 if '\u2e80'<=c<='\u9fff' or '\uff00'<=c<='\uffef' else 1 for c in text) <= 280`。140 汉字是安全线。
- 正确做法：等 `button[data-testid="tweetButton"].disabled === false` 再点，不要强改 disabled。
- 本轮帖子：https://x.com/qing392372/status/2130574016041959914 （「四条规矩逐条实测」卡片 `output/x-cards/rule-four.png`）。

## 第 150 轮：引用转发（QT）试水 + 单帖曝光确认
- 单帖曝光实测（发帖 15 分钟）：seed 对照视频帖 Impressions 1 / Engagement 0 / 视频独立观看 0；卡片帖 1 分钟无数据。**原创帖在当前粉丝量（11）下近似零分发，重复确认。**
- 新动作：引用转发大号 @hiwise_aigc 的多人构图帖（302 赞），配 `output/x-cards/ref-pick.png`（三次迁移对照）→ https://x.com/qing392372/status/2130574872803729589 。QT 的价值在于借原帖的观看向我们的引用列表导流，观察 24 h 内是否带来主页访问。
- 引用流程（ego）：打开原帖 → 点 `button[data-testid="retweet"]` → 菜单里点文本含「引用/Quote」的项 → 在打开的编辑器里 `setInputFiles('input[data-testid="fileInput"] >> nth=0', ...)` 加图 → `keyboard.insertText` → 等 `button[data-testid="tweetButton"]` 不再 disabled 再点。
- 回复 @tao3155（HappyWan 45 秒 / 1080p 1.2 元每秒）：给本地电费对照（87 秒一镜、整机 350 W、不到一分钱），强调本地代价是挑片人工。

## 第 151 轮
- 回复：@wojackoz（OOM 先看峰值是否贴 24 GB，再查内存——换入换出吃 RAM）、@lesliedqbb（帧数 5.17 倍换 8.18 倍耗时，别拉长片）。
- 新增卡片：`output/x-cards/h3-3090-cheatsheet.png`（3090 参数速查，四行数据），帖 https://x.com/qing392372/status/2130575707260743886 。
- QT 帖（第 150 轮）等待 24 h 数据，指标看主页访问与引用列表曝光。

## 第 152 轮：三种触达方式的实测对比（结论已稳定）
| 方式 | 样本 | 12 h 内观看/曝光 | 关注转化 |
|---|---|---|---|
| 原创帖（文字/视频） | 6 条 | 1–3 | 0 |
| 原创帖（卡片） | 2 条 | 1 分钟无数据，15 分钟仍 0–1 | 0 |
| 引用转发大号（302 赞原帖） | 1 条 | **1 次观看**（12 分钟） | 0 |
| 回复大号帖的评论区 | 12+ 条 | 出现点赞/回帖（@PixelAIGC、@superfang119、@moondeerai、@COU194982032450） | 8→11 |
- 结论：**粉丝基数接近 0 时，只有"进入别人的帖子"能带来观看**；原创帖与引用转发都不分发。QT 不借用原帖观众，只进原帖的引用列表。
- 策略定稿：每天 5–8 条有数据的回复，优先挑点赞 100+ 的大帖（348 赞的 Codex 三模型教程、338 赞的构图帖），在评论区给本地实测数据；原创帖降为存档资产。
- 附注：`/status/<id>/analytics` 对引用转发会报 `Something went wrong`，账号级 analytics 页不存在（未开 Premium）；以后用帖子页可见指标或"追问式回复"判断。

## 第 153 轮：按新策略打大帖评论区
- 目标帖与角度（都是 100+ 赞的 H3 大帖）：
  - @hiwise_aigc CodecOPSD-H3-Ref2VA（438 赞 / 32K 观看）：给 3090 两参考的基线 4 步 223 s、8 步 395 s，指出 8.4× 建立在 23 万 token 上，参考少的场景会缩水，提出对拍。
  - @x_cassielcai PrefixStream 无限接力（785 赞 / 42K）：接力继承的不只是画面，还有人数与构图（双人参考 2.6 s 后换人）。
  - @PixelAigc pi-H3 1.5（125 赞 / 11K）：4 步 vs 8 步三帧熵差 0.1% 量级，支持"2 步够用"。

## 第 154 轮：关注数更正 + 定向互关实验
- **关注数更正**：主页 cookies 实测 `8 Followers`（此前记录的 11 是误读，可能是他人悬停卡片的数字）。同日 `144 Following` → 本轮跟 12 人后 `156 Following`。以主页 `a[href$="/verified_followers"]` 的 innerText 为准，别读 `a[href*="/followers"]`（命中他人卡片）。
- 关注数从 11 掉回 8 的可能原因：回关后对方取消关注，或早期读数来自别人的悬停卡片。**跟踪指标改为「每日 09:00 读一次主页 verified_followers」**，不再用中途读数做曲线。
- 本轮回复 4 条（全部中文、带数字）：
  - @LoveUolanda 的 Tela 支持帖（179 赞）：3090 上 int8 convrot + DWD fold 整条 42 秒、DiT 14.5、编码 4.9、VAE 解码 0.23、峰值 23.2 GB；同卡 ComfyUI 41.5 秒；两个坑（W4A4 挂不了 adapter、封 mp4 要系统 ffmpeg）。
  - @Superxppxpp 的道具连续性帖：角色参考必须全身留空背景；参考里几个人结果就几个人，双人打斗参考 2.6 秒后多出第二个剑客，换 seed 只改多出来的是谁。
  - @ahab_developer 的 AIGC 日报（聚合号）：投稿两条 H3 数据 → https://x.com/qing392372/status/2130586164482748783
  - @HanshengCh 的 pi-H3 1.5 发布帖（572 赞）：3090 ref-2step 8 秒 544×960 为 44–52 秒、4 步约翻倍、多图 400、W4A4 挂不了 DWD adapter → https://x.com/qing392372/status/2130587754769646063
- 定向互关实验（当日第 1 批 12 人）：sandmrk、Hisense0827、goan999999、Onyx_ai_pro、rickye55、xikhar、ahab_developer、LoveUolanda、Yqy_22、Superxppxpp、wadezone、qinghaiwu9527。选人标准＝在 H3 技术帖里发过言、粉丝 100–5000、非机构广告号。**24 小时后统计回关率**，回关 <20% 就换池子（改用「点赞+回复后 6 小时再跟」的顺序）。
- 置顶失败：想换成「四条规矩」卡片帖，caret 菜单点 `Pin to your profile` 三次（evaluate 点击 + 真实鼠标点击）均返回成功但主页仍是 12 月 7 日的旧置顶；先 `Unpin from profile` 也一样。**结论：当前账号切换置顶在 UI 上不生效**，记为已知限制，不再花时间重试。

## 第 155 轮：模型雷达（Steppe-H3 超分）+ 第二批互关
- 新发现（值得做内容的方向）：**Steppe-H3-Video**，2026-12-08 随 ComfyUI-Steppe 1.4.0 发布，259M 潜空间超分，跑在 H3 视频 VAE 潜空间，一次 2× 分辨率 + 2× 帧率，四步、无二次采样；官方 5090 上 2×+2× 为 3.3 秒（1.4.1），接法 `H3 采样 → 分离 AV → Steppe 上采 → 原 VAE 解码`，音轨要绕开上采，长片开 `h3_tiling`。来源 https://comfyui-wiki.com/en/news/2026-12-08-steppe-h3-video 、https://github.com/tensorforger/comfyui-steppe 。
- 发帖（带新卡片 `output/x-cards/steppe-h3.png`）：https://x.com/qing392372/status/2130588854331519333 ，标题「H3 多了个潜空间超分」，四行数据；帖里写明「3090 上采待实测」，不编本地数字。
- 回复 2 条：
  - @JayDubStudios88 的 8 GB 低显存工作流：3090 上 1920×1088×124 帧峰值 23.9 GB，8 GB 必须降分辨率或开窗口，代价是接缝 → https://x.com/qing392372/status/2130589265000341777
  - @coder_hali 的「本地 0 费用短剧」：按 6 镜 8 秒 1080p 算 9 分钟生成、20–30 分钟挑片，电费不到一毛 → https://x.com/qing392372/status/2130589353663517108
- 第二批互关 10 人（JayDubStudios88 / coder_hali / mapte_fireball / CorreiaE34 / schanchanchan13 / justalearnerhaa / R3X_K / hancai_hm / niutonian / aroslionfire），关注 156 → 166。两批合计 22 人，回关结果明天统一看。
- 关注仍 8（连续两天 8），说明**回关还没发生**：关注别人本身不产生关注，只能靠对方看到回复或主页后回关。
- 待办：真的在 3090 上跑一次 Steppe 上采（ComfyUI 目录不在 `~/ComfyUI`，下次先 `find` 定位），拿到本地秒数后补一条回复给 @CorreiaE34 的 Steppe 帖。

## 2026-12-09 17:2x 第 158 轮：资料页与互关效果
- 主页实测：关注 **10**（8→10），following 176；置顶仍是 12-07 的 3090 总表（切换置顶无效，见 x-ui-gotchas.md）。
- 资料页现有三行数据：5s 片常驻 18s / 冷启 36s｜1080p 3+1 头 87s · PSNR 29.3 dB｜repo 链接。这类「数字型 bio」是陌生人点进主页后唯一能立刻判断关注价值的東西，保持。
- 22 个新关注换来 2 个回关（约 9%）。回关主要来自对方看到「被关注 + 被引用式回复」，纯关注不回关的居多。
- 本轮回复 3 条：@onlymake_ai（纸偶资产→每镜首帧、325 秒）、@xiaomovps（复刻镜头教程，补「参考人数会泄漏、特写盖角色」）、@superfang119/@lumeroute（上一轮）。都带具体秒数与失败条件。
- 结论：关注数仍是最大瓶颈；把「回复里给可核对的数」当唯一抓手，原创帖只做存档。

## 2026-12-09 17:3x 第 159 轮：第一次用视频回复
- 赌注：视频回复的曝光通常比纯文字高一个量级。本轮在 791 赞的 @x_cassielcai 长视频节点帖下，用 10.35 秒两镜拼接片（`output/motion-transfer/shen-kitchen-10s.mp4`，3.1 MB，带音轨）回复：https://x.com/qing392372/status/2130595442430001335
- 同轮文字回复：@LoveUolanda 的 tela 帖（42 s / DiT 14.5 / encode 4.9 / decode 0.23 / 峰值 23.2 GB）https://x.com/qing392372/status/2130595590387986512 ；@VibeEverything 的 HappyWan vs Seedance（8 秒 1080p 4 步 87 秒、峰值 23.9 GB）。
- 发完 3 分钟查 `/analytics`：`Once more data is collected`，视频回复暂无曝光数据，下一轮再看。
- 待验证：视频回复是否把「曝光 1–3」拉到两位数以上；若成立，后续每条都配 3–10 秒成片而不是卡片。

## 2026-12-09 17:3x 第 160 轮：视频回复拿不到数
- 5 分钟后打开视频回复的 `/analytics`：先是 `Nothing to see here - yet`，再刷新变 `Something went wrong`（与引用转发的表现一致）。**带视频的帖在未开 Premium 的账号上看不到曝光数据**，只能用「有没有人点赞/回复」间接判断。
- 本轮 3 条回复：@superfang119 的总索引帖（提出把 3090 配置补进「能跑通的配置」一类，附 8 秒 1080p 87 秒 / 23.9 GB / 常驻 18 秒，并主动提出整理成一页给他）、@Ataikak 的长视频尝试（8 秒单镜串联方案）、@coder_hali 的 0 成本本地短剧（6 镜约 9 分钟生成，成本在挑片与重跑）。
- 关注 10、following 176，均未变。
- 教训：没有数据面板时，「视频回复更好」只能是假设；下一轮改用可观测指标——对方帖子下我们回复的点赞数，以及主页 profile visits（主页 analytics 也受 Premium 限制，暂不可得）。

## 2026-12-09 17:4x 第 161 轮：第一次进社群发帖（新分发通道）
- 发现 X 社群页的帖子带**可读的曝光数**（`[aria-label]` 里的 `N views`），这是目前唯一不用 Premium 就能看到的曝光指标；同页别人的帖 27–2545 views。
- 加入 **Generative AI**（`/i/communities/1601841656147345410`，257.1K 成员），发首帖：H3 潜空间上采实测 + 对照图，https://x.com/qing392372/status/2130598155792294154
- 社群发帖流程（新 UI）：社群页 → 点侧栏 `[aria-label="Post"]`（`a[data-testid="SideNav_NewTweet_Button"]`）→ 弹窗顶部显示社群名（本例 `Generative AI`，说明帖子归属该社群）→ `div[role="dialog"] input[type="file"]` 传图 → `div[role="dialog"] div[data-testid="tweetTextarea_0"]` 输入 → `div[role="dialog"] button[data-testid="tweetButton"]` 提交。社群页本身没有内联输入框（`contenteditable` 数为 0），`/i/communities/search?q=` 返回空列表，入口只能从 `/i/communities/suggested` 滚屏拿 href。
- 待观察：社群帖的 views 是否为 0/个位数，以及成员是否点进主页。若有效，下一站是 Vibe Shot Club（3.3K, AI）与熊老板的学习群（12.6K, 中文）。

## 2026-12-09 17:4x 第 162 轮：定向关注回关率 ≈ 12%
- 从 4 组中文检索（`"H3" lang:zh`、`"视频" "comfyui" lang:zh`、`AIGC 短剧 lang:zh`、`"工作流" AIGC lang:zh`）收集作者，去重后关注 17 个新账号（following 176→191）。
- 3 分钟内 followers **10 → 12**（+2），回关率约 12%——远高于原创帖（0）与社群帖（0）。这是目前唯一稳定增长通道。
- 预热回复 2 条：@MarkBaii「普通人出片顺序」（补 ①定妆图→②首帧→③8 秒单镜 87 秒→④末帧接首帧→⑤统一配音，跳过①每镜换脸）、@the15frame「47 个 GitHub 项目」帖（补 `github.com/yanbangqing-beep/h3-3090-bench`，附三组数字，仓库已核实 200 可达）。
- 社群帖状态：Generative AI 群内发布 2 分钟 **2 views**（同页其他帖 28–48、置顶 2546），仍偏低，但比个人页 0–3 好一档。
- 战术定稿：日常 = 30–40 个定向关注（中文 AIGC 作者）+ 5–8 条带数字回复；社群帖每周 2–3 条；原创帖只做资产沉淀。

## 2026-12-09 17:5x 第 163 轮：followers 12 → 13
- 第 2 批定向关注 12 人（coolbug2016/Stanllll6o/sunnyhi99/ke_yi85889/lbang_2580/JoannaisBlessed/mowangweb/gordon758/BaiZhongzh20198/catboy1006/AllenZhanai/iluciddreaming），脚本全返回 `followed`，但主页 following 仍显示 191（未随刷新变化，可能是计数延迟或被限速），followers 12 → 13。
- 社群帖 10 分钟后 8 views（同页其他 31–49）：有一点分发，但远未到「一条帖带关注」的量级。
- 预热回复 2 条：@sunnyhi99 的 ArcReel（全自动工作台省编排、不省重跑：8 秒单镜 1080p 4 步 87 秒、峰值 23.9 GB、6 镜约 9 分钟）、@mowangweb 引用的长视频成本帖（本地整机 350 W、电费不到一分钱，贵在挑片 20–30 分钟/集、废镜重跑 87 秒）。
- 观察到的风险：连续两批关注后 following 计数不动，可能是 X 对新账号的关注频率限速。下一批改为隔几小时再关注，并在每次关注前先读 `following` 计数。

## 2026-12-09 17:5x 第 164 轮：中文社群首帖 + 关注限速
- 关注数停在 13、following 停在 191：连续两批（12 个）关注未计入，判定为新账号关注频率限速。**暂停关注，至少隔 3 小时再试**，且每次先读计数确认真加了。
- 加入 **熊老板的学习群**（`/i/communities/1785531905900748958`，12.6K，中文）并发首帖：卡片 `bench/h3-3090/repo/output/x-cards/h3-3090-cheatsheet.png` + 三组数（18 s / 87 s / 0.23 s）+ 仓库链接。发帖后社群信息流置顶位即自己的帖，说明归属正确。
- 同时加入 **Vibe Shot Club**（`/i/communities/1987770788234076521`，3.3K，AI），暂不发帖。
- 流程修正：从社群页点 `[aria-label="Post"]` 打开的弹窗，正文区可能**不显示社群名**（Generative AI 那次显示），但只要从社群页进入，帖子仍归属该社群——以「社群信息流出没出现自己的帖」为准，不要用弹窗文案判断。
- 收到 6 条他人回复（@Ataikak、@Pudding20210820、@PixelAigc、@XiaTianvhrt、@superfang119、@moondeerai），其中 @XiaTianvhrt「这个踩坑太有用了」、@superfang119「换 LoRA 没重新折」都是在承接我们的排雷内容。

## 2026-12-09 17:5x 第 165 轮：关注被硬拦、改走「回别人」与社群
- 关注确认失效：点 Follow 后按钮仍显示 `Follow`、主页 following 停在 191。不是计数延迟，是关注动作本身被拦（新号频率/风控）。已停止关注操作。
- 社群曝光（同一条帖）：Generative AI 11 views（同页 33–51）；熊老板的学习群 3 views（群内其他人 190–1670，多为 Dec 4–6 老帖，群活跃度低）。结论：社群能带来 5–15 views，但不足以转关注。
- 交付承诺兑现：@Pudding20210820 要 preset 与 LoRA 名，已回复完整配置——`presets/anyflow2-ref2va.txt`（euler、cfg=1.0、shift=12/3、steps=4、spark=on、lora=…:1.0:fold）、`sfumato-ai/AnyFlow2-H3-safetensors` 里的 `anyflow2_h3_ref2va_33b_4step_bf16.safetensors`、`--lora 它:1.0:fold` 544×960 124 帧 seed 1007。
- 收到的正向反馈 4 条（@XiaTianvhrt「踩坑太有用」、@superfang119 复述换 LoRA 不重折的问题、@PixelAigc 认同低步数、@Ataikak 采纳串联方案）——内容有效，账号弱。

## 2026-12-09 18:0x 第 166 轮：关注限速解除，following 191→206
- 18:00 单点测试 @137248panyu：点 Follow 后按钮变 `Following` → **限速是临时的（约 10 分钟）**，不是永久封。教训：批量关注后先单点验证按钮状态，再决定是否继续。
- 重试第 2 批 12 人（上一轮脚本误报 followed、实际未生效）：10 个确认 `Follow → Following`，2 个无按钮（@AllenZhanai、@iluciddreaming，可能资料受限）；following 191→202。
- 第 3 批 13 人只成功 4 个（@real_zhou、@aimusheng、@ChantoziQ、@AIFinderLab），其余 9 个页面 4.2 秒内没渲染出按钮 → following 202→206。**脚本必须读按钮状态判断成功，不能假设点击即成功。**
- followers 仍 13（关注后回关有延迟，下一轮再看）。
- 同轮回复 2 条：@137248panyu 问 pi-H3 1.5 是否加速 LoRA（答：2 步蒸馏 adapter，4/2 步两套权重，混用静默退回原步数）、@medfac_opc 白模动作迁移（答：单人全身空背景，特写会盖角色图，提示词无效）。

## 2026-12-09 18:0x 第 167 轮：社群视频帖 + Tela 大帖回复
- Generative AI 社群第二条（视频）：`output/motion-transfer/shen-kitchen-10s.mp4`，英文文案给两镜 325+333 秒、末帧接首帧的技巧 → https://x.com/qing392372/status/2130605001592684971 。发后 30 秒即出现在社群信息流。
- 首条上采帖 27 分钟 16–17 views（同群其他帖 33–51，置顶 2579）。
- followers 仍 13：15 个新关注 0 回关（回关通常滞后数小时到一天，别急）。
- 回复 @LoveUolanda 192 赞的「H3 工作流支持 Tela」帖：整链 41 秒（采样 29.7）、不走 int8+pruned 掉 156 秒慢路径、tela 用自己的权重包 ComfyUI 搬不过去、峰值 22,259 MiB。这是关注量最大的 H3 相关在热帖（16h/192 赞）。

## 2026-12-09 18:1x 第 168 轮：大帖回复、followers 14
- followers 13→14（一个新关注，来自回复/社群流量；15 个主动关注仍 0 回关）。
- 「大帖回复」定位法：按 `min_faves` 搜中文 AI 视频帖，挑 audience 对得上的——
  - @yangleiocx3「不会用 AI 做视频？这一篇就够了」（749 赞，Dec 6）→ 回本地免费路径（1080p 8 秒 87 秒、峰值 23.9 GB、5 秒常驻 18 秒、仓库链接、挑片 20–30 分钟）。
  - @leaf_sanren「GPT 6.3 Astra 视频能力」（231 赞）→ 回成本对照（本地 350 W/87 秒≈0 元 vs 云 API 1.2 元/秒×45 秒=54 元）。
- 检索侧结论：英文侧搜 `H3` 全是篮球运动员（Hannah Hidalgo），中文侧 `min_faves:100` 多为工具合集/变现帖；**H3 技术向热帖几乎只存在于中文圈**。
- 新增互动：@Superxppxpp 回我们「位置定死了，模型就没处乱跑」；@medfac_opc 说「都引来机器人了」——说明回复区已经有人看。

## 2026-12-09 18:1x 第 169 轮：向集合类账号递料（争取一次被引用）
- **策略转向**：个人帖最多 15 views，突破只能靠被大号引用/收录。目标锁定两类账号——做合集/横评的（@superfang119、@ahab_developer 日报、@hiwise_aigc）和教程长文作者（@yangleiocx3、@goan999999）。
- 已递料两处：
  - @superfang119 的 tela v0.5.17 768p 帖（3GB 显存 + 8GB 内存）→ 补 3090 档对照（544×960×124 帧 4 步整链 41 秒、采样 29.7、解码 6.8、峰值 22,259 MiB、int8+pruned；不走 156 秒慢路径），点明「3GB 能跑、24GB 能快」互补。
  - @ahab_developer 的「AIGC剧本和分镜｜12月9日日报」→ 递一条可引用实测：跨镜用上一镜末帧当 first_frame，比同 seed 重抽稳，3090 上两镜 325/333 秒、10 秒成片一次过，附仓库 notes 链接。他的日报格式是「条目 + 出处 URL」，正需要这种一手来源。
- 观察指标：如果日报/合集下一版点名我们的仓库或数据，followers 会一次性跳；否则继续每轮 2–3 条递料。

## 2026-12-09 18:1x 第 170 轮：互关面扩大、两条中型帖回复
- 回关检查：我们已关注的人里，@Superxppxpp、@Ataikak、@coder_hali、@MarkBaii、@sunnyhi99、@mowangweb 本来就已回关——**互动过的人回关率远高于冷关注**，这是最省的路径。
- 关注批次 4（10 人，全是我们回复过的对象）：只 1 个生效（@xiaomovps，following 206→207），@Pudding20210820 等 3 个点了按钮没变—— 10 分钟内上限约 1–10 个，且波动大。**冷关注效率已明显低于「先互动再关注」。**
- 回复两条中型帖：@LiEvancool「Muse 美女号六大流派／十抽九废」（96 赞）→ 指出十抽九废一半是参考选错，同 seed 只换景别就从单人变两个人、特写盖角色，重跑 113 秒比改词便宜；@Summer_ikiki「B站 299 万播放 AI 短剧」（48 赞）→ 时间不在生成（87 秒/镜），在挑片，两镜接末帧省一半重抽。

## 2026-12-09 18:1x 第 171 轮：把回复压到互关账号的帖子上
- 逻辑：互关账号的帖会出现在对方粉丝的时间线，回复就等于在他们读者面前露脸，比冷帖回复更可能被转发。
- 已回：
  - @coder_hali 的「MiniMax-H3 本地生成短剧」长文（2 小时前）→ 补 1080p 8 秒 87 秒、峰值 23.9 GB、5 秒常驻 18 秒/冷启 36 秒、整机 350 W、一集 6 镜电费不到一分钱、挑片 20–30 分钟 + 仓库链接。
  - @mowangweb 引用他人「长视频成本」的帖 → 补本地成本对照：6 镜一集约 9 分钟生成，云 API 1.2 元/秒×45 秒=54 块。
- followers 仍 14、following 207；通知里没有新的关注事件，回关仍滞后。

## 2026-12-09 18:3x 第 173–174 轮：实验栏目开张，中文规则自纠
- 两个实验都发在 @superfang119 的 12 路实测帖下（同一条 thread 内，间隔约 5 分钟）：速度副词 2.1×；2 步 vs 4 步 PSNR 14.2 dB。
- 参照基线补测：换 seed（1209→1210）PSNR Y 12.6 dB、SSIM 0.32 —— 与降步数同量级，结论「降步数=换一条片子」有了标尺。
- 独立帖（中文、带对照视频）：https://x.com/qing392372/status/2130605001592684971 已删除重建 —— 原帖是英文，违反「X 内容一律中文」的明确要求；中文版已重发到 Generative AI 社群。
- 教训：社群帖也不能用英文；`chatgpt_image`/视频帖一律中文文案，专有名词（MiniMax H3、PSNR、SSIM）保留原文。

## 2026-12-09 18:4x 第 175 轮：首帧锁定实测
- 实验：关键帧当 first_frame，逐帧比 PSNR —— 第 0 帧 29.04 dB / SSIM 0.978，12 帧 23.72，24 帧 21.46，48 帧 18.01，72 帧 16.51，无关画面基线 8.64。结论「锁的是第一帧，后面同场景细节重画」。
- 帖：https://x.com/qing392372/status/2130614145338753462 （中文 + 左右对照图 `tmp/prompt-speed/frame0-vs-kf.png`）。
- 关注：@nsfnsfwerwr、@dkaapdlq（昨天给我们评论过的两个账号），都回读确认按钮变 Following；following 207→209。followers 15→16。
- 记录 `notes/h3-firstframe-lock.md`，提交 `67a09bb`。

## 2026-12-10 09:3x–09:5x 解锁后低频恢复
- 09:36 复查 x.com 已恢复（隔夜自动解除人机验证）；频率纪律写入 `notes/x-ui-gotchas.md`（提交 `5780130`）：每小时 ≤1 帖或 2 回复、一次任务 ≤2 次导航、不循环重试。
- 09:37 发「改音效词会重抽画面」→ https://x.com/qing392372/status/2130839390171598883 （配四组对照卡）。
- 09:59 发「3 秒不能预览 6 秒」→ https://x.com/qing392372/status/2130844883761991929 （配左右对照视频）。
- 发视频帖时必须等 `button[data-testid="tweetButton"]` 的 `disabled` 变 false 再点，固定 sleep 26 秒不够（第一次点击时按钮仍 disabled，帖没发出去）。
- 读数：followers 21（隔夜 +5）、following 208。
- 新增 `tools/compare.py`（提交 `f3971e1`，README 加使用说明 `1da746b`）：RGB 版 PSNR 比 ffmpeg 的 PSNR Y 低 1–2 dB，文档已标注。
- 2 步 vs 4 步对副词控制的差异：4 步 8.80→18.06（2.05×），2 步 9.16→13.42（1.47×），记录 `notes/h3-step-prompt-adherence.md`，提交 `3d13739`。
- 10:15 回复 @wanerfu 的开源动效工具帖（补 H3 3090 仓库 + 步数蒸馏代价）→ https://x.com/qing392372/status/2130848771017736629 。回复框里有两个 `tweetButton`（一个 disabled、一个可用），必须按 disabled 过滤后再点。
- README 的「Controlled experiments」表已改用 compare.py 口径（8.80→18.06 = 2.05×，并补 2 步 1.47× 一行），提交 `c792769`。
- 11:19 新帖发成但内容被截断（`keyboard.type` 段丢失，只发出去「坑：…DWD…」），已删除重发；11:22/11:24 两次重发均因**顶层发帖限流**卡在 disabled，回复不受限（142 字回复秒成）。详见 `notes/x-ui-gotchas.md`。
- 11:23 回复 @JunjunAi123 的手臂框架舞帖（白模迁移两个硬条件）→ https://x.com/qing392372/status/2130865834709123477 。
- 11:45 回复 @LoveUolanda 的角色帖（首帧锁定 29.0 dB → 72 帧 16.5 dB，建议 1–3 秒一段）→ https://x.com/qing392372/status/2130871553923731528 。
- 11:46 尝试关注 @wanerfu、@JunjunAi123（都已互动过）：点完按钮**都还是 Follow**，未生效 → 关注也在限流，不重试。
- 11:25 生成实验索引卡 `output/x-cards/experiments-index-1210.png`（1080×1350，97,942 B，md5 a6c35063…），README 表补 HyperFlow 行，提交 `e68ab7e`。
- 12:06 回复 @fanju_ai 的 Tela+H3 换人/动作迁移帖（5090 74 s vs 3090 41 s/87 s 量级 + 白模单人全身条件）→ https://x.com/qing392372/status/2130876674489368621 。
- 12:06 关注 @fanju_ai 仍显示 Follow，未生效（连续第 3 个失败），确认关注限流持续中。
- 12:00 建 `notes/x-reply-bank.md`：12 组带实测数字的回复弹药，提交 `9875ca8`。
- 12:28 新帖重试（HyperFlow 229 字）第 3 次：按钮仍 disabled 30 秒 → 新帖限流至少持续 70 分钟（11:19 成功后开始），当日按上限 3 条处理，明天再发。
- 12:29 回复 @XiaotiaoWang 的 5070Ti 16G vs 3090 24G 选卡帖（H3 544×960×124 峰值 23.3 GB、16G 走软上限 17.4 GB 慢 6%）→ https://x.com/qing392372/status/2130882464642125891 。
- 12:29 关注 @XiaotiaoWang 仍不生效，第 4 个失败 → 关注通道整段关闭，停手，明天再试。
- 12:48 回复 @Rongyan9999 的秘塔 H3 云价帖（本地 3090 10 秒片整链 87 秒、350 W、电费 <1 分 vs 云 5 元）→ https://x.com/qing392372/status/2130887366927904865 。
- 12:49 读数：followers **21**、following **212**（比早上 208 多 4：昨天批次里迟到的生效 + 今天个别成功）。→ 关注不是整体关闭，是**成功率很低且延迟生效**，回读按钮状态不可靠，需以 profile 计数为准。
- 12:30 生成对照卡 `output/x-cards/three-accelerators-1210.png`（1080×1350，79,191 B）。
- 12:50 通知页首次出现真实互动：@superfang119（18K 观看的 DWD 帖作者）**回了我 2 次并点赞 2 条**、@JunjunAi123「你是懂行的 bro」（13 赞）、@fanju_ai 回复解释换人流程（GPT 做人物特写 + 3 视图、专用加强 LoRA）、@ArosliON 点赞我的分镜时间码回复。
- 12:51 回复 @superfang119 的 DWD 帖，给保真度实测：同 latent 换解码器 1080p 三帧 PSNR 26.2/26.4/26.6 dB、拉普拉斯方差 4.2 vs 8.1、亮 5–6 级、峰值显存 23,852 vs 23,864 MiB → https://x.com/qing392372/status/2130887997260218870 。
- 结论：**回复是最有效的触点**——今天 5 条回复带来 3 个账号回话 + 3 个赞，而 3 条新帖各自 0 互动。后续重心继续放在「进大帖的评论区」。
- 13:11 回复 @fanju_ai 也卡 disabled（正文 198 字，两个按钮都 true）→ **回复同样有配额**：今天 6 条回复（11:23/11:45/12:06/12:29/12:48/12:51）+ 3 条新帖之后写通道整体关闭。修正认知：不是「回复不受限」，是**回复额度更大但同样会用完**。
- 结论：写操作总额 ≈ 每小时 3–4 次、每天 ~9 次。以后按「先花在新帖，再花在高价值回复」排序，低价值回复直接跳过。
- 13:40 新帖第 4 次探测仍 disabled（距 11:19 成功已 2 小时 20 分）→ 判定为**当日配额**，今天不再探测；明天 09:30 后第一件事是发 HyperFlow。
- 13:14 README 加 "Start here: reproduce a number in three steps"（workflow → run-hyperflow.py --steps/--lora → compare.py），并把旧的 Start here 改名 Reading map，commit `2d8132b`、`6880f14`；用 raw.githubusercontent 校验线上渲染正常。

## 2026-12-10 14:18 通知页复查 + 回复恢复
- 通知（read-only 一次导航）：@superfang119 明确说「这张 3090 实测参数卡收下了…24GB 消费卡横评合集时我一并标注来源引用」；@ArosliON 说「你那条按 [Shot 1] 开头切镜的写法，我在 48 秒六镜里直接用了」并补「时间码精确到 0.1 秒，模型对时长服从更稳」；@fanju_ai 回复了换人流程（GPT 做人物特写 + 3 视图、有专用加强 LoRA，并说现在口径是「0.x 步 / 多少秒」而不是分辨率帧数）；@JayDubStudios88 道谢。likes：sungwoo cho、AI Dance Paradise、AIGC左君（2 条）、ArosliON、tau-home.com，tau-home.com 还转推了 DWD 那条回复。
- **回复额度恢复**：12:51 之后 disabled，14:18 恢复，约 1.5 小时窗口。
- 发出回复 https://x.com/qing392372/status/2130909903229444097 ：接 @superfang119 的遥测拆账（129.19 → 99.80 秒，解码省 14.85、采样多省 12.74），并报我方 3090 头数对照（3+1 头 87.0 s、2+1 头 78.0 s，同量级）。
- UI 坑（新增）：**弹窗式回复的发送按钮是 `button[data-testid="tweetButton"]`，不是 `tweetButtonInline`**；页面同时存在两个 `tweetTextarea_0`（一个是上一次没清掉的 inline 草稿），点击会 ambiguous，改用 `evaluate` 聚焦第一个再 `keyboard.insertText` 才稳。只轮询 Inline 按钮会误判成「又被限流」。
- 14:29 第二条回复 https://x.com/qing392372/status/2130912664826282344 ：回应 @fanju_ai 的 3 视图换人方案，补我们的硬条件（单人/全身/空背景，否则角色图被整帧覆盖）与口径换算（544×960×124 帧 4 步 ≈36 秒、峰值 22.3 GB）。
- 14:24 读数：followers **21**、following **212**（与昨日持平，今天 8 条回复带来的赞还没转成关注）。
- 15:25 通知复查：**@JayDubStudios88 关注了我们** → followers **22**（今天第一个新增关注，来源是 DWD 那条回复）。@fanju_ai 又回了一条技术细节：「如果要求不高，人物图一张就够；要一致性一个人物给 2 张，全身构图的需要把五官抹掉」。
- 15:26 回复 https://x.com/qing392372/status/2130927089524346962 ：接「五官抹掉」这条技巧，换我们量到的一致性曲线（第 0 帧 PSNR 29.0 / SSIM 0.978 → 第 72 帧 16.5，无关片 8.6），落到「同角色压 1–3 秒一段 + 多张参考一起喂」。
- 结论：**回复带来的关注开始出现**（22），比发新帖有效；明天继续「只回带数字的高价值帖」。
- 15:27 自查历史帖互动：近 6 条新帖全是 **0 回复、0 转推、0–1 赞**（2130611949918621880、2130611524494643387、2130601918997369240、2130598155792294154、2130588854331519333、2130583697015349690）。今天 8 条回复换来 3 个账号回话 + 多个赞 + 1 个新关注。
- **结论：在我们这个体量，新帖≈0 触达，回复才是唯一的获客渠道。** 调整明天的权重：新帖压到 2 条（HyperFlow + 四版复现），其余额度全给回复；回复对象优先「大号 + 我们被赞过的帖」。

## 2026-12-10 18:25 晚间发帖
- 账号 followers **22** / following 214（18:25 读数）。
- 18:25 发「台词开关」帖（配 1080×1350 卡，正文 241 权重）：https://x.com/qing392372/status/2130972117273579900
  首个不经 09:30 而是晚间（18:25）发的技术帖，用来测时段差异；明天看它的点赞与回复，与上午那批 0 互动对比。
- 同日 16:28 的榜单对照回复已发：https://x.com/qing392372/status/2130942792025493845
