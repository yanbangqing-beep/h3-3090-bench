// 置顶一条推文并回读主页确认（X 一次只允许一条置顶，替换时旧置顶会自动让位）。
// 控制文件 /tmp/x-pin.json：{"tweet":"https://x.com/uid/status/ID","unpinFirst":false}
const fs = await import("node:fs/promises");
const cfg = JSON.parse(await fs.readFile("/tmp/x-pin.json", "utf8"));
const task = await taskSpace("x pin " + new Date().toISOString().slice(11, 19).replace(/:/g, ""));
const page = task.page("p1");

async function openMenuAndPick(texts) {
  const opened = await page.evaluate(() => {
    const art = document.querySelector('article[data-testid="tweet"]');
    const c = art?.querySelector('[data-testid="caret"]') || document.querySelector('[data-testid="caret"]');
    if (!c) return "no caret";
    c.click();
    return "clicked";
  });
  await new Promise((r) => setTimeout(r, 1800));
  const picked = await page.evaluate((want) => {
    const items = [...document.querySelectorAll('div[role="menuitem"], [role="menu"] span, [role="menu"] div')];
    const hit = items.find((el) => want.some((w) => (el.innerText || "").trim().toLowerCase() === w));
    if (hit) { hit.click(); return (hit.innerText || "").trim(); }
    return items.map((el) => (el.innerText || "").trim()).filter(Boolean).slice(0, 12).join(" | ");
  }, texts);
  return picked;
}

await page.goto(cfg.tweet);
try { await page.waitForSelector('[data-testid="caret"]', { timeout: 25000 }); } catch (e) {}
await new Promise((r) => setTimeout(r, 2500));

if (cfg.mode === "unpin") {
  const r = await openMenuAndPick(["unpin from profile", "unpin from your profile", "取消置顶"]);
  console.log("unpin pick: " + r);
  await new Promise((r2) => setTimeout(r2, 2000));
  const dlg = await page.evaluate(() => {
    const b = [...document.querySelectorAll('div[role="dialog"] button')].find((x) => /^(Unpin|取消置顶)$/i.test((x.innerText || "").trim()));
    if (b) { b.click(); return (b.innerText || "").trim(); }
    return [...document.querySelectorAll('div[role="dialog"] button')].map((x) => (x.innerText || "").trim()).join(" | ");
  });
  console.log("unpin dialog: " + dlg);
  await new Promise((r2) => setTimeout(r2, 3500));
  await page.goto("https://x.com/" + cfg.tweet.split("/")[3]);
  try { await page.waitForSelector('article[data-testid="tweet"]', { timeout: 20000 }); } catch (e) {}
  await new Promise((r2) => setTimeout(r2, 2500));
  const t = await page.evaluate(() => /Pinned/i.test(document.querySelector('article[data-testid="tweet"]')?.innerText || ""));
  console.log("VERIFY any-pinned=" + t);
  await task.finish({ keep: "all" });
  process.exit(0);
}

if (cfg.unpinFirst) {
  const old = await openMenuAndPick(["unpin from profile", "unpin from your profile", "取消置顶"]);
  console.log("unpin attempt: " + old);
  await new Promise((r) => setTimeout(r, 2500));
  if (old.includes("|")) await page.keyboard?.("Escape");
}

const res = await openMenuAndPick(["pin to your profile", "pin to profile", "置顶到个人资料", "置顶"]);
console.log("pin pick: " + res);
await new Promise((r) => setTimeout(r, 2500));

// 若有确认弹窗
await page.evaluate(() => {
  const b = [...document.querySelectorAll('div[role="dialog"] button')].find((x) => /^(Pin|置顶)$/.test((x.innerText || "").trim()));
  if (b) b.click();
});
await new Promise((r) => setTimeout(r, 4000));

await page.goto("https://x.com/" + cfg.tweet.split("/")[3]);
try { await page.waitForSelector('article[data-testid="tweet"]', { timeout: 25000 }); } catch (e) {}
await new Promise((r) => setTimeout(r, 3000));
const top = await page.evaluate(() => {
  const a = document.querySelector('article[data-testid="tweet"]');
  return { pinned: /Pinned/i.test(a?.innerText || ""), text: (a?.innerText || "").replace(/\s+/g, " ").slice(0, 60) };
});
console.log("VERIFY pinned=" + top.pinned + " | " + top.text);
await task.finish({ keep: "all" });
