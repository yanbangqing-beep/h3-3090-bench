// 用真实鼠标事件点置顶/取消置顶；每步打印菜单与弹窗内容，便于定位失败点。
// /tmp/x-pin.json：{"tweet":"...","action":"pin"|"unpin"}
const fs = await import("node:fs/promises");
const cfg = JSON.parse(await fs.readFile("/tmp/x-pin.json", "utf8"));
const task = await taskSpace("x pin2 " + new Date().toISOString().slice(11, 19).replace(/:/g, ""));
const page = task.page("p1");

async function realClick(selector, containsText) {
  const box = await page.evaluate(({ sel, want }) => {
    const els = [...document.querySelectorAll(sel)];
    const el = want ? els.find((e) => (e.innerText || "").trim().toLowerCase().includes(want)) : els[0];
    if (!el) return null;
    const r = el.getBoundingClientRect();
    return { x: r.x + r.width / 2, y: r.y + r.height / 2, text: (el.innerText || "").trim().slice(0, 40) };
  }, { sel: selector, want: containsText });
  if (!box) return { ok: false, text: "not found: " + selector + " / " + containsText };
  await page.cdp("Input.dispatchMouseEvent", { type: "mousePressed", x: box.x, y: box.y, button: "left", clickCount: 1 });
  await page.cdp("Input.dispatchMouseEvent", { type: "mouseReleased", x: box.x, y: box.y, button: "left", clickCount: 1 });
  return { ok: true, text: box.text };
}

await page.goto(cfg.tweet);
try { await page.waitForSelector('[data-testid="caret"]', { timeout: 25000 }); } catch (e) {}
await new Promise((r) => setTimeout(r, 2500));

console.log("caret " + JSON.stringify(await realClick('[data-testid="caret"]')));
await new Promise((r) => setTimeout(r, 1800));
const items = await page.evaluate(() => [...document.querySelectorAll('[role="menuitem"]')].map((e) => (e.innerText || "").trim()).filter(Boolean));
console.log("menu " + JSON.stringify(items));
const want = cfg.action === "unpin" ? "unpin" : "pin to your profile";
console.log("pick " + JSON.stringify(await realClick('[role="menuitem"]', want)));
await new Promise((r) => setTimeout(r, 2000));
const dlg = await page.evaluate(() => {
  const d = document.querySelector('div[role="dialog"]');
  return d ? { text: (d.innerText || "").replace(/\s+/g, " ").slice(0, 120), buttons: [...d.querySelectorAll('button')].map((b) => (b.innerText || "").trim()).filter(Boolean) } : null;
});
console.log("dialog " + JSON.stringify(dlg));
if (dlg && dlg.buttons.length) {
  const yes = cfg.action === "unpin" ? /^(unpin|取消置顶)$/i : /^(pin|置顶)$/i;
  const label = dlg.buttons.find((b) => yes.test(b)) || dlg.buttons[dlg.buttons.length - 1];
  console.log("confirm " + JSON.stringify(await realClick('div[role="dialog"] button', label.toLowerCase())));
  await new Promise((r) => setTimeout(r, 3000));
}
const toast = await page.evaluate(() => [...document.querySelectorAll('[data-testid="toast"]')].map((t) => (t.innerText || "").trim()).join(" / "));
console.log("toast " + JSON.stringify(toast));
await task.finish({ keep: "all" });
