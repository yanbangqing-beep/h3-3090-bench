#!/usr/bin/env python3
"""发帖前体检：文件、权重、日期、slot 唯一、素材存在与类型、引用目标可访问。"""
import json, pathlib, sys, urllib.request
Q = pathlib.Path(__file__).resolve().parent.parent / "notes/x-queue"
ok = True
rows = []
slots = {}
for f in sorted(Q.glob("[0-9]*.json")):
    j = json.loads(f.read_text())
    if not j.get("send", True):
        continue
    t = j.get("text", "")
    w = sum(2 if ord(c) > 0x2000 else 1 for c in t)
    date, slot = j.get("date"), j.get("slot")
    key = (date, slot)
    if key in slots:
        print(f"DUPE slot {date} {slot}: {f.name} / {slots[key]}"); ok = False
    slots[key] = f.name
    img = j.get("image")
    media = "none"
    if img:
        p = pathlib.Path(img)
        if not p.exists():
            print(f"MISSING media {f.name}: {img}"); ok = False
            media = "missing"
        else:
            media = "video" if p.suffix.lower() in (".mp4", ".mov", ".webm") else "image"
            if media == "video" and p.stat().st_size > 500 * 1024 * 1024:
                print(f"BIG video {f.name}: {p.stat().st_size}"); ok = False
    quote = j.get("quote")
    if quote:
        try:
            req = urllib.request.Request(quote, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                code = r.status
        except Exception as e:
            code = getattr(e, "code", 0)
        if code == 404:
            print(f"DEAD quote target {f.name}: {quote}"); ok = False
            media = media if media != "none" else "quote-gone"
        elif not (200 <= code < 400):
            print(f"WARN quote target {f.name}: {quote} -> {code}")
    flag = []
    if w > 275: flag.append(f"WEIGHT {w}"); ok = False
    if not date or len(date) != 10: flag.append("DATE"); ok = False
    if not slot or ":" not in str(slot): flag.append("SLOT"); ok = False
    rows.append((date, slot, f.name, w, media, ",".join(flag) or "-"))
for r in sorted(rows):
    print(f"{r[0]} {r[1]}  {r[2]:<28} w={r[3]:<3} {r[4]:<5} {r[5]}")
# 顺手刷新 INDEX.md，保证索引与文件一致
_all = []
for f in sorted(Q.glob("[0-9]*.json")):
    j = json.loads(f.read_text())
    _all.append((j.get("date", ""), str(j.get("slot", "")), f.name,
                 "发" if j.get("send", True) else "暂缓",
                 j.get("text", "").replace("\n", " ")[:28]))
_all.sort()
L = ["# X 队列索引", "", f"共 {len(_all)} 条，启用 {sum(1 for r in _all if r[3] == '发')} 条", "",
     "| 日期 | slot | 文件 | 状态 | 开头 |", "|---|---|---|---|---|"]
L += [f"| {d} | {s} | `{f}` | {st} | {t} |" for d, s, f, st, t in _all]
(Q / "INDEX.md").write_text("\n".join(L) + "\n")
print("PREFLIGHT", "OK" if ok else "FAIL", f"({len(rows)} enabled, index refreshed)")
sys.exit(0 if ok else 1)
