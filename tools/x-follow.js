// 关注一个账号并回读按钮状态。控制文件 /tmp/x-follow.json：{"handle":"PixelAigc"}
const fs = await import("node:fs/promises");
const cfg = JSON.parse(await fs.readFile("/tmp/x-follow.json", "utf8"));
const task = await taskSpace("x follow " + new Date().toISOString().slice(11, 19).replace(/:/g, ""));
const page = task.page("p1");
await page.goto("https://x.com/" + cfg.handle);
try { await page.waitForSelector('div[data-testid="UserName"]', { timeout: 25000 }); } catch (e) {}
await new Promise((r) => setTimeout(r, 2500));
const exists = await page.evaluate(() => !/doesn.t exist/i.test(document.body.innerText));
if (!exists) { console.log("FOLLOW " + cfg.handle + " account-not-found"); await task.finish({ keep: "all" }); }
const before = await page.evaluate(() => document.querySelector('div[data-testid="UserName"]')?.parentElement?.parentElement?.parentElement?.innerText.match(/(Following|Follow back|Follow)/)?.[0] || "");
const btn = await page.evaluate(() => {
  const b = [...document.querySelectorAll('div[data-testid="UserName"] ~ * button, button')].find((x) => /^(Follow|Following|Follow back)$/.test((x.innerText || "").trim()));
  if (!b) return null;
  const label = b.innerText.trim();
  if (label === "Follow") b.click();
  return label;
});
await new Promise((r) => setTimeout(r, 3000));
const after = await page.evaluate(() => {
  const b = [...document.querySelectorAll('button')].find((x) => /^(Follow|Following|Follow back)$/.test((x.innerText || "").trim()));
  return b ? b.innerText.trim() : "?";
});
console.log("FOLLOW " + cfg.handle + " label=" + btn + " after=" + after);
await task.finish({ keep: "all" });
