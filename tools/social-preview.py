#!/usr/bin/env python3
"""生成 1280x640 的仓库社交预览图（GitHub social preview 尺寸）。

用法:
  python3 tools/social-preview.py out.png \
      --tag "T E S T E D   O N   O N E   G P U" \
      --line "MiniMax H3 on" --line "a single RTX 3090" \
      --stat "18.0 s|5 s clip, weights hot" \
      --stat "36.0 s|same run, cold" \
      --stat "23.3 GB|peak VRAM of 24" \
      --foot "github.com/yanbangqing-beep/h3-3090-bench"

版式固定：深墨底 #0B0E13（与头像同色）、左 80 上 72 小标签、84 粗标题两行、
橙色短线、三个数字（56 粗）+ 灰色说明（24）、右下角仓库地址。
"""
import argparse
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 640
BG = (11, 14, 19)
FG = (240, 242, 245)
MUTED = (138, 145, 158)
ACCENT = (235, 120, 90)
CJK = "/System/Library/Fonts/Hiragino Sans GB.ttc"


def font(size, bold=False):
    try:
        return ImageFont.truetype(CJK, size, index=1 if bold else 0)
    except Exception:
        return ImageFont.load_default(size=size)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--tag", default="")
    ap.add_argument("--line", action="append", default=[])
    ap.add_argument("--stat", action="append", default=[])
    ap.add_argument("--foot", default="")
    a = ap.parse_args()

    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for y in range(180):
        k = int(10 * (1 - y / 180))
        d.line([(0, y), (W, y)], fill=(BG[0] + k, BG[1] + k, BG[2] + k))

    if a.tag:
        d.text((80, 72), a.tag, font=font(22), fill=MUTED)
    y = 132
    for line in a.line[:2]:
        d.text((80, y), line, font=font(84, True), fill=FG)
        y += 100
    d.rectangle([80, 352, 176, 357], fill=ACCENT)

    x = 80
    for spec in a.stat[:3]:
        value, _, label = spec.partition("|")
        d.text((x, 400), value, font=font(56, True), fill=FG)
        d.text((x, 476), label, font=font(24), fill=MUTED)
        x += 380

    if a.foot:
        d.text((80, 566), a.foot, font=font(24), fill=MUTED)

    img.save(a.out)
    print(a.out, img.size)


if __name__ == "__main__":
    main()
