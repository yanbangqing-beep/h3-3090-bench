// 找出值得回复的高互动 H3 帖，落 notes/x-targets-pool.json
// 用法: ~/.local/bin/ego-browser nodejs < tools/x-find-targets.js
const fs = await import("node:fs/promises");
const queries = [
  '("MiniMax H3" OR "H3" 视频生成) min_faves:15 since:2026-12-11 -filter:replies',
  '(ComfyUI OR 本地部署) (视频 OR 短剧) min_faves:15 since:2026-12-11 -filter:replies',
  '(时间码 OR 首尾帧 OR 参考生视频) min_faves:10 since:2026-12-11 -filter:replies',
];
const task = await taskSpace("x targets " + new Date().toISOString().slice(11, 19).replace(/:/g, ""));
const page = await task.page("p1");
const seen = new Map();
for (const q of queries) {
  await page.goto("https://x.com/search?q=" + encodeURIComponent(q) + "&f=top");
  await new Promise((r) => setTimeout(r, 8000));
  const rows = await page.evaluate(() =>
    [...document.querySelectorAll('article[data-testid="tweet"]')].slice(0, 12).map((a) => ({
      likes: (a.querySelector('[data-testid="like"]')?.innerText || "").replace(/\s/g, ""),
      text: (a.querySelector('div[data-testid="tweetText"]')?.innerText || "").replace(/\s+/g, " ").slice(0, 100),
      link: (a.querySelector('a[href*="/status/"]') || {}).getAttribute?.("href") || "",
    }))
  );
  for (const r of rows) {
    if (!r.link || r.link.includes("/xiyou392372/")) continue;
    if (seen.has(r.link)) continue;
    const n = r.likes.endsWith("K") ? parseFloat(r.likes) * 1000 : parseFloat(r.likes) || 0;
    if (n < 10) continue;
    seen.set(r.link, { ...r, likesNum: n });
  }
}
const list = [...seen.values()].sort((a, b) => b.likesNum - a.likesNum).slice(0, 20);
await fs.writeFile("/Volumes/Data/work_space/AI_deepseek_harness/bench/h3-3090/repo/notes/x-targets-pool.json", JSON.stringify({ at: new Date().toISOString(), items: list }, null, 2));
console.log("targets", list.length);
for (const t of list) console.log(t.likes, t.link, t.text.slice(0, 60));
