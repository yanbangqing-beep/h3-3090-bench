// 找写得长的 H3 / 视频生成长文帖，供引用转发（quote）用
// 用法: ~/.local/bin/ego-browser nodejs < tools/x-find-longform.js
const fs = await import("node:fs/promises");
const queries = [
  '(导演台 OR Tela OR DWD OR 一致性 OR 分镜) (H3 OR 视频) min_faves:20 since:2026-11-15 -filter:replies',
  '("AI 视频" OR "AI 短片") (踩坑 OR 复盘 OR 总结) min_faves:30 since:2026-11-15 -filter:replies',
  '(ref2va OR fl2va OR i2va) min_faves:15 since:2026-11-15 -filter:replies',
  '(声音 OR 音频 OR 对白) (视频生成 OR H3) min_faves:20 since:2026-11-15 -filter:replies',
  '("MiniMax H3" OR "minimax h3" OR 海螺视频) min_faves:20 since:2026-11-01 -filter:replies',
  '(H3 lora OR H3 workflow OR H3 工作流) min_faves:20 since:2026-11-01 -filter:replies',
  '(AI 短片 OR AI film OR AI 视频) 教程 min_faves:80 since:2026-11-01 -filter:replies lang:zh',
  '(video model OR 视频模型) (prompt OR 提示词) min_faves:100 since:2026-11-01 -filter:replies',
];
const task = await taskSpace("x longform " + Date.now());
const page = await task.page("p1");
const seen = new Map();
for (const q of queries) {
  await page.goto("https://x.com/search?q=" + encodeURIComponent(q) + "&f=top");
  await new Promise((r) => setTimeout(r, 8500));
  const rows = await page.evaluate(() =>
    [...document.querySelectorAll('article[data-testid="tweet"]')].slice(0, 15).map((a) => {
      const t = a.querySelector('div[data-testid="tweetText"]')?.innerText || "";
      return {
        likes: (a.querySelector('[data-testid="like"]')?.innerText || "").replace(/\s/g, ""),
        chars: t.replace(/\s+/g, " ").length,
        head: t.replace(/\s+/g, " ").slice(0, 120),
        link: (a.querySelector('a[href*="/status/"]') || {}).getAttribute?.("href") || "",
      };
    })
  );
  for (const r of rows) {
    if (!r.link || r.link.includes("/xiyou392372/")) continue;
    if (seen.has(r.link)) continue;
    const n = r.likes.endsWith("K") ? parseFloat(r.likes) * 1000 : parseFloat(r.likes) || 0;
    if (n < 30) continue;
    if (r.chars < 180) continue; // 只要长文
    seen.set(r.link, { ...r, likesNum: n });
  }
}
const list = [...seen.values()].sort((a, b) => b.likesNum - a.likesNum).slice(0, 15);
await fs.writeFile("/Volumes/Data/work_space/AI_deepseek_harness/bench/h3-3090/repo/notes/x-longform-pool.json", JSON.stringify({ at: new Date().toISOString(), items: list }, null, 2));
console.log("longform", list.length);
for (const t of list) console.log(t.likes, t.chars, t.link, t.head.slice(0, 70));
