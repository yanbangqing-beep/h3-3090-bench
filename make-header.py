#!/usr/bin/env python3
"""主页头图 1500x500：单卡 3090 跑 MiniMax H3 的三行关键数字。
版式：左侧留 120，避开左下角头像区（底部 130px 不放字）。"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1500, 500
BG = (14, 14, 16)
FG = (242, 242, 244)
MUTED = (150, 152, 158)
ACCENT = (235, 120, 90)
CJK = "/System/Library/Fonts/Hiragino Sans GB.ttc"


def font(size, bold=False):
    try:
        return ImageFont.truetype(CJK, size, index=1 if bold else 0)
    except Exception:
        return ImageFont.load_default(size=size)


img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

# 顶部一条细强调线，压住深色背景的沉闷
d.rectangle([0, 0, W, 6], fill=ACCENT)

d.text((120, 96), "单卡 3090 跑 MiniMax H3", font=font(66, True), fill=FG)
d.text((120, 190), "每晚一条实测 · 正结果和负结果都发", font=font(34), fill=MUTED)

rows = [
    ("5 秒片 2 步", "18–36 秒"),
    ("15 秒片 2 步", "94 秒"),
    ("时间码可用间隔", "≥ 2 秒"),
]
x = 120
for i, (label, val) in enumerate(rows):
    d.text((x, 300), label, font=font(26), fill=MUTED)
    d.text((x, 336), val, font=font(44, True), fill=FG)
    if i < 2:
        d.line([x, 300, x, 392], fill=(58, 58, 64), width=2)
    x += 400

d.text((120, 430), "数据与工作流：github.com/yanbangqing-beep/h3-3090-bench", font=font(22), fill=MUTED)
img.save("output/x-cards/profile-header.png")
print("saved output/x-cards/profile-header.png", img.size)
