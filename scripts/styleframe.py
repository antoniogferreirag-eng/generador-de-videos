from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import numpy as np
W,H=1080,1920
src=Image.open("assets/q400/photos/4.jpg").convert("RGB")
# vertical 9:16 crop centred on nose/left prop
h=src.height; w=int(h*9/16); cx=760
img=src.crop((cx-w//2,0,cx+w//2,h)).resize((W,H),Image.LANCZOS)
img=ImageEnhance.Contrast(img).enhance(1.12); img=ImageEnhance.Color(img).enhance(0.9)
a=np.asarray(img).astype(np.float32)
# cool shadows / warm highlights grade
lum=a.mean(2,keepdims=True)/255
a=a+(1-lum)*np.array([-6,2,10])+lum*np.array([8,3,-6])
# vignette + bottom/top gradients for text
yy,xx=np.mgrid[0:H,0:W]; r=np.sqrt(((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.7))**2)
a*=np.clip(1.15-0.45*r,0.55,1)[...,None]
g=np.clip((yy-H*0.52)/(H*0.48),0,1)[...,None]; a=a*(1-0.82*g)
t=np.clip(1-yy/(H*0.16),0,1)[...,None]; a=a*(1-0.55*t)
a+=np.random.default_rng(1).normal(0,4,a.shape)   # film grain
img=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
d=ImageDraw.Draw(img)
I="/usr/share/fonts/opentype/inter/"
fK=ImageFont.truetype(I+"Inter-SemiBold.otf",34); fY=ImageFont.truetype(I+"InterDisplay-Black.otf",250)
fT=ImageFont.truetype(I+"InterDisplay-Bold.otf",78); fS=ImageFont.truetype(I+"Inter-Medium.otf",40)
AMB=(255,196,61)
def spaced(xy,txt,font,fill,sp=8):
    x,y=xy
    for ch in txt: d.text((x,y),ch,font=font,fill=fill); x+=d.textlength(ch,font=font)+sp
spaced((72,96),"DASH 8-400  ·  HISTORIA",fK,(235,238,245))
d.rectangle((72,150,152,155),fill=AMB)
d.text((66,1150),"1998",font=fY,fill=AMB)
for i,ln in enumerate(["31 de enero.","Primer vuelo","del Q400."]):
    d.text((72,1445+i*96),ln,font=fT,fill=(255,255,255))
# timeline
x0,x1,yt=72,W-72,1800; yrs=["1983","1992","1997","1998","2019"]
d.line((x0,yt,x1,yt),fill=(255,255,255,90),width=2)
for j,yr in enumerate(yrs):
    x=x0+(x1-x0)*j/4; on=j<=3; cur=j==3
    rr=11 if cur else 6
    d.ellipse((x-rr,yt-rr,x+rr,yt+rr),fill=AMB if on else (110,115,130))
    d.text((x,yt+44),yr,font=fS,fill=(255,255,255) if cur else (150,155,170),anchor="mm")
img.save("build/styleframe.png"); img.resize((540,960),Image.LANCZOS).save("build/styleframe_small.png")
