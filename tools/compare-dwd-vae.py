#!/usr/bin/env python3
"""Side-by-side 1080x1350 card: two decodes of the same latents.

  python3 compare-dwd-vae.py OUT.png --left a.png --right b.png \
      --left-label "零-VAE 解码" --right-label "5B VAE 解码" \
      --title "3+1 Cinema：同潜变量，两种解码" \
      --row "PSNR|29.1 dB" --row "高频能量|53%" --row "亮度|+5.5" \
      --foot "1080p 124 帧，seed 1007/1008，帧 10"

Full frame on top, a 100% crop of the same region below so the sharpness
difference is visible rather than described.
"""
import argparse

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
MARGIN = 72
BG = (14, 14, 16)
FG = (240, 240, 242)
MUTED = (150, 152, 158)
ACCENT = (235, 120, 90)
CJK = "/System/Library/Fonts/Hiragino Sans GB.ttc"


def font(size, bold=False):
    try:
        return ImageFont.truetype(CJK, size, index=1 if bold else 0)
    except Exception:
        return ImageFont.load_default(size=size)


def wrap(text, f, maxw):
    out, line = [], ""
    for ch in text:
        if f.getlength(line + ch) > maxw and line:
            out.append(line)
            line = ch
        else:
            line += ch
    if line:
        out.append(line)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--left", required=True)
    ap.add_argument("--right", required=True)
    ap.add_argument("--left-label", default="A")
    ap.add_argument("--right-label", default="B")
    ap.add_argument("--title", default="")
    ap.add_argument("--row", action="append", default=[])
    ap.add_argument("--foot", default="")
    ap.add_argument("--crop", default="0.5,0.42,0.36", help="cx,cy,size as fractions")
    args = ap.parse_args()

    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([MARGIN, MARGIN, MARGIN + 64, MARGIN + 6], fill=ACCENT)

    y = MARGIN + 46
    if args.title:
        f_title = font(46, bold=True)
        for line in wrap(args.title, f_title, W - 2 * MARGIN):
            d.text((MARGIN, y), line, font=f_title, fill=FG)
            y += 60

    left = Image.open(args.left).convert("RGB")
    right = Image.open(args.right).convert("RGB")
    gap = 16
    colw = (W - 2 * MARGIN - gap) // 2
    # full frame row
    y += 12
    fh = int(colw * left.height / left.width)
    for im, x in ((left, MARGIN), (right, MARGIN + colw + gap)):
        img.paste(im.resize((colw, fh), Image.LANCZOS), (x, y))
    f_lab = font(26)
    d.text((MARGIN, y + fh + 10), args.left_label, font=f_lab, fill=MUTED)
    d.text((MARGIN + colw + gap, y + fh + 10), args.right_label, font=f_lab, fill=MUTED)
    y += fh + 56

    # 100% crop row
    cx, cy, cz = [float(v) for v in args.crop.split(",")]
    # true 100%: crop as many source pixels as the column is wide
    side = min(colw, int(min(left.width, left.height) * cz))
    box = (int(left.width * cx - side / 2), int(left.height * cy - side / 2))
    box = (max(0, box[0]), max(0, box[1]))
    box = (box[0], box[1], box[0] + side, box[1] + side)
    ch = int(colw * side / side)
    for im, x in ((left, MARGIN), (right, MARGIN + colw + gap)):
        img.paste(im.crop(box).resize((colw, ch), Image.LANCZOS), (x, y))
    d.text((MARGIN, y + ch + 10), "100% 裁切", font=f_lab, fill=MUTED)
    y += ch + 52

    f_label = font(26)
    f_value = font(38, bold=True)
    for row in args.row[:3]:
        k, v = row.split("|", 1)
        d.text((MARGIN, y + 6), k, font=f_label, fill=MUTED)
        d.text((MARGIN + 200, y), v, font=f_value, fill=FG)
        y += 54

    if args.foot:
        f_foot = font(22)
        for line in wrap(args.foot, f_foot, W - 2 * MARGIN):
            d.text((MARGIN, H - MARGIN - 60), line, font=f_foot, fill=MUTED)
            break

    img.save(args.out, quality=92)
    print(args.out, img.size)


if __name__ == "__main__":
    main()
