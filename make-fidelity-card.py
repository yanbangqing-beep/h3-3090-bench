from PIL import Image, ImageDraw, ImageFont
import pathlib
W,H=1080,1350
BG=(16,18,22);FG=(238,240,245);MUT=(140,147,160);ACC=(92,220,168);WARN=(240,176,96);LINE=(44,49,58);HEAD=(28,32,40)
def f(sz,bold=False):
    p="/System/Library/Fonts/Hiragino Sans GB.ttc"
    if pathlib.Path(p).exists(): return ImageFont.truetype(p,sz,index=1 if bold else 0)
    return ImageFont.load_default()
img=Image.new("RGB",(W,H),BG);d=ImageDraw.Draw(img)
d.text((64,60),"零 VAE 解码：快 89 秒，软一档",font=f(44,True),fill=FG)
d.text((64,126),"同一张图、同 seed、同 3 步，只换解码节点 · 1920×1088 · 124 帧 · RTX 3090",font=f(22),fill=MUT)
cols=[64,470,720,900]
y=200
d.rectangle([48,y-14,W-48,y+38],fill=HEAD)
for x,l in zip(cols,["","UltraFrame","5B VAE","差"]):
    d.text((x,y),l,font=f(23,True),fill=MUT)
y+=56
rows=[("端到端耗时","106.6 s","195.6 s","+89.0 s"),
      ("峰值显存","23.3 GB","23.3 GB","0"),
      ("PSNR（对齐）","—","—","26.3 dB"),
      ("高频能量（清晰度）","4.1","7.6","约一半"),
      ("均值亮度","48.4","42.3","+6.1")]
for a,b,c,e in rows:
    d.text((cols[0],y),a,font=f(23),fill=FG)
    d.text((cols[1],y),b,font=f(25,True),fill=WARN)
    d.text((cols[2],y),c,font=f(25,True),fill=ACC)
    d.text((cols[3],y),e,font=f(23,True),fill=MUT)
    y+=62
    d.line([(48,y-18),(W-48,y-18)],fill=LINE,width=1)
y+=26
d.text((64,y),"读数",font=f(28,True),fill=ACC)
lines=["· PSNR 26.2–26.6 dB：不是同一张画面，细节层级已经不同",
       "· 高频能量只有 5B VAE 的约一半 → UltraFrame 输出更平滑",
       "· 显存一点没省：两次峰值都是 23852 MiB（24 G 卡上 int8 UNet 定floor）",
       "· 省下的 89 秒来自跳过 5B 解码，不是来自少占显存"]
for i,s in enumerate(lines):
    d.text((64,y+52+i*42),s,font=f(21),fill=FG)
y+=250
d.line([(64,y),(W-64,y)],fill=LINE,width=1)
d.text((64,y+26),"怎么测的",font=f(26,True),fill=FG)
d.text((64,y+72),"同一工作流，只把 DWDUltraFrameDecode 换成 VAEDecode(vae=minimax_h3_video_vae_fp16)，",font=f(20),fill=MUT)
d.text((64,y+106),"seed/步数/提示词全不动，各抽第 10、60、110 帧算 PSNR 与拉普拉斯方差。",font=f(20),fill=MUT)
d.text((64,y+164),"结论：想省时间可以用，想要 1080p 的细节不该默认开。",font=f(23,True),fill=FG)
yb=y+212
d.line([(64,yb),(W-64,yb)],fill=LINE,width=1)
d.text((64,yb+26),"两条路各自适合谁",font=f(26,True),fill=ACC)
d.text((64,yb+74),"出草稿、试提示词、试运镜 → UltraFrame：106.6 s 一轮，细节软一点不影响判断",font=f(21),fill=FG)
d.text((64,yb+112),"要交片、要 1080p 的小字和纹理 → 5B VAE：多 89 秒，换回一档锐度",font=f(21),fill=FG)
d.text((64,yb+166),"github.com/yanbangqing-beep/h3-3090-bench",font=f(22,True),fill=ACC)
d.text((64,yb+200),"数据：notes/dwd-vs-vae-fidelity.md（含抽帧脚本与三次抽样的原始读数）",font=f(19),fill=MUT)
img.save("dwd-vs-vae-fidelity.png");print("saved",img.size)
