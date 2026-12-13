// 自动续写置顶线程：读线程稿的「## N」段落，按当前已发条数往后补。
// 控制文件 /tmp/x-task.json：{"rootTweet":"https://x.com/uid/status/ROOT","mdPath":"/abs/notes/x-thread-h3-3090.md","budget":3,"send":true}
const fs = await import("node:fs/promises");
const cfg = JSON.parse(await fs.readFile("/tmp/x-task.json", "utf8"));
const md = await fs.readFile(cfg.mdPath, "utf8");
const parts = [...md.matchAll(/^## (\d+)\n([\s\S]*?)(?=\n## |\s*$)/gm)].map((m) => ({ n: +m[1], text: m[2].trim() }));
const weight = (t) => [...t].reduce((n, c) => n + (c.codePointAt(0) > 0x2000 ? 2 : 1), 0);
for (const p of parts) if (weight(p.text) > 275) console.log("WARN part " + p.n + " weight " + weight(p.text));

const task = await taskSpace("x thread advance " + new Date().toISOString().slice(11, 19).replace(/:/g, ""));
const page = task.page("p1");

async function own() {
  await page.goto(cfg.rootTweet);
  try { await page.waitForSelector('article[data-testid="tweet"]', { timeout: 20000 }); } catch (e) {}
  await new Promise((r) => setTimeout(r, 1500));
  return page.evaluate(() => [...document.querySelectorAll('article[data-testid="tweet"]')].map((a) => {
    const links = [...a.querySelectorAll('a[href*="/status/"]')]
      .map((x) => (x.getAttribute("href") || "").replace(/\/analytics$/, ""))
      .filter((h) => /^\/[^/]+\/status\/\d+$/.test(h));
    const own = links.find((h) => h.includes("/xiyou392372/status/")) || links[links.length - 1] || "";
    return { href: own, text: (a.querySelector('div[data-testid="tweetText"]')?.textContent || "").trim().slice(0, 40) };
  }));
}

let list = await own();
console.log("have " + list.length + " of " + parts.length);
for (let i = 0; i < cfg.budget && list.length < parts.length; i++) {
  const last = list[list.length - 1];
  const parent = "https://x.com" + last.href;
  const next = parts[list.length];
  console.log(`posting part ${next.n} as reply to ${parent} (weight ${weight(next.text)})`);
  if (!cfg.send) { console.log("DRY " + next.text); break; }

  await page.goto(parent);
  try { await page.waitForSelector('div[data-testid="tweetTextarea_0"]', { timeout: 20000 }); } catch (e) {}
  await page.click('div[data-testid="tweetTextarea_0"]', { label: "focus reply box" });
  await new Promise((r) => setTimeout(r, 500));
  await page.cdp("Input.insertText", { text: next.text });
  await new Promise((r) => setTimeout(r, 900));
  const st = await page.evaluate(() => {
    const b = document.querySelector('button[data-testid="tweetButton"], button[data-testid="tweetButtonInline"]');
    return b ? b.disabled : null;
  });
  if (st !== false) { console.log("button disabled, stop"); break; }
  await page.evaluate(() => document.querySelector('button[data-testid="tweetButton"], button[data-testid="tweetButtonInline"]').click());
  await new Promise((r) => setTimeout(r, 7000));
  const after = await own();
  console.log("now " + after.length + (after.length > list.length ? "  POSTED" : "  NOT POSTED"));
  if (after.length <= list.length) { console.log("stop to avoid duplicates"); break; }
  list = after;
  await new Promise((r) => setTimeout(r, 45000));
}
console.log("final " + list.length + "/" + parts.length);
await task.finish({ keep: "all" });
