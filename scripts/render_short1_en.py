from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import numpy as np, subprocess, glob, math
W,H,FPS,DUR=1080,1920,30,41
IMG="assets/q400/photos/"; I="/usr/share/fonts/opentype/inter/"
fK=ImageFont.truetype(I+"Inter-SemiBold.otf",34); fY=ImageFont.truetype(I+"InterDisplay-Black.otf",250)
fT=ImageFont.truetype(I+"InterDisplay-Bold.otf",78); fH=ImageFont.truetype(I+"InterDisplay-Black.otf",84)
fS=ImageFont.truetype(I+"Inter-Medium.otf",40)
AMB=(255,196,61); YEARS=["1983","1992","1997","1998","2019"]
yy,xx=np.mgrid[0:H,0:W]
r=np.sqrt(((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.7))**2)
VIG=np.clip(1.15-0.45*r,0.55,1)[...,None]
G=(1-0.82*np.clip((yy-H*0.52)/(H*0.48),0,1)[...,None])*(1-0.55*np.clip(1-yy/(H*0.16),0,1)[...,None])
MASK=(VIG*G).astype(np.float32)
rng=np.random.default_rng(1); GRAIN=[rng.normal(0,4,(H,W,1)).astype(np.float32) for _ in range(6)]
def grade(im):
    im=ImageEnhance.Contrast(im).enhance(1.12); im=ImageEnhance.Color(im).enhance(0.9)
    a=np.asarray(im).astype(np.float32); l=a.mean(2,keepdims=True)/255
    return Image.fromarray(np.clip(a+(1-l)*np.array([-6,2,10])+l*np.array([8,3,-6]),0,255).astype(np.uint8))
def cover(src,cx_frac=0.5,cy_frac=0.5,scale=1.12):
    # crop 9:16 region, return graded image at scale*W x scale*H for ken burns
    sw,sh=src.size; tw,th=int(W*scale),int(H*scale)
    k=max(tw/sw,th/sh); im=src.resize((int(sw*k)+1,int(sh*k)+1),Image.LANCZOS)
    x=int((im.width-tw)*cx_frac); y=int((im.height-th)*cy_frac)
    return grade(im.crop((x,y,x+tw,y+th)))
def fit(src,y_center=760,scale=1.12):
    # blurred cover background + full image foreground
    bg=cover(src,0.5,0.5,scale).filter(ImageFilter.GaussianBlur(40))
    bg=ImageEnhance.Brightness(bg).enhance(0.55)
    fw=int(W*scale*0.96); fh=int(src.height*fw/src.width)
    fg=grade(src.resize((fw,fh),Image.LANCZOS))
    bg.paste(fg,((bg.width-fw)//2,int(y_center*scale)-fh//2)); return bg
def kb(base,p,zoom=(1.0,1.08)):
    z=zoom[0]+(zoom[1]-zoom[0])*p; bw,bh=base.size
    cw,ch=int(bw/z/1.12*1.0),int(bh/z/1.12*1.0)
    x=(bw-cw)//2; y=(bh-ch)//2
    return base.crop((x,y,x+cw,y+ch)).resize((W,H),Image.BILINEAR)
s3=Image.open(IMG+"3.jpg").convert("RGB").crop((35,25,1868,580))
src={k:Image.open(IMG+f"{k}.jpg").convert("RGB") for k in (1,2,4,5)}
VF=sorted(glob.glob("build/vf/*.png"))
# scenes: start,end,base,year,lines,highlight
S=[(0,4.05,cover(src[5],0.5,0.35),None,["Why isn't the","Q400 called","Q400 anymore?"],2,[0.15,0.3,0.45]),
   (4.05,9.25,fit(s3,700),"1983",["Dash 8","first flight.","June 20."],None),
   (9.25,14.1,fit(src[1],720),"1992",["Boeing sells","de Havilland Canada","to Bombardier."],None),
   (14.1,20.9,cover(src[2],0.45,0.4),"1997",["Deliveries with cabin","noise suppression.","Q = Quiet."],2,[0.3,0.45,4.6]),
   (20.9,26.55,cover(src[4],0.62,0.0),"1998",["January 31.","Q400","first flight."],None),
   (26.55,32.05,"video","2019",["Longview buys","the program.","de Havilland is back."],None),
   (32.05,41,cover(src[5],0.5,0.35),None,["...and the Q is gone.","DASH 8-400","What do you call it?"],1,[0.2,2.1,4.8])]
def ease(x): x=max(0.0,min(1.0,x)); return 1-(1-x)**3
def scene_frame(sc,t):
    p=(t-sc[0])/(sc[1]-sc[0])
    if sc[2]=="video":
        i=min(int((t-sc[0])*FPS),len(VF)-1)
        return kb(cover(Image.open(VF[i]).convert("RGB"),0.5,0.5),p,(1.0,1.04))
    return kb(sc[2],p)
def spaced(d,xy,txt,font,fill,sp=8):
    x,y=xy
    for ch in txt: d.text((x,y),ch,font=font,fill=fill); x+=d.textlength(ch,font=font)+sp
XF=0.4
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","slow","-pix_fmt","yuv420p","-crf","18","build/video_en.mp4"],stdin=subprocess.PIPE)
for f in range(DUR*FPS):
    t=f/FPS; k=next(i for i,s in enumerate(S) if s[0]<=t<s[1]); sc=S[k]
    img=scene_frame(sc,t)
    if k>0 and t-sc[0]<XF:   # crossfade from previous scene
        img=Image.blend(scene_frame(S[k-1],t),img,(t-sc[0])/XF)
    a=np.asarray(img).astype(np.float32)*MASK+GRAIN[f%6]
    img=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); d=ImageDraw.Draw(img)
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    spaced(d,(72,96),"DASH 8-400  ·  HISTORY",fK,(235,238,245)); d.rectangle((72,150,152,155),fill=AMB)
    out=ease((sc[1]-t)/0.3) if k<len(S)-1 else 1
    if sc[3]:
        e=ease((t-sc[0]-0.15)/0.6)*out
        od.text((66,1150+int((1-e)*50)),sc[3],font=fY,fill=AMB+(int(255*e),))
    hook=sc[3] is None
    for i,ln in enumerate(sc[4]):
        dl=sc[6][i] if len(sc)>6 else 0.3+0.15*i
        e=ease((t-sc[0]-dl)/0.5)*out
        fnt=fH if hook else fT; y=(1300 if hook else 1445)+i*(104 if hook else 96)+int((1-e)*40)
        col=AMB if sc[5]==i else (255,255,255)
        if e>0.01: od.text((72,y),ln,font=fnt,fill=col+(int(255*e),))
    x0,x1,yt=72,W-72,1800; cur=YEARS.index(sc[3]) if sc[3] else (4 if k==len(S)-1 else -1)
    d.line((x0,yt,x1,yt),fill=(170,175,190),width=2)
    for j,yr in enumerate(YEARS):
        x=x0+(x1-x0)*j/4; on=j<=cur; rr=11 if j==cur and sc[3] else 6
        d.ellipse((x-rr,yt-rr,x+rr,yt+rr),fill=AMB if on else (110,115,130))
        d.text((x,yt+44),yr,font=fS,fill=(255,255,255) if (j==cur and sc[3]) else (150,155,170),anchor="mm")
    img=Image.alpha_composite(img.convert("RGBA"),ov).convert("RGB")
    p.stdin.write(img.tobytes())
p.stdin.close(); assert p.wait()==0
