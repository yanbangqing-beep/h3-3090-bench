// 只读：抓 X 实时搜索（Latest）结果，供挑回复对象。控制文件 /tmp/x-search.json：{"q":"MiniMax H3","max":12}
const fs = await import("node:fs/promises");
const cfg = JSON.parse(await fs.readFile("/tmp/x-search.json", "utf8"));
const task = await taskSpace("x search " + new Date().toISOString().slice(11, 19).replace(/:/g, ""));
const page = task.page("p1");
const url = "https://x.com/search?q=" + encodeURIComponent(cfg.q) + "&src=typed_query&f=" + (cfg.top ? "top" : "live");
await page.goto(url);
try { await page.waitForSelector('article[data-testid="tweet"]', { timeout: 25000 }); } catch (e) { console.log("wait failed: " + e.message); }
await new Promise((r) => setTimeout(r, 2500));
const rows = await page.evaluate(() => [...document.querySelectorAll('article[data-testid="tweet"]')].map((a) => {
  const links = [...a.querySelectorAll('a[href*="/status/"]')].map((x) => (x.getAttribute("href") || "").replace(/\/analytics$/, "")).filter((h) => /^\/[^/]+\/status\/\d+$/.test(h));
  const who = (a.querySelector('div[data-testid="User-Name"]')?.textContent || "").trim().slice(0, 40);
  return {
    href: links[0] || "",
    who,
    time: a.querySelector("time")?.getAttribute("datetime") || "",
    likes: (a.querySelector('div[data-testid="like"] span, button[data-testid="like"] span')?.textContent || "").trim(),
    replies: (a.querySelector('div[data-testid="reply"] span')?.textContent || "").trim(),
    text: (a.querySelector('div[data-testid="tweetText"]')?.textContent || "").trim(),
    media: a.querySelectorAll('div[data-testid="tweetPhoto"], video').length,
  };
}));
console.log(JSON.stringify(rows.slice(0, cfg.max || 12), null, 1));
await task.finish({ keep: "all" });
