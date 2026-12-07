from PIL import Image, ImageDraw, ImageFont
import pathlib
BG=(16,18,22);FG=(238,240,245);MUT=(140,147,160);ACC=(92,220,168);WARN=(240,176,96);LINE=(44,49,58);HEAD=(28,32,40)
FP="/System/Library/Fonts/Hiragino Sans GB.ttc"
def f(sz,bold=False):
    if pathlib.Path(FP).exists(): return ImageFont.truetype(FP,sz,index=1 if bold else 0)
    return ImageFont.load_default()
W=1080
rows=[("544×960 124f 2 步 稀疏","18.0 s","23.34 G","warm；关掉同段 132.1 s",ACC),
      ("544×960 124f 4 步 稀疏","30.0 s","23.34 G","",ACC),
      ("544×960 124f 2 步 稠密","48.0 s","23.31 G","cold 36.0 s / warm 18.0 s",FG),
      ("544×960 124f 4 步 稠密","66.0 s","23.29 G","",FG),
      ("544×960 124f 8 步 稠密","132.1 s","23.31 G","ref2va 基线",FG),
      ("768×1344 124f 2 步","58.0 s","23.19 G","竖屏",FG),
      ("15 s 长镜 2 步","94.1 s","22.17 G","接缝靠重叠帧",FG),
      ("10 s 首帧 2 步","54.9 s","—","I2VA",FG),
      ("1920×1088 UltraFrame 2+1","106.6 s","23.30 G","3 步，跳过 5B 解码",WARN),
      ("1920×1088 UltraFrame + Spark","102.1 s","23.29 G","稀疏只省 4%",WARN),
      ("1920×1088 5B VAE 解码","195.6 s","23.29 G","同一张图，锐一档",MUT),
      ("720×1280 124f 8 步 稠密","313.0 s","23.30 G","1080p 竖屏基线",FG)]
H=206+len(rows)*56+430+180
img=Image.new("RGB",(W,H),BG);d=ImageDraw.Draw(img)
cols=[64,438,652,838]
def fit(t,fo,mw):
    if fo.getlength(t)<=mw: return t
    while t and fo.getlength(t+"…")>mw: t=t[:-1]
    return t+"…"
d.text((64,60),"单张 3090 上 MiniMax H3 的全部实测",font=f(42,True),fill=FG)
d.text((64,120),"24 GB · ComfyUI 0.46.0 · torch 2.12.1+cu130 · 冷启动口径 · 2026-12-07",font=f(21),fill=MUT)
y=186
d.rectangle([48,y-12,W-48,y+38],fill=HEAD)
for x,l in zip(cols,["配置","端到端","峰值显存","备注"]): d.text((x,y),l,font=f(23,True),fill=MUT)
y+=54
fc,fs,fm,fn=f(21),f(24,True),f(22),f(18)
for cfg,sec,mem,note,c in rows:
    d.text((cols[0],y),fit(cfg,fc,cols[1]-cols[0]-12),font=fc,fill=FG)
    d.text((cols[1],y),sec,font=fs,fill=c)
    d.text((cols[2],y),mem,font=fm,fill=MUT)
    d.text((cols[3],y),fit(note,fn,W-64-cols[3]),font=fn,fill=MUT)
    y+=56; d.line([(48,y-16),(W-48,y-16)],fill=LINE,width=1)
y+=22
d.text((64,y),"三条负结果",font=f(27,True),fill=ACC); y+=48
for s in ["· --vram-headroom 1 只挪 1% 显存、时间收益为 0；--reserve-vram 8 才降到 17.4 GB（+5.6% 时间）",
          "· CodecOPSD 对单段短参考无收益：6 步 58.3 s vs 标准 8 步 56.9 s（同 seed）",
          "· 稀疏注意力叠 UltraFrame 只省 4%（102.1 vs 106.6 s），显存不动——稀疏省 FLOPs，不省权重"]:
    d.text((64,y),fit(s,f(20),W-128),font=f(20),fill=FG); y+=44
y+=26
d.line([(64,y),(W-64,y)],fill=LINE,width=1); y+=26
d.text((64,y),"已回答的疑问",font=f(27,True),fill=FG); y+=48
d.text((64,y),"· 零 VAE 保真度：同 latents 双解码 PSNR 26.3 dB、高频能量只有 5B VAE 的一半",font=f(20),fill=WARN); y+=40
d.text((64,y),"  → 出草稿用它，交片换回 5B 解码，多 89 秒",font=f(20),fill=MUT); y+=52
d.text((64,y),"还没测：5090 同配置那一列（等 @fanju_ai）",font=f(20),fill=MUT); y+=44
d.line([(64,y),(W-64,y)],fill=LINE,width=1); y+=26
d.text((64,y),"github.com/yanbangqing-beep/h3-3090-bench",font=f(23,True),fill=ACC)
d.text((64,y+38),"每个数字对应 raw-results.jsonl 的 run label；非自测数据在 notes 里标 author",font=f(18),fill=MUT)
img=img.crop((0,0,W,min(H,y+96)))
img.save("h3-3090-cheat-sheet-v2.png");print("saved",img.size)
