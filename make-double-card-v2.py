from PIL import Image, ImageDraw, ImageFont
import pathlib
W,H=1080,1350
BG=(18,20,24);FG=(240,240,244);MUT=(140,146,158);ACC=(88,214,160);PEND=(92,98,112);LINE=(44,48,56)
def font(sz,bold=False):
    for p in ["/System/Library/Fonts/PingFang.ttc","/System/Library/Fonts/Hiragino Sans GB.ttc"]:
        if pathlib.Path(p).exists():
            try: return ImageFont.truetype(p,sz,index=1 if bold and p.endswith(".ttc") else 0)
            except Exception: return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
img=Image.new("RGB",(W,H),BG);d=ImageDraw.Draw(img)
d.text((72,96),"同一段 5 秒视频，两张卡各要多少秒",font=font(44,True),fill=FG)
d.text((72,164),"FL2VA · 544×960 · 124 帧 · seed 42 · 权重/适配器/提示词完全冻结",font=font(23),fill=MUT)
d.text((72,200),"每一行都是冷启动，耗时与峰值显存并排",font=font(23),fill=MUT)

cols=[("档位",72),("3090 · 24 G",430),("峰值",620),("5090 · 32 G",800),("峰值",980)]
y=292; rh=132
for name,x in cols:
    d.text((x,y),name,font=font(24,True),fill=ACC if "3090" in name else MUT)
d.line([(72,y+44),(W-72,y+44)],fill=LINE,width=2)
rows=[("2 步 · 稠密","48.0 s","23.31 G",ACC),
      ("2 步 · 稀疏","18.0 s","23.34 G",ACC),
      ("4 步 · 稠密","66.0 s","23.29 G",ACC),
      ("4 步 · 稀疏","30.0 s","23.34 G",ACC)]
for name,t,pk,c in rows:
    yy=y+62
    d.text((72,yy+6),name,font=font(30),fill=FG)
    d.text((430,yy),t,font=font(34,True),fill=c)
    d.text((620,yy+6),pk,font=font(28),fill=MUT)
    d.text((800,yy+6),"—",font=font(28),fill=PEND)
    d.text((980,yy+6),"—",font=font(28),fill=PEND)
    y+=rh
    d.line([(72,y+26),(W-72,y+26)],fill=LINE,width=1)
by=y+70
d.text((72,by),"峰值 23.3 G 对 24 G 上限：只剩 0.6 G 余量，",font=font(26,True),fill=FG)
d.text((72,by+40),"所以这两档都必须冷启动测，热跑复用缓存会少算一半时间。",font=font(26,True),fill=FG)
d.text((72,by+112),"稀疏 = SparkAttention SM86 · topk_ratio 0.2 · 仅视频侧 · 同参数只切开关",font=font(22),fill=MUT)
d.text((72,by+150),"环境 ComfyUI 0.46.0 · comfy-aimdo 0.6.0 · torch 2.12.1+cu130 · Py 3.12",font=font(22),fill=MUT)
d.text((72,by+206),"5090 列留空：等同一份权重与参数在 32 G 上跑完再填。",font=font(24),fill=ACC)
img.save("double-card-v2.png");print("saved",img.size)
