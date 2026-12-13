// 回读自己主页最新 3 条：文本开头 / 赞 / 曝光。用于定时发帖后核对。
const task = await taskSpace("x check " + new Date().toISOString().slice(11, 19).replace(/:/g, ""));
const page = await task.newPage();
await page.goto("https://x.com/xiyou392372");
await new Promise((r) => setTimeout(r, 7000));
const rows = await page.evaluate(() =>
  [...document.querySelectorAll('article[data-testid="tweet"]')].slice(0, 3).map((a) => {
    const txt = (a.querySelector('div[data-testid="tweetText"]')?.innerText || "").replace(/\s+/g, " ");
    const va = [...a.querySelectorAll('a')].find((x) => /analytics/i.test(x.getAttribute("href") || ""));
    const views = (va?.innerText || "").replace(/\s+/g, " ");
    const likeEl = a.querySelector('[data-testid="like"]');
    const like = (likeEl?.getAttribute("aria-label") || likeEl?.innerText || "").replace(/\s+/g, " ");
    const link = (a.querySelector('a[href*="/status/"]') || {}).getAttribute?.("href") || "";
    return { txt: txt.slice(0, 30), like, views, link };
  })
);
console.log(JSON.stringify(rows));
