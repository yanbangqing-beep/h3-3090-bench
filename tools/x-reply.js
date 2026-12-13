// 给指定 tweet 发一条回复（续写线程），发完按线程根节点核对条数。
// 控制文件 /tmp/x-task.json：
//   {"rootTweet":"https://x.com/uid/status/ROOT","parentTweet":".../status/LAST","text":"...","image":null,"send":false}
const fs = await import("node:fs/promises");
const cfg = JSON.parse(await fs.readFile("/tmp/x-task.json", "utf8"));
const weight = [...cfg.text].reduce((n, c) => n + (c.codePointAt(0) > 0x2000 ? 2 : 1), 0);
console.log("weight=" + weight + (weight > 275 ? "  OVER LIMIT" : "  ok"));
if (weight > 275) { console.log("abort: too long"); process.exit(0); }

const task = await taskSpace("x run " + new Date().toISOString().slice(11, 19).replace(/:/g, ""));
const page = task.page("p1");

const needle = cfg.text.replace(/\s+/g, "").slice(0, 12);
async function verifyText() {
  await page.goto(cfg.parentTweet);
  try { await page.waitForSelector('article[data-testid="tweet"]', { timeout: 20000 }); } catch (e) {}
  await new Promise((r) => setTimeout(r, 2000));
  return page.evaluate((n) => [...document.querySelectorAll('article[data-testid="tweet"]')]
    .filter((a) => (a.querySelector('div[data-testid="tweetText"]')?.textContent || "").replace(/\s+/g, "").includes(n)).length, needle);
}

async function ownReply(handle) {
  await page.goto("https://x.com/" + handle + "/with_replies");
  try { await page.waitForSelector('article[data-testid="tweet"]', { timeout: 20000 }); } catch (e) {}
  await new Promise((r) => setTimeout(r, 2500));
  return page.evaluate((n) => [...document.querySelectorAll('article[data-testid="tweet"]')]
    .filter((a) => (a.querySelector('div[data-testid="tweetText"]')?.textContent || "").replace(/\s+/g, "").includes(n)).length, needle);
}

// Count tweets in the thread that already contain our text. It used to count every
// article on the page, which is never zero, so every threaded reply aborted with
// "duplicate" while nothing had been posted (hit on 2026-12-13).
async function ownParts() {
  await page.goto(cfg.rootTweet);
  try { await page.waitForSelector('article[data-testid="tweet"]', { timeout: 20000 }); } catch (e) {}
  await new Promise((r) => setTimeout(r, 1500));
  return page.evaluate((n) => [...document.querySelectorAll('article[data-testid="tweet"]')]
    .filter((a) => (a.querySelector('div[data-testid="tweetText"]')?.textContent || "").replace(/\s+/g, "").includes(n)).length, needle);
}

if (!cfg.send) {
  console.log("DRY RUN\n" + cfg.text);
} else {
  const threaded = cfg.rootTweet && cfg.rootTweet !== cfg.parentTweet;
  if (needle.length < 6) { console.log("abort: needle 太短 needle=" + JSON.stringify(needle)); process.exit(0); }
  const before = threaded ? await ownParts() : await verifyText();
  console.log("matches before = " + before + " needle=" + JSON.stringify(needle));
  if (before > 0) { console.log("abort: 该帖下已有同样文字，跳过（防重复）"); process.exit(0); }

  await page.goto(cfg.parentTweet);
  try { await page.waitForSelector('div[data-testid="tweetTextarea_0"]', { timeout: 20000 }); } catch (e) {}
  await page.click('div[data-testid="tweetTextarea_0"]', { label: "focus reply box" });
  await new Promise((r) => setTimeout(r, 500));
  await page.cdp("Input.insertText", { text: cfg.text });
  await new Promise((r) => setTimeout(r, 800));

  if (cfg.image) {
    const doc = await page.cdp("DOM.getDocument", { depth: 2 });
    const q = await page.cdp("DOM.querySelectorAll", { nodeId: doc.root.nodeId, selector: 'input[data-testid="fileInput"]' });
    for (const nodeId of q.nodeIds) { try { await page.cdp("DOM.setFileInputFiles", { files: [cfg.image], nodeId }); } catch (e) {} }
    await new Promise((r) => setTimeout(r, 6000));
  }

  // 按钮要等它真正解锁；disabled 读到 null 也当未就绪（页面还没渲染完）
  let state = null;
  for (let i = 0; i < 12; i++) {
    state = await page.evaluate(() => {
      const btn = document.querySelector('button[data-testid="tweetButton"], button[data-testid="tweetButtonInline"]');
      return { disabled: btn ? btn.disabled : null };
    });
    if (state.disabled === false) break;
    await new Promise((r) => setTimeout(r, 1000));
  }
  console.log("button " + JSON.stringify(state));
  if (state.disabled !== false) throw new Error("button not ready");

  await page.evaluate(() => {
    document.querySelector('button[data-testid="tweetButton"], button[data-testid="tweetButtonInline"]').click();
  });
  await new Promise((r) => setTimeout(r, 9000));
  let after = threaded ? await ownParts() : await verifyText();
  if (after === before) after = await ownReply(cfg.handle || "xiyou392372");
  console.log("matches after = " + after + (after > before ? "  POSTED" : "  NOT POSTED"));
  if (after > before) {
    let url = "";
    try {
      await page.goto("https://x.com/" + (cfg.handle || "xiyou392372") + "/with_replies");
      try { await page.waitForSelector('article[data-testid="tweet"]', { timeout: 20000 }); } catch (e) {}
      await new Promise((r) => setTimeout(r, 2500));
      url = await page.evaluate((n) => {
        const a = [...document.querySelectorAll('article[data-testid="tweet"]')]
          .find((x) => (x.querySelector('div[data-testid="tweetText"]')?.textContent || "").replace(/\s+/g, "").includes(n));
        return a ? (a.querySelector('a[href*="/status/"]')?.getAttribute("href") || "") : "";
      }, needle);
    } catch (e) { url = "(readback failed: " + e.message + ")"; }
    console.log("URL " + url);
  }
}
await task.finish({ keep: "all" });
