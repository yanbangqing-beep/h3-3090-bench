// 第二轮长文挖掘：不限 H3 品牌，找「有具体数字的 AI 视频长文」
const fs = await import("node:fs/promises");
const queries = [
  '(AI video OR 视频生成) (tutorial OR guide OR 教程) min_faves:100 since:2026-11-10 -filter:replies lang:en',
  '(workflow OR 工作流) (ComfyUI) min_faves:80 since:2026-11-10 -filter:replies',
  '(character consistency OR 角色一致性) (AI film OR 短片 OR video) min_faves:40 since:2026-11-10 -filter:replies',
  '(camera movement OR 运镜 OR 分镜) (AI OR prompt) min_faves:40 since:2026-11-10 -filter:replies',
  '(VRAM OR 显存 OR OOM) (video model OR 视频) min_faves:25 since:2026-11-10 -filter:replies',
  '(audio OR 声音 OR lip sync OR 口型) (H3 OR video gen OR 视频生成) min_faves:25 since:2026-11-10 -filter:replies',
];
const task = await taskSpace("x longform2 " + Date.now());
const page = await task.page("p1");
const seen = new Map();
for (const q of queries) {
  await page.goto("https://x.com/search?q=" + encodeURIComponent(q) + "&f=top");
  await new Promise((r) => setTimeout(r, 8000));
  const rows = await page.evaluate(() =>
    [...document.querySelectorAll('article[data-testid="tweet"]')].slice(0, 14).map((a) => {
      const t = a.querySelector('div[data-testid="tweetText"]')?.innerText || "";
      return {
        likes: (a.querySelector('[data-testid="like"]')?.innerText || "").replace(/\s/g, ""),
        chars: t.replace(/\s+/g, " ").length,
        head: t.replace(/\s+/g, " ").slice(0, 110),
        link: (a.querySelector('a[href*="/status/"]') || {}).getAttribute?.("href") || "",
      };
    })
  );
  for (const r of rows) {
    if (!r.link || r.link.includes("/xiyou392372/")) continue;
    const m = r.link.match(/\/([^/]+)\/status\/(\d+)/);
    if (!m) continue;
    const key = m[2];
    if (seen.has(key)) continue;
    const n = r.likes.endsWith("K") ? parseFloat(r.likes) * 1000 : parseFloat(r.likes) || 0;
    if (n < 25 || r.chars < 260) continue;
    seen.set(key, { likesNum: n, handle: m[1], link: `https://x.com/${m[1]}/status/${m[2]}`, chars: r.chars, head: r.head });
  }
}
const list = [...seen.values()].sort((a, b) => b.likesNum - a.likesNum).slice(0, 20);
await fs.writeFile("/Volumes/Data/work_space/AI_deepseek_harness/bench/h3-3090/repo/notes/x-longform-pool2.json", JSON.stringify({ at: new Date().toISOString(), items: list }, null, 2));
console.log("found", list.length);
for (const t of list) console.log(t.likesNum, t.chars, t.handle, t.head.slice(0, 55));
