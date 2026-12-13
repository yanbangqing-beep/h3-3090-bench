// 早上用：找 6 小时内、有数字的 H3 帖，按「赞数 × 新鲜度」排序，输出候选。
// 用法: ~/.local/bin/ego-browser nodejs < tools/x-reply-candidates.js
const fs = await import("node:fs/promises");
const queries = [
  '("MiniMax H3" OR "H3" OR 海螺视频) min_faves:20 -filter:replies',
  '(ComfyUI OR 本地部署) (H3 OR 视频生成) min_faves:15 -filter:replies',
  '(H3) (显存 OR 步数 OR 时长 OR 一致性 OR 音频) min_faves:10 -filter:replies',
  '(AI 视频 OR AI video) (工作流 OR workflow OR 本地 OR local) min_faves:30 -filter:replies',
  '(视频模型 OR video model) (显存 OR VRAM OR 速度 OR speed) min_faves:30 -filter:replies',
];
const task = await taskSpace("x cand " + Date.now());
const page = await task.page("p1");
const seen = new Map();
const now = Date.now();
for (const q of queries) {
  await page.goto("https://x.com/search?q=" + encodeURIComponent(q) + "&f=latest");
  await new Promise((r) => setTimeout(r, 8000));
  const rows = await page.evaluate(() =>
    [...document.querySelectorAll('article[data-testid="tweet"]')].slice(0, 15).map((a) => {
      const t = a.querySelector('div[data-testid="tweetText"]')?.innerText || "";
      return {
        likes: (a.querySelector('[data-testid="like"]')?.innerText || "").replace(/\s/g, ""),
        when: a.querySelector("time")?.getAttribute("datetime") || "",
        chars: t.replace(/\s+/g, " ").length,
        head: t.replace(/\s+/g, " ").slice(0, 100),
        link: (a.querySelector('a[href*="/status/"]') || {}).getAttribute?.("href") || "",
      };
    })
  );
  for (const r of rows) {
    const m = r.link.match(/\/([^/]+)\/status\/(\d+)/);
    if (!m || m[1] === "xiyou392372") continue;
    if (seen.has(m[2])) continue;
    const n = r.likes.endsWith("K") ? parseFloat(r.likes) * 1000 : parseFloat(r.likes) || 0;
    const hrs = r.when ? (now - Date.parse(r.when)) / 36e5 : 99;
    if (n < 5 || hrs > 14) continue;
    seen.set(m[2], { likesNum: n, hoursOld: +hrs.toFixed(1), handle: m[1], link: `https://x.com/${m[1]}/status/${m[2]}`, chars: r.chars, head: r.head });
  }
}
const list = [...seen.values()].sort((a, b) => (b.likesNum / (b.hoursOld + 1)) - (a.likesNum / (a.hoursOld + 1))).slice(0, 10);
await fs.writeFile("/Volumes/Data/work_space/AI_deepseek_harness/bench/h3-3090/repo/notes/x-reply-candidates.json", JSON.stringify({ at: new Date().toISOString(), items: list }, null, 2));
console.log("candidates " + list.length);
for (const t of list) console.log(t.likesNum + "赞 " + t.hoursOld + "h " + t.link + "  " + t.head.slice(0, 60));
