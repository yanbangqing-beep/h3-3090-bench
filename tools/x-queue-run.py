#!/usr/bin/env python3
"""按 notes/x-queue/ 里的 slot 发帖。

用法:
  python3 tools/x-queue-run.py            # 列出今天到点该发的
  python3 tools/x-queue-run.py --send     # 真发
  python3 tools/x-queue-run.py --date 2026-12-12 --send
  python3 tools/x-queue-run.py --send --within 90   # 只发最近 90 分钟内到点的

规则:
- 每个 json 必须有 date(YYYY-MM-DD)、slot(HH:MM)、text；send=false 的跳过；
- 只发 date==今天 且 slot<=现在、且 slot 在 --within 分钟窗口内（默认 60）的；
- 发过的记进 notes/x-queue/sent-ledger.json，重复跑不会重复发；
- 单条用 tools/x-post.js；`quote` 字段存在时改用 tools/x-quote.js 走引用转发；
- 权重超限/已存在会自动跳过（脚本自己判断）。
"""
import json, subprocess, sys, datetime, pathlib, tempfile

REPO = pathlib.Path(__file__).resolve().parent.parent
QDIR = REPO / "notes/x-queue"
LEDGER = QDIR / "sent-ledger.json"
POST_JS = REPO / "tools/x-post.js"
QUOTE_JS = REPO / "tools/x-quote.js"
EGO = pathlib.Path.home() / ".local/bin/ego-browser"

def load_ledger():
    if LEDGER.exists():
        return json.loads(LEDGER.read_text())
    return {"sent": []}

def main():
    args = sys.argv[1:]
    send = "--send" in args
    day = None
    if "--date" in args:
        day = args[args.index("--date") + 1]
    within = 60
    if "--within" in args:
        within = int(args[args.index("--within") + 1])
    today = day or datetime.date.today().isoformat()
    real_today = datetime.date.today().isoformat()
    if send and today != real_today and "--force" not in args:
        print(f"refuse: --date {today} 不是今天({real_today})，真要发请加 --force")
        return
    nowdt = datetime.datetime.now()
    now = nowdt.strftime("%H:%M")
    floor = (nowdt - datetime.timedelta(minutes=within)).strftime("%H:%M")
    led = load_ledger()
    done = set(led["sent"])

    due = []
    for f in sorted(QDIR.glob("*.json")):
        if f.name.startswith("sent-") or f.name == "sent-ledger.json":
            continue
        try:
            j = json.loads(f.read_text())
        except Exception as e:
            print("skip bad json", f.name, e); continue
        if not j.get("send", True):
            continue
        d = j.get("date")
        slot = j.get("slot")
        if not d or not slot:
            print("skip (no date/slot)", f.name); continue
        if d != today or slot > now or slot <= floor:
            continue
        key = f"{d} {slot} {f.name}"
        if key in done:
            continue
        due.append((key, f, j))

    print(f"[{today} {now}] due {len(due)}")
    for key, f, j in due:
        w = sum(2 if ord(c) > 0x2000 else 1 for c in j["text"])
        print(f"  {key} weight={w} img={j.get('image')} quote={j.get('quote','')}")
        if not send:
            continue
        if w > 275:
            print("   skip: over limit"); continue
        is_quote = bool(j.get("quote"))
        if is_quote:
            cfg = {"handle": j.get("handle", "xiyou392372"), "text": j["text"], "quote": j["quote"], "send": True, "probe": False, "probeText": False}
            tmp = pathlib.Path("/tmp") / "x-quote.json"
            script = QUOTE_JS
        else:
            cfg = {"handle": j.get("handle", "xiyou392372"), "text": j["text"], "image": j.get("image"), "send": True}
            tmp = pathlib.Path("/tmp") / "x-post.json"
            script = POST_JS
        tmp.write_text(json.dumps(cfg, ensure_ascii=False))
        r = subprocess.run([str(EGO), "nodejs"], stdin=open(script), capture_output=True, text=True, timeout=420)
        out = (r.stdout or "") + (r.stderr or "")
        ok = ("POSTED" in out) and ("NOT POSTED" not in out)
        print("   ", "POSTED" if ok else "FAILED", out.strip().splitlines()[-1][:120] if out.strip() else "")
        if ok:
            led["sent"].append(key)
            LEDGER.write_text(json.dumps(led, ensure_ascii=False, indent=1))
        else:
            why = "duplicate-guard" if "already posted" in out else "error"
            with (QDIR / "blocked.log").open("a") as fh:
                fh.write(f"{today} {now} {key} {why} {out.strip().splitlines()[-1][:100] if out.strip() else ''}\n")
            print("    blocked ->", why)
    print("done")

if __name__ == "__main__":
    main()
