from PIL import Image, ImageDraw, ImageFont
import pathlib
W,H=1080,1350
BG=(18,20,24);FG=(240,240,244);MUT=(140,146,158);ACC=(88,214,160);WARN=(232,176,92);LINE=(44,48,56)
def font(sz,bold=False):
    for p in ["/System/Library/Fonts/PingFang.ttc","/System/Library/Fonts/Hiragino Sans GB.ttc","/Library/Fonts/Arial Unicode.ttf"]:
        if pathlib.Path(p).exists():
            try: return ImageFont.truetype(p,sz,index=1 if bold and p.endswith(".ttc") else 0)
            except Exception: return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
img=Image.new("RGB",(W,H),BG);d=ImageDraw.Draw(img)
d.text((72,64),"An H3 prompt is three blocks,",font=font(46,True),fill=FG)
d.text((72,120),"not one paragraph",font=font(46,True),fill=FG)
d.text((72,192),"Order matters. Missing blocks do not error - they render worse.",font=font(23),fill=MUT)
blocks=[("1  integrated_multimodal_description",
         "[Shot 1] who + wardrobe + action + camera + light + style",
         "\"A woman in a beige trench coat walks toward camera on a rain-soaked street at night; tracking-back, eye level, 35mm; neon reflections on wet asphalt.\"",ACC),
        ("2  overall_soundscape",
         "ambience and foley only - what the scene sounds like",
         "\"Steady rain, distant traffic, footsteps on wet pavement.\"  No mood words.",ACC),
        ("3  non_diegetic_music",
         "None, or one instrument with a tempo",
         "\"None.\"  - safest default; H3 mixes all three fields into one track.",WARN)]
y=262
for name,line,ex,col in blocks:
    d.text((72,y),name,font=font(29,True),fill=col);y+=50
    d.text((72,y),line,font=font(24),fill=MUT);y+=40
    # wrap example
    words=ex.split(' ');cur="";wl=[]
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=font(22))>W-180: wl.append(cur);cur=w
        else: cur=t
    wl.append(cur)
    for l in wl:
        d.text((72,y),l,font=font(22),fill=FG);y+=34
    y+=34
d.line([(72,y),(W-72,y)],fill=LINE,width=2);y+=36
d.text((72,y),"Rules that survive contact with a render",font=font(32,True),fill=FG);y+=54
rules=["Shot 1 takes no timestamp. Later shots do.",
       "Quote any line that must be spoken verbatim.",
       "Length is nearly free: 1466 chars cost +2.1 s.",
       "A missing soundscape re-render costs 18-36 s."]
for r in rules:
    d.text((72,y),"-",font=font(24,True),fill=ACC)
    d.text((100,y),r,font=font(24),fill=MUT);y+=40
y+=24
d.text((72,y),"3090 measured: 544x960 5 s = 18.0 s warm / 36.0 s cold",font=font(21),fill=MUT)
d.text((72,y+30),"Full skeleton + example: github.com/yanbangqing-beep/h3-3090-bench",font=font(21),fill=MUT)
img.save("post-prompt-template.png");print("saved",img.size)
