import numpy as np, subprocess, math
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,SEC=1080,1920,30,6
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",96)
small=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",48)
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-pix_fmt","yuv420p","-crf","20","build/demo_coste_cero.mp4"],stdin=subprocess.PIPE)
yy,xx=np.mgrid[0:H,0:W]
for f in range(FPS*SEC):
    t=f/FPS
    # animated gradient background
    r=(40+30*np.sin(yy/300+t)).astype(np.uint8); g=(20+20*np.sin(xx/250-t*0.7)).astype(np.uint8); b=(90+60*np.sin((xx+yy)/500+t*0.5)).astype(np.uint8)
    img=Image.fromarray(np.dstack([r,g,b]),"RGB"); d=ImageDraw.Draw(img)
    e=1-(1-min(t/1.2,1))**3   # ease-out
    a=int(255*e)
    for i,line in enumerate(["Hecho con","código.","Coste: 0 €"]):
        y=700+i*130+int((1-e)*120)
        d.text((W/2,y),line,font=font,fill=(255,255,255) if i<2 else (255,214,90),anchor="mm")
    d.text((W/2,1250),f"{t:4.1f} s",font=small,fill=(200,200,220),anchor="mm")
    p.stdin.write(img.tobytes())
p.stdin.close(); p.wait()
