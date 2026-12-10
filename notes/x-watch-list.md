# 每天第一件事：扫关注列表里的新帖（回复要抢前 30 分钟）

我们自己发了 20 多条新帖，互动长期是 0；能带来关注的全部是回复。但回复也有个前提：**要早**。
一条帖子的前 30 分钟是它最容易被别人看到评论区的时候，晚 6 小时的回复基本没人翻到。

## 监测名单（按「我们插得进去」排序）

| 账号 | 为什么盯 | 我们插得进去的点 |
|---|---|---|
| @superfang119 | 会引用我们的数据，12 路同种子实测 | DWD、tela、量化、2 步 vs 4 步 |
| @fanju_ai | 做 tela 教程、换人流程 | 引擎对比、换人条件 |
| @PixelAigc | 多参考图玩法、本地实测 | 一致性曲线、2 步出量 |
| @JunjunAi123 | 白模迁移、动作 | 白模三条件、参考图张数 |
| @cc6pazpo | 榜单/横评 | 墙钟差 3.3 倍的对照 |
| @GlennHasABeard | 提示词小技巧 | 否定句无效、正向约束 |

## 扫帖脚本（只读，不占额度）

```js
const task = await taskSpace("x-notifications-check");
const page = task.page("p1");
const targets = ["superfang119","fanju_ai","PixelAigc","JunjunAi123","cc6pazpo","GlennHasABeard"];
const hits = [];
for (const h of targets) {
  await page.goto(`https://x.com/${h}`);
  await new Promise(r => setTimeout(r, 5000));
  const posts = await page.evaluate(() => [...document.querySelectorAll('article')].slice(0,3).map(a => {
    const t = a.querySelector('time');
    const link = t?.closest('a')?.getAttribute('href') || null;
    return { link, when: t?.getAttribute('datetime') || null, txt: a.innerText.replace(/\n+/g,' ').slice(0,160) };
  }));
  hits.push({ h, posts });
}
console.log(JSON.stringify(hits, null, 1));
```

判断：`when` 在 30 分钟内 → 立刻回；超过 3 小时 → 只有当它是他们主推的帖子（点赞数还在涨）才回。

## 判据（避免白花额度）

- 对方帖子里必须有一个**我们能用一个数字回答的缺口**，否则跳过。
- 回复第一行就要有数字或反常识结论，不要「说得好」「学习了」。
- 回复里不贴链接（带链接的回复在 X 上会被降权），要指仓库就用「仓库里那条 `notes/xxx.md`」这种文字指路。
- 每天最多 3–4 条回复（实测超过就被限），留 1 条额度给当天突然出现的高价值帖。

## 2026-12-10 20:31 实时搜索结果（浏览器 Latest，非索引）

| 账号 | 帖子 | 时间 | 处理 |
|---|---|---|---|
| @PixelAigc | pi-H3 1.5 工作流更新，3060 12G / 4070 16G 实测，主打 agent + 多集人物一致性 | 20:26 | ✅ 20:31 已回（显存 + 一致性衰减） |
| @chsengni | 「minimax h3 极速生成视频 / 低价部署 mcp」#tela #FDE | 20:23 | ✅ 20:32 已回（三路线秒数 + 2/4 步不是同一 take） |
| @CbYUXUwCzA42820 | H3 生成的「覚醒の日」视频 | 20:29 | 跳过（纯作品展示，无数据可接，避免硬凑） |

