// X 账号只读体检：关注数、粉丝数，以及 pinned 线程当前写到第几条。
// 用法：先把任务参数写进 /tmp/x-task.json，再 `~/.local/bin/ego-browser nodejs < tools/x-status.js`
//   {"handle":"xiyou392372","threadTweet":"https://x.com/.../status/..."}
const fs = await import("node:fs/promises");
const cfg = JSON.parse(await fs.readFile("/tmp/x-task.json", "utf8"));
const task = await taskSpace("x status " + new Date().toISOString().slice(11, 19).replace(/:/g, ""));
const page = task.page("p1");
await page.goto(`https://x.com/${cfg.handle}`);
try { await page.waitForSelector('article[data-testid="tweet"]', { timeout: 20000 }); } catch (e) { console.log("timeline wait failed: " + e.message); }

const read = async () => page.evaluate(() => {
  const txt = (el) => (el && el.textContent || "").trim();
  const links = [...document.querySelectorAll('a[href$="/verified_followers"], a[href$="/followers"], a[href$="/following"]')]
    .map((a) => ({ href: a.getAttribute("href"), text: txt(a) }));
  const stats = {};
  for (const a of links) {
    const m = a.href.match(/\/(following|verified_followers|followers)$/);
    if (m && a.text) stats[m[1]] = a.text;
  }
  const tweets = [...document.querySelectorAll('article[data-testid="tweet"]')].map((art) => ({
    text: txt(art.querySelector('div[data-testid="tweetText"]')).slice(0, 90),
    time: art.querySelector("time") ? art.querySelector("time").getAttribute("datetime") : null,
    media: art.querySelectorAll('div[data-testid="tweetPhoto"], video').length,
  }));
  return { stats, tweets, url: location.href };
});

const out = await read();
console.log(JSON.stringify({ handle: cfg.handle, ...out }, null, 1));

if (cfg.threadTweet) {
  await page.goto(cfg.threadTweet);
  try { await page.waitForSelector('article[data-testid="tweet"]', { timeout: 20000 }); } catch (e) { console.log("thread wait failed: " + e.message); }
  const parts = await page.evaluate(() => {
    const arts = [...document.querySelectorAll('article[data-testid="tweet"]')];
    return arts.map((a) => ({
      text: (a.querySelector('div[data-testid="tweetText"]')?.textContent || "").trim().slice(0, 60),
      href: a.querySelector('a[href*="/status/"]')?.getAttribute("href") || "",
    }));
  });
  console.log(JSON.stringify({ threadParts: parts.length, parts }, null, 1));
}
await task.finish({ keep: "all" });
