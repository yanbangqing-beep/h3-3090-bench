// 发一条独立推文（可带一张图），发完在 profile 上核对。
// 控制文件 /tmp/x-post.json：{"handle":"xiyou392372","text":"...","image":"/abs/card.png"|null,"send":false}
const fs = await import("node:fs/promises");
const { resolve } = await import("node:path");
const cfg = JSON.parse(await fs.readFile("/tmp/x-post.json", "utf8"));
const weight = [...cfg.text].reduce((n, c) => n + (c.codePointAt(0) > 0x2000 ? 2 : 1), 0);
console.log("weight=" + weight + (weight > 275 ? "  OVER LIMIT" : "  ok"));
if (weight > 275) { console.log("abort: too long"); process.exit(0); }
const needle = cfg.text.replace(/\s+/g, "").slice(0, 40);

const task = await taskSpace("x post " + new Date().toISOString().slice(11, 19).replace(/:/g, ""));
const page = task.page("p1");
const countOnProfile = async () => {
  await page.goto(`https://x.com/${cfg.handle}`);
  try { await page.waitForSelector('article[data-testid="tweet"]', { timeout: 20000 }); } catch (e) {}
  await new Promise((r) => setTimeout(r, 2000));
  const hit = await page.evaluate((n) => {
    const rows = [...document.querySelectorAll('article[data-testid="tweet"]')];
    const m = rows.map((a) => (a.querySelector('div[data-testid="tweetText"]')?.textContent || "").replace(/\s+/g, ""))
      .filter((t) => t.includes(n));
    const first = rows.find((a) => (a.querySelector('div[data-testid="tweetText"]')?.textContent || "").replace(/\s+/g, "").includes(n));
    return {
      count: m.length,
      sample: (m[0] || "").slice(0, 40),
      link: first?.querySelector('a[href*="/status/"]')?.href || "",
      time: first?.querySelector("time")?.getAttribute("datetime") || "",
    };
  }, needle);
  if (hit.count) console.log("guard hit: " + hit.sample + " @ " + (hit.link || "?") + " " + (hit.time || "?"));
  return hit.count;
};

if (!cfg.send) { console.log("DRY RUN\n" + cfg.text + (cfg.image ? "\nimage: " + cfg.image : "")); }
else {
  // 页面刚加载时可能读到旧状态：命中后等 4 秒重查，三次都命中才认定重复
  let before = 0;
  for (let i = 0; i < 3; i++) {
    before = await countOnProfile();
    if (before === 0) break;
    await new Promise((r) => setTimeout(r, 4000));
  }
  console.log("matches before = " + before);
  if (before > 0 && cfg.force !== true) { console.log("already posted"); await task.finish({ keep: "all" }); process.exit(0); }
  if (before > 0 && cfg.force === true) console.log("force: bypass duplicate guard");

  await page.goto("https://x.com/compose/post");
  try { await page.waitForSelector('div[data-testid="tweetTextarea_0"]', { timeout: 25000 }); } catch (e) {}
  await page.click('div[data-testid="tweetTextarea_0"]', { label: "focus composer" });
  await new Promise((r) => setTimeout(r, 600));
  await page.cdp("Input.insertText", { text: cfg.text });
  await new Promise((r) => setTimeout(r, 900));

  const isVideo = /\.(mp4|mov|webm)$/i.test(cfg.image || "");
  if (cfg.image) {
    cfg.image = resolve(cfg.image);
    const doc = await page.cdp("DOM.getDocument", { depth: 2 });
    const q = await page.cdp("DOM.querySelectorAll", { nodeId: doc.root.nodeId, selector: 'input[data-testid="fileInput"]' });
    for (const nodeId of q.nodeIds) { try { await page.cdp("DOM.setFileInputFiles", { files: [cfg.image], nodeId }); } catch (e) {} }
    for (let i = 0; i < 40; i++) {
      const n = await page.evaluate(() => document.querySelectorAll('div[data-testid="attachments"] img, div[data-testid="attachments"] video').length);
      if (n > 0) break;
      await new Promise((r) => setTimeout(r, 1000));
    }
    const maxWait = isVideo ? 150 : 20;
    for (let i = 0; i < maxWait; i++) {
      const st = await page.evaluate(() => {
        const b = document.querySelector('button[data-testid="tweetButton"], button[data-testid="tweetButtonInline"]');
        return b ? b.disabled : false;
      });
      if (!st) break;
      await new Promise((r) => setTimeout(r, 1000));
    }
    await new Promise((r) => setTimeout(r, 3000));
  }

  if (cfg.probe === true) {
    const n = await page.evaluate(() => document.querySelectorAll('div[data-testid="attachments"] img, div[data-testid="attachments"] video').length);
    console.log("PROBE OK attachments=" + n + " (nothing posted)");
    await task.finish({ keep: "all" });
    process.exit(0);
  }

  const st = await page.evaluate(() => {
    const b = document.querySelector('button[data-testid="tweetButton"], button[data-testid="tweetButtonInline"]');
    return b ? b.disabled : null;
  });
  console.log("button " + st);
  if (st !== false) { console.log("button not ready"); await task.finish({ keep: "all" }); process.exit(0); }
  await page.evaluate(() => document.querySelector('button[data-testid="tweetButton"], button[data-testid="tweetButtonInline"]').click());
  await new Promise((r) => setTimeout(r, 9000));
  const after = await countOnProfile();
  console.log("matches after = " + after + (after > 0 ? "  POSTED" : "  NOT POSTED"));
}
await task.finish({ keep: "all" });
