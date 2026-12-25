import numpy as np, subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
B="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; R="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F=lambda p,s: ImageFont.truetype(p,s)
fYear,fBig,fMid,fSm=F(B,220),F(B,84),F(R,56),F(R,40)
# scenes: (start,end,year,lines,highlight)
S=[(0,4.5,None,["¿Por qué el Q400","ya no se llama","Q400?"],2),
   (4.5,10,"1983",["Primer vuelo","del Dash 8","20 de junio"],1),
   (10,16,"1992",["Boeing vende","De Havilland Canada","a Bombardier"],2),
   (16,23,"1997",["Entregas con supresión","de ruido en cabina.","Q = Quiet"],2),
   (23,28,"1998",["31 de enero:","primer vuelo","del Q400"],2),
   (28,35,"2019",["Longview compra","el programa. Vuelve","De Havilland..."],None),
   (35,40,None,["...y se va la Q:","DASH 8-400","¿Tú cómo lo llamas?"],1)]
DUR=40; YEARS=["1983","1992","1997","1998","2019"]
SKY_T=np.array([14,28,54]); SKY_B=np.array([196,120,70])  # dusk sky top->bottom
grad=np.linspace(0,1,H)[:,None,None]
base=(SKY_T*(1-grad)+SKY_B*grad).astype(np.uint8).repeat(W,axis=1)
def plane(d,cx,cy,s,col):
    # generic high-wing T-tail twin turboprop, side view
    P=lambda pts:[(cx+x*s,cy+y*s) for x,y in pts]
    d.polygon(P([(-3.2,0),(-2.9,-.32),(2.4,-.36),(2.9,-.2),(3.3,0),(2.9,.22),(-2.6,.3),(-3.1,.15)]),fill=col)  # fuselage
    d.polygon(P([(-2.2,-.33),(-2.75,-1.55),(-3.05,-1.55),(-3.0,-.25)]),fill=col)      # fin
    d.polygon(P([(-2.45,-1.55),(-3.35,-1.62),(-3.35,-1.48),(-2.5,-1.45)]),fill=col)   # T-tail
    d.polygon(P([(-.6,-.42),(.7,-.42),(.7,-.3),(-.6,-.3)]),fill=col)               # wing root
    d.ellipse(P([(-.2,-.25),(.9,.12)]),fill=col)                                 # nacelle
    d.ellipse(P([(.95,-.9),(1.05,.75)]),outline=col,width=max(2,int(s*.05)))      # prop disc
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-pix_fmt","yuv420p","-crf","19","build/short1_v1_vector.mp4"],stdin=subprocess.PIPE)
for f in range(DUR*FPS):
    t=f/FPS
    img=Image.fromarray(base); d=ImageDraw.Draw(img)
    # sun + horizon
    d.ellipse((W*0.62-130,1380-130,W*0.62+130,1380+130),fill=(255,190,110))
    d.rectangle((0,1460,W,H),fill=(20,22,36))
    for i in range(0,W,90): d.rectangle(((i+int(t*240))%(W+90)-90,1600,(i+int(t*240))%(W+90)-40,1610),fill=(240,220,150))  # runway lights
    # plane gently flying across
    px=-300+((t*55)%(W+600)); py=1150+18*math.sin(t*1.3)
    plane(d,px,py,62,(12,16,28))
    sc=next(s for s in S if s[0]<=t<s[1]); a=ease((t-sc[0])/0.6); out=ease((sc[1]-t)/0.35)
    k=min(a,out)
    if sc[2]:
        col=tuple(int(c*k+v*(1-k)) for c,v in zip((255,214,90),(40,50,80)))
        d.text((W/2,330+int((1-a)*60)),sc[2],font=fYear,fill=col,anchor="mm")
    for i,ln in enumerate(sc[3]):
        li=ease((t-sc[0]-0.12*i)/0.5)*out
        y=620+i*120+int((1-li)*70)
        hl=(sc[4]==i)
        c=(255,214,90) if hl else (255,255,255)
        c=tuple(int(v*li+40*(1-li)) for v in c)
        fnt=fBig
        d.text((W/2+4,y+4),ln,font=fnt,fill=(0,0,0),anchor="mm")
        d.text((W/2,y),ln,font=fnt,fill=c,anchor="mm")
    # timeline
    x0,x1,yt=120,W-120,1760
    d.line((x0,yt,x1,yt),fill=(120,120,150),width=4)
    for j,yr in enumerate(YEARS):
        x=x0+(x1-x0)*j/(len(YEARS)-1); on=sc[2] is not None and YEARS.index(sc[2])>=j if sc[2] else t>=35
        r=16 if (sc[2]==yr) else 10
        d.ellipse((x-r,yt-r,x+r,yt+r),fill=(255,214,90) if on else (90,90,120))
        d.text((x,yt+50),yr,font=fSm,fill=(230,230,240) if on else (120,120,150),anchor="mm")
    d.text((W/2,120),"DASH 8 · HISTORIA",font=fSm,fill=(230,230,245),anchor="mm")
    p.stdin.write(img.tobytes())
p.stdin.close(); sys.exit(p.wait())
