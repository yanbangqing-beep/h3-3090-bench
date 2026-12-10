// 把指定推文置顶，并回读profile确认。控制文件 /tmp/x-pin.json：{"tweet":"...","handle":"qing392372","send":true}
const fs = await import("node:fs/promises");
const cfg = JSON.parse(await fs.readFile("/tmp/x-pin.json", "utf8"));
const task = await taskSpace("x pin " + new Date().toISOString().slice(11, 19).replace(/:/g, ""));
const page = task.page("p1");

await page.goto(cfg.tweet);
try { await page.waitForSelector('article[data-testid="tweet"]', { timeout: 20000 }); } catch (e) {}
await new Promise((r) => setTimeout(r, 1500));

const info = await page.evaluate(() => {
  const arts = [...document.querySelectorAll('article[data-testid="tweet"]')];
  const target = arts.find((a) => [...a.querySelectorAll('a[href*="/status/"]')].some((x) => (x.getAttribute("href") || "").includes(location.pathname.split("/status/")[1])));
  if (!target) return { found: false };
  const caret = target.querySelector('button[data-testid="caret"]');
  if (!caret) return { found: true, caret: false };
  caret.click();
  return { found: true, caret: true };
});
console.log("target " + JSON.stringify(info));
await new Promise((r) => setTimeout(r, 1500));

const menu = await page.evaluate(() => [...document.querySelectorAll('div[role="menuitem"]')].map((m) => (m.textContent || "").trim()));
console.log("menu " + JSON.stringify(menu));

if (cfg.send) {
  const hit = await page.evaluate(() => {
    const item = [...document.querySelectorAll('div[role="menuitem"]')].find((m) => /^(Pin|置顶|Pin to your profile)/i.test((m.textContent || "").trim()));
    if (!item) return false;
    item.click();
    return true;
  });
  console.log("clicked pin: " + hit);
  await new Promise((r) => setTimeout(r, 4000));
  await page.goto(`https://x.com/${cfg.handle}`);
  try { await page.waitForSelector('article[data-testid="tweet"]', { timeout: 20000 }); } catch (e) {}
  await new Promise((r) => setTimeout(r, 1500));
  const pinned = await page.evaluate(() => {
    const label = [...document.querySelectorAll('span, div')].map((e) => (e.textContent || "").trim()).filter((t) => /^(Pinned|已置顶|置顶)$/.test(t));
    return { labels: label.slice(0, 3), firstTweet: (document.querySelector('article[data-testid="tweet"] div[data-testid="tweetText"]')?.textContent || "").trim().slice(0, 40) };
  });
  console.log("profile " + JSON.stringify(pinned));
}
await task.finish({ keep: "all" });
