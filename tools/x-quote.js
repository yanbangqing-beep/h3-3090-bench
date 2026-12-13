// 引用转发：引用一条已有的帖，加自己的评论。
// 控制文件 /tmp/x-quote.json：{"handle":"xiyou392372","quote":"https://x.com/someone/status/123","text":"...","send":true}
const fs = await import("node:fs/promises");
const cfg = JSON.parse(await fs.readFile("/tmp/x-quote.json", "utf8"));
const weight = [...cfg.text].reduce((n, c) => n + (c.codePointAt(0) > 0x2000 ? 2 : 1), 0);
console.log("weight=" + weight + (weight > 275 ? "  OVER LIMIT" : "  ok"));
if (weight > 275) { console.log("abort: too long"); process.exit(0); }
const needle = cfg.text.replace(/\s+/g, "").slice(0, 40);

const task = await taskSpace("x quote " + new Date().toISOString().slice(11, 19).replace(/:/g, ""));
const page = task.page("p1");

const countOnProfile = async () => {
  await page.goto(`https://x.com/${cfg.handle}`);
  try { await page.waitForSelector('article[data-testid="tweet"]', { timeout: 20000 }); } catch (e) {}
  await new Promise((r) => setTimeout(r, 2000));
  const hit = await page.evaluate((n) => {
    const rows = [...document.querySelectorAll('article[data-testid="tweet"]')];
    const m = rows.map((a) => (a.querySelector('div[data-testid="tweetText"]')?.textContent || "").replace(/\s+/g, ""))
      .filter((t) => t.includes(n));
    return { count: m.length, sample: (m[0] || "").slice(0, 40) };
  }, needle);
  if (hit.count) console.log("guard hit: " + hit.sample);
  return hit.count;
};

const DLG = '[role="dialog"]';
const clickAt = async (sel) => {
  const box = await page.evaluate((s) => {
    const el = document.querySelector('[role="dialog"] ' + s) || document.querySelector(s);
    if (!el) return null;
    el.scrollIntoView({ block: "center" });
    const r = el.getBoundingClientRect();
    return { x: r.x + r.width / 2, y: r.y + r.height / 2 };
  }, sel);
  if (!box) return false;
  await page.cdp("Input.dispatchMouseEvent", { type: "mousePressed", x: box.x, y: box.y, button: "left", clickCount: 1 });
  await page.cdp("Input.dispatchMouseEvent", { type: "mouseReleased", x: box.x, y: box.y, button: "left", clickCount: 1 });
  return true;
};

if (!cfg.send) { console.log("DRY RUN\n" + cfg.text + "\nquote: " + cfg.quote); }
else {
  const before = await countOnProfile();
  console.log("matches before = " + before);
  if (before > 0 && cfg.force !== true) { console.log("already posted"); await task.finish({ keep: "all" }); process.exit(0); }

  await page.goto(cfg.quote);
  try { await page.waitForSelector('article[data-testid="tweet"]', { timeout: 25000 }); } catch (e) {}
  await new Promise((r) => setTimeout(r, 3000));
  if (!(await clickAt('article[data-testid="tweet"] [data-testid="retweet"]'))) { console.log("no retweet button"); await task.finish({ keep: "all" }); process.exit(0); }
  await new Promise((r) => setTimeout(r, 1800));

  const menuBox = await page.evaluate(() => {
    const item = [...document.querySelectorAll('[role="menuitem"]')].find((e) => /quote|引用/i.test(e.innerText || ""));
    if (!item) return null;
    const r = item.getBoundingClientRect();
    return { x: r.x + r.width / 2, y: r.y + r.height / 2, label: item.innerText };
  });
  if (!menuBox) { console.log("no quote menu item"); await task.finish({ keep: "all" }); process.exit(0); }
  console.log("menu: " + menuBox.label.replace(/\s+/g, " "));
  await page.cdp("Input.dispatchMouseEvent", { type: "mousePressed", x: menuBox.x, y: menuBox.y, button: "left", clickCount: 1 });
  await page.cdp("Input.dispatchMouseEvent", { type: "mouseReleased", x: menuBox.x, y: menuBox.y, button: "left", clickCount: 1 });
  await new Promise((r) => setTimeout(r, 6000));
  const hasComposer = await page.evaluate(() => !!document.querySelector('[role="dialog"] div[data-testid="tweetTextarea_0"]'));
  console.log("composer present = " + hasComposer);

  const wantHandle = (cfg.quote || "").split("/status/")[0].split("/").pop();
  const quoted = await page.evaluate((h) => {
    if (document.querySelector('[data-testid="card.wrapper"], [data-testid="quoteTweet"]')) return true;
    const ta = document.querySelector('[role="dialog"] div[data-testid="tweetTextarea_0"]');
    const scope = ta ? ta.closest('[role="dialog"]') || document.body : document.body;
    const txt = scope.innerText || "";
    // 新版引用卡没有 card.wrapper：靠「引用对象作者出现在输入框同一容器里」判断
    return txt.includes("@" + h) && /Quote|引用/.test(txt);
  }, wantHandle);
  if (!quoted) {
    const dbg = await page.evaluate(() => {
      const ta = document.querySelector('div[data-testid="tweetTextarea_0"]');
      const scope = ta ? ta.closest('[role="dialog"]') || document.body : document.body;
      const ids = [...scope.querySelectorAll('[data-testid]')].map((n) => n.getAttribute('data-testid'));
      const uniq = [...new Set(ids)].slice(0, 40);
      return { txt: (scope.innerText || "").replace(/\s+/g, " ").slice(0, 260), ids: uniq };
    });
    console.log("DEBUG txt: " + dbg.txt);
    console.log("DEBUG ids: " + dbg.ids.join(","));
  }
  console.log("quote card in composer = " + quoted);
  if (!quoted) { console.log("abort: composer has no quoted tweet"); await task.finish({ keep: "all" }); process.exit(0); }

  if (cfg.probe === true) { console.log("PROBE OK: quote composer reached, nothing posted"); await task.finish({ keep: "all" }); process.exit(0); }

  await page.click('[role="dialog"] div[data-testid="tweetTextarea_0"]', { label: "focus composer" });
  await new Promise((r) => setTimeout(r, 600));
  await page.cdp("Input.insertText", { text: cfg.text });
  await new Promise((r) => setTimeout(r, 1200));

  if (cfg.probeText === true) {
    const typed = await page.evaluate(() => (document.querySelector('[role="dialog"] div[data-testid="tweetTextarea_0"]')?.innerText || "").replace(/\s+/g, " ").trim());
    const want = cfg.text.replace(/\s+/g, " ").trim();
    const ok = typed.includes(want.slice(0, 40));
    console.log("PROBE-TEXT " + (ok ? "OK" : "MISMATCH") + " typed=" + typed.length + "ch");
    if (!ok) console.log("typed sample: " + typed.slice(0, 120));
    await task.finish({ keep: "all" });
    process.exit(0);
  }

  let st = null;
  for (let i = 0; i < 12; i++) {
    st = await page.evaluate(() => {
      const b = document.querySelector('[role="dialog"] button[data-testid="tweetButton"]') || document.querySelector('button[data-testid="tweetButton"]');
      return b ? b.disabled : null;
    });
    if (st === false) break;
    await new Promise((r) => setTimeout(r, 1000));
  }
  console.log("button " + st);
  if (st !== false) { console.log("button not ready"); await task.finish({ keep: "all" }); process.exit(0); }
  await page.evaluate(() => { const b = document.querySelector('[role="dialog"] button[data-testid="tweetButton"]') || document.querySelector('button[data-testid="tweetButton"]'); b.click(); });
  await new Promise((r) => setTimeout(r, 9000));
  const after = await countOnProfile();
  // 发布后必须确认引用卡真的挂上了：只看文字会把「发成纯文本」当成功。
  let cardOk = false;
  try {
    await page.goto("https://x.com/" + cfg.handle);
    await new Promise((r) => setTimeout(r, 7000));
    cardOk = await page.evaluate((h) => {
      const arts = [...document.querySelectorAll('article[data-testid="tweet"]')].slice(0, 3);
      const mine = arts.find((a) => !!a.querySelector('[data-testid="card.wrapper"]')) || arts[0];
      if (!mine) return false;
      const hasCard = !!mine.querySelector('[data-testid="card.wrapper"]');
      // 引用视频帖时没有 card.wrapper：靠被引作者的头像容器/视频组件判断
      const embedded = [...mine.querySelectorAll('[data-testid^="UserAvatar-Container-"]')]
        .some((e) => (e.getAttribute("data-testid") || "").includes(h));
      const media = !!mine.querySelector('[data-testid="placementTracking"], [data-testid="videoPlayer"]');
      return (hasCard || (embedded && media)) && ((mine.innerText || "").includes("@" + h) || embedded);
    }, wantHandle);
  } catch (e) {}
  console.log("quote card after publish = " + cardOk);
  console.log("matches after = " + after + (after > 0 && cardOk ? "  POSTED" : "  NOT POSTED"));
}
await task.finish({ keep: "all" });
