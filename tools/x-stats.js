// 记录账号快照（粉丝/关注/帖数）到 notes/x-stats.jsonl，一天一条（同一天重跑覆盖）。
// 用法: ~/.local/bin/ego-browser nodejs < tools/x-stats.js
const fs = await import("node:fs/promises");
const PATH = "/Volumes/Data/work_space/AI_deepseek_harness/bench/h3-3090/repo/notes/x-stats.jsonl";

const task = await taskSpace("x stats " + Date.now());
const page = await task.page("p1");
await page.goto("https://x.com/xiyou392372");
await new Promise((r) => setTimeout(r, 6000));
const info = await page.evaluate(() => {
  const t = document.body.innerText;
  const num = (s) => (s || "").replace(/[^\d.KM]/g, "");
  return {
    followers: num((t.match(/([\d.,]+[KM]?)\s*Followers/) || [])[1]),
    following: num((t.match(/([\d.,]+[KM]?)\s*Following/) || [])[1]),
    posts: (t.match(/(\d[\d,]*)\s*posts/i) || [])[1] || "",
  };
});
const snap = { at: new Date().toISOString(), ...info };
const day = snap.at.slice(0, 10);

let rows = [];
try {
  rows = (await fs.readFile(PATH, "utf8")).split("\n").filter((l) => l.trim()).map((l) => JSON.parse(l));
} catch (e) { rows = []; }

const prev = rows.length ? rows[rows.length - 1] : null;
rows = rows.filter((r) => (r.at || "").slice(0, 10) !== day);
rows.push(snap);
rows.sort((a, b) => a.at.localeCompare(b.at));
await fs.writeFile(PATH, rows.map((r) => JSON.stringify(r)).join("\n") + "\n");
console.log((prev && prev.at.slice(0, 10) !== day ? "appended " : "updated ") + JSON.stringify(snap) + (prev ? " prev " + JSON.stringify(prev) : ""));
await task.finish({ keep: "all" });
