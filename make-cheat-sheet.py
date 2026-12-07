from PIL import Image, ImageDraw, ImageFont
import pathlib
W,H=1080,1620
BG=(16,18,22);FG=(238,240,245);MUT=(138,145,158);ACC=(92,220,168);WARN=(240,176,96);LINE=(44,49,58);HEAD=(28,32,40)
def f(sz,bold=False):
    for p in ["/System/Library/Fonts/PingFang.ttc","/System/Library/Fonts/Hiragino Sans GB.ttc"]:
        if pathlib.Path(p).exists():
            try: return ImageFont.truetype(p,sz,index=1 if bold and p.endswith("ttc") else 0)
            except Exception: return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
img=Image.new("RGB",(W,H),BG);d=ImageDraw.Draw(img)
d.text((64,64),"单张 3090 上 MiniMax H3 的全部实测",font=f(42,True),fill=FG)
d.text((64,124),"24 GB · ComfyUI 0.46.0 · torch 2.12.1+cu130 · 冷启动口径 · 2026-12-07",font=f(22),fill=MUT)
cols=[64,452,672,860]  # 配置 / 耗时 / 峰值 / 备注
def fit(text,font,maxw):
    if font.getlength(text)<=maxw: return text
    while text and font.getlength(text+"…")>maxw: text=text[:-1]
    return text+"…"
y=206
d.rectangle([48,y-14,W-48,y+40],fill=HEAD)
for x,label in zip(cols,["配置","端到端","峰值显存","备注"]):
    d.text((x,y),label,font=f(24,True),fill=MUT)
y+=54
rows=[
 ("544×960 124f 2 步 稀疏","18.0 s","23.34 G","warm，关掉同段 132.1 s",ACC),
 ("544×960 124f 4 步 稀疏","30.0 s","23.34 G","",ACC),
 ("544×960 124f 2 步 稠密","48.0 s","23.31 G","cold 36.0 s warm 18.0 s",FG),
 ("544×960 124f 4 步 稠密","66.0 s","23.29 G","",FG),
 ("544×960 124f 8 步 稠密","132.1 s","23.31 G","ref2va 基线",FG),
 ("768×1344 124f 2 步","58.0 s","23.19 G","竖屏",FG),
 ("15 s 长镜 2 步","94.1 s","22.17 G","接缝靠重叠帧",FG),
 ("10 s 首帧 2 步","54.9 s","—","I2VA",FG),
 ("1920×1088 124f UltraFrame 2+1","106.6 s","23.30 G","3 步、跳过 5B VAE 解码",WARN),
 ("720×1280 124f 8 步 稠密","313.0 s","23.30 G","1080p 竖屏基线",FG),
]
fc,fs,fm,fn=f(22),f(25,True),f(23),f(18)
for cfg,sec,mem,note,c in rows:
    d.text((cols[0],y),fit(cfg,fc,cols[1]-cols[0]-12),font=fc,fill=FG)
    d.text((cols[1],y),sec,font=fs,fill=c)
    d.text((cols[2],y),mem,font=fm,fill=MUT)
    d.text((cols[3],y),fit(note,fn,W-64-cols[3]),font=fn,fill=MUT)
    y+=58
    d.line([(48,y-16),(W-48,y-16)],fill=LINE,width=1)
y+=18
d.text((64,y),"三条负结果",font=f(28,True),fill=ACC)
for s in ["· --vram-headroom 1 只挪 1% 显存、时间收益为 0；--reserve-vram 8 才降到 17.4 GB（+5.6% 时间）",
          "· CodecOPSD 对单段短参考无收益：6 步 58.3 s vs 标准 8 步 56.9 s（同 seed）",
          "· 重复同图同 seed 秒返回是 node cache，量显存前必须重启进程，否则测的是缓存"]:
    y+=44; d.text((64,y),fit(s,f(20),W-128),font=f(20),fill=FG)
y+=70
d.line([(64,y),(W-64,y)],fill=LINE,width=1)
d.text((64,y+24),"github.com/yanbangqing-beep/h3-3090-bench",font=f(24,True),fill=ACC)
d.text((64,y+60),fit("每个数字对应 raw-results.jsonl 里的 run label，非自测数据在 notes 里标 author",f(19),W-128),font=f(19),fill=MUT)
d.text((64,y+112),"复现：ComfyUI 0.46.0 + piFlow 模型包 + adapter，冷启动跑 raw-results.jsonl 里的 run label",font=f(19),fill=FG)
d.text((64,y+150),"3090 只剩 0.6 GB 余量，任何常驻进程（浏览器、别的 ComfyUI）都会把 1080p 顶到 OOM",font=f(19),fill=WARN)
yb=y+196
d.line([(64,yb),(W-64,yb)],fill=LINE,width=1)
d.text((64,yb+26),"还没测的",font=f(26,True),fill=ACC)
for i,s in enumerate(["· 同 latents 双解码的保真度对照（UltraFrame vs 5B VAE）",
                      "· 稀疏 + UltraFrame 同时开：显存与时间是否各自成立",
                      "· 5090 同配置：等 @fanju_ai 的列填进来"]):
    d.text((64,yb+76+i*42),fit(s,f(20),W-128),font=f(20),fill=FG)
img.save("h3-3090-cheat-sheet.png");print("saved",img.size)
