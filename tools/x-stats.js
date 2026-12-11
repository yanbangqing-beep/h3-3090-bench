// 记录账号快照（粉丝/关注/帖数）到 notes/x-stats.jsonl，一天一条。
// 用法: ~/.local/bin/ego-browser nodejs < tools/x-stats.js
const fs = await import("node:fs/promises");
const task = await taskSpace("x stats " + Date.now());
const page = await task.page("p1");
await page.goto("https://x.com/qing392372");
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
const path = "/Volumes/Data/work_space/AI_deepseek_harness/bench/h3-3090/repo/notes/x-stats.jsonl";
let prev = null;
try {
  const lines = (await fs.readFile(path, "utf8")).trim().split("\n");
  const last = lines[lines.length - 1];
  prev = JSON.parse(last);
  const lastDay = last.at.slice(0, 10);
  if (lastDay === snap.at.slice(0, 10)) {
    await fs.writeFile(path, lines.slice(0, -1).join("\n") + "\n" + JSON.stringify(snap) + "\n");
    console.log("updated " + JSON.stringify(snap) + " prev " + JSON.stringify(prev));
    await task.finish({ keep: "all" });
  }
} catch (e) {}
await fs.appendFile(path, JSON.stringify(snap) + "\n");
console.log("appended " + JSON.stringify(snap) + (prev ? " prev " + JSON.stringify(prev) : ""));
