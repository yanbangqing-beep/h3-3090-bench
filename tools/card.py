#!/usr/bin/env python3
"""统一的 3090 实测卡片生成器。

用法:
  python3 card.py out.png --title "标题" --sub "副标题" \
      --row "Steps|12" --row "Frames|48" --row "Time|38.4s" --row "Peak|21.3GB" \
      --foot "脚注一行"

版式固定: 1080x1350 (4:5)，左边距 72，标题 58 粗体，行标签 30 灰，行值 46 白，
行间距 92，脚注 26 灰。只允许 2-4 行数据。字体用系统的 Hiragino Sans GB（中文）
与 HelveticaNeue（数字/英文）。
"""
import argparse
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
MARGIN = 72
BG = (14, 14, 16)
FG = (240, 240, 242)
MUTED = (150, 152, 158)
ACCENT = (235, 120, 90)

# 中文字形统一用 Hiragino Sans GB，数字也走它，避免中英混排时字重不一致。
CJK = "/System/Library/Fonts/Hiragino Sans GB.ttc"


def font(size, bold=False):
    try:
        return ImageFont.truetype(CJK, size, index=1 if bold else 0)
    except Exception:
        return ImageFont.load_default(size=size)


def draw_text(d, xy, text, f, fill):
    d.text(xy, text, font=f, fill=fill)


def build(out, title, sub, rows, foot):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    y = MARGIN + 40
    # 顶部细线，代替大色块
    d.rectangle([MARGIN, MARGIN, MARGIN + 64, MARGIN + 6], fill=ACCENT)

    y += 60
    f_title = font(58, bold=True)
    for line in wrap(title, f_title, W - 2 * MARGIN):
        draw_text(d, (MARGIN, y), line, f_title, FG)
        y += 74

    if sub:
        y += 8
        f_sub = font(32)
        for line in wrap(sub, f_sub, W - 2 * MARGIN):
            draw_text(d, (MARGIN, y), line, f_sub, MUTED)
            y += 46

    y += 56
    f_label = font(30)
    f_value = font(48, bold=True)
    for label, value in rows:
        draw_text(d, (MARGIN, y + 14), label, f_label, MUTED)
        vw = d.textlength(value, font=f_value)
        draw_text(d, (W - MARGIN - vw, y), value, f_value, FG)
        y += 92
        d.rectangle([MARGIN, y - 24, W - MARGIN, y - 23], fill=(38, 38, 42))

    if foot:
        f_foot = font(26)
        fy = H - MARGIN - 40 * len(wrap(foot, f_foot, W - 2 * MARGIN))
        for line in wrap(foot, f_foot, W - 2 * MARGIN):
            draw_text(d, (MARGIN, fy), line, f_foot, MUTED)
            fy += 40

    img.save(out, quality=94)
    return Image.open(out).size


def build_timeline(out, title, sub, beats, foot):
    """时间轴版式: 每行一个时间码 + 一句动作，最多 6 段。

    沿用同一套颜色与字体: 时间码用强调色，动作白字，段间距按可用高度均分。
    """
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    y = MARGIN + 40
    d.rectangle([MARGIN, MARGIN, MARGIN + 64, MARGIN + 6], fill=ACCENT)

    y += 60
    f_title = font(58, bold=True)
    for line in wrap(title, f_title, W - 2 * MARGIN):
        draw_text(d, (MARGIN, y), line, f_title, FG)
        y += 74

    if sub:
        y += 8
        f_sub = font(32)
        for line in wrap(sub, f_sub, W - 2 * MARGIN):
            draw_text(d, (MARGIN, y), line, f_sub, MUTED)
            y += 46

    f_time = font(34, bold=True)
    f_beat = font(36)
    f_foot = font(26)
    foot_lines = wrap(foot, f_foot, W - 2 * MARGIN) if foot else []
    foot_h = 40 * len(foot_lines) + (16 if foot_lines else 0)
    top = y + 48
    avail = H - MARGIN - foot_h - top
    gap = max(26, min(56, avail // max(1, len(beats))))
    for tcode, action in beats:
        draw_text(d, (MARGIN, y), tcode, f_time, ACCENT)
        ty = y + 44
        for line in wrap(action, f_beat, W - 2 * MARGIN):
            draw_text(d, (MARGIN, ty), line, f_beat, FG)
            ty += 50
        y = max(ty, y + gap) + gap
        d.rectangle([MARGIN, y - gap + 8, MARGIN + 28, y - gap + 10], fill=(38, 38, 42))

    if foot:
        fy = H - MARGIN - 40 * len(foot_lines)
        for line in foot_lines:
            draw_text(d, (MARGIN, fy), line, f_foot, MUTED)
            fy += 40

    img.save(out, quality=94)
    return Image.open(out).size


def wrap(text, f, max_w):
    """按像素宽度折行，中英混排都能处理。"""
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur)
            cur = ""
            continue
        if probe.textlength(cur + ch, font=f) > max_w:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--title", required=True)
    ap.add_argument("--sub", default="")
    ap.add_argument("--row", action="append", default=[])
    ap.add_argument("--beat", action="append", default=[])
    ap.add_argument("--foot", default="")
    a = ap.parse_args()
    rows = [tuple(r.split("|", 1)) for r in a.row]
    if a.beat:
        beats = [tuple(b.split("|", 1)) for b in a.beat]
        if not 2 <= len(beats) <= 6:
            raise SystemExit("时间轴需要 2-6 段")
        print(build_timeline(a.out, a.title, a.sub, beats, a.foot))
        return
    if not 2 <= len(rows) <= 4:
        raise SystemExit("需要 2-4 行数据")
    print(build(a.out, a.title, a.sub, rows, a.foot))


if __name__ == "__main__":
    main()
