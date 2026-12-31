#!/usr/bin/env python3
from pathlib import Path
import math, random, subprocess
W,H,FPS,SECONDS=480,854,15,5
OUT=Path("assets"); OUT.mkdir(parents=True,exist_ok=True)
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
for variant in (1,2):
    rng=random.Random(2027+variant)
    bursts=[]
    palette=[(255,205,110),(255,95,150),(85,205,255),(180,135,255),(120,255,190)] if variant==1 else [(255,190,70),(255,85,95),(255,225,145),(90,220,255),(255,135,215)]
    for bi in range(10):
        cx=rng.randrange(55,W-55); cy=rng.randrange(85,560)
        start=rng.random()*3.7; color=palette[bi%len(palette)]
        particles=[]
        for k in range(48):
            a=2*math.pi*k/48+rng.uniform(-.04,.04)
            speed=rng.uniform(35,115)
            particles.append((math.cos(a)*speed,math.sin(a)*speed,rng.uniform(.7,1.25)))
        bursts.append((cx,cy,start,color,particles))
    vf=(f"drawtext=fontfile={FONT}:text='HAPPY NEW YEAR':fontcolor=0xFFE3A1:fontsize=29:x=(w-text_w)/2:y=h*0.78,"
        f"drawtext=fontfile={FONT}:text='2027':fontcolor=white:fontsize=24:x=(w-text_w)/2:y=h*0.85")
    cmd=["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
         "-vf",vf,"-an","-c:v","libx264","-preset","veryfast","-crf","29","-pix_fmt","yuv420p","-movflags","+faststart",str(OUT/f"alo_newyear_{variant}.mp4")]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for frame in range(FPS*SECONDS):
        t=frame/FPS
        buf=bytearray(W*H*3)
        for y in range(H):
            shade=int(5+13*y/H)
            row=y*W*3
            for x in range(W):
                i=row+x*3
                buf[i]=shade//2
                buf[i+1]=shade//2+(4 if variant==1 else 0)
                buf[i+2]=shade+8
        # Star field
        for k in range(85):
            x=(k*83+variant*31)%W; y=(k*137+variant*17)%H
            i=(y*W+x)*3
            buf[i:i+3]=bytes((150,175,220))
        for cx,cy,start,color,particles in bursts:
            age=t-start
            if age<0 or age>2.7: continue
            fade=max(0.0,1.0-age/2.7)
            for vx,vy,scale in particles:
                x=int(cx+vx*age*scale); y=int(cy+vy*age*scale+25*age*age)
                if 1<=x<W-1 and 1<=y<H-1:
                    radius=max(1,int(2.5*fade*scale))
                    for oy in range(-radius,radius+1):
                        for ox in range(-radius,radius+1):
                            if ox*ox+oy*oy>radius*radius: continue
                            i=((y+oy)*W+x+ox)*3
                            buf[i]=color[0];buf[i+1]=color[1];buf[i+2]=color[2]
        proc.stdin.write(buf)
    proc.stdin.close()
    if proc.wait()!=0: raise SystemExit("ffmpeg failed to encode offline celebration clip")
    p=OUT/f"alo_newyear_{variant}.mp4"
    if not p.is_file() or p.stat().st_size<10000: raise SystemExit(f"invalid generated clip: {p}")
    print(f"Generated {p} ({p.stat().st_size} bytes)")
