"""Original illustrated story. Run with Python, Pillow 10+, FFmpeg and ffprobe."""
import json,sys,random
from math import sin,cos,pi,exp
from pathlib import Path
from PIL import Image, ImageDraw
from animate import render,smooth
from story import compile_story
story=json.loads((Path(__file__).resolve().parents[1]/'assets/stories/dew.json').read_text())
cues={b['id']:b for b in compile_story(story)['cues']}
W,H=960,540
s=2
def mix(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
def poly(pts,c):d.polygon([(x*s,y*s) for x,y in pts],fill=c)
def line(pts,c,w=1):d.line([(x*s,y*s) for x,y in pts],fill=c,width=max(1,int(w*s)),joint='curve')
def oval(x,y,w,h,c,l=0):
    d.ellipse(((x-w)*s,(y-h)*s,(x+w)*s,(y+h)*s),**({'fill':c} if not l else {'outline':c,'width':round(l*s)}))
def bez(a,b,c):
    return [tuple(x*(1-t)**2+2*y*t*(1-t)+z*t*t for x,y,z in zip(a,b,c)) for t in [i/40 for i in range(41)]]
def leaf(a,b,c,e,tone,edge):
    upper=bez(a,b,c)
    poly(upper+bez(c,e,a),tone)
    line(upper,edge,1.3)
def background():
    global d
    im=Image.new('RGB',(W*s,H*s));d=ImageDraw.Draw(im,'RGBA')
    r=random.Random(7)
    for y in range(H):
        color=mix((96,160,164),(255,210,152),min(1,y/259)) if y<260 else mix((122,185,172),(7,51,65),((y-260)/280)**.68)
        d.rectangle((0,y*s,W*s,(y+1)*s),fill=color)
    for radius in range(164,54,-4):oval(663,151,radius,radius,(255,211,125,7))
    oval(663,151,55,55,'#fff1bd')
    for i,tone in enumerate(['#a6b4a1','#75a19b','#437f80','#266367']):
        pts=[(x,197+i*18+(29-4*i)*sin(.009*x+1.5*i)+9*cos(.024*x+i)+4*sin(x/15)+r.random()*2) for x in range(0,W+3,3)]
        poly(pts+[(W,280),(0,280)],tone)
    for j in range(440):
        x=r.uniform(0,W);y=r.uniform(265,H)
        oval(x,y,r.uniform(3,48),r.uniform(.27,1.1),(170,228,205,r.randrange(7,44)))
    return im
bg=background()
def draw(cue,i,u):
    global d
    im=bg.copy();d=ImageDraw.Draw(im,'RGBA')
    t=i/story['fps'];r=random.Random(8)
    for j in range(106):
        y=r.uniform(267,510);x=663+r.gauss(0,22+(y-267)*.097)+8*sin(t*3+j)
        oval(x,y,r.uniform(3,32)*(1+.2*sin(t*6+j)),r.uniform(.28,1.35),(255,220,143,int((1-(y-267)/267)*126)))
    for j in range(24):
        x=r.uniform(0,W)+15*t;y=r.uniform(0,320)+16*sin(t+j)
        oval(x,y,r.uniform(.8,2.3),1.6,(255,245,182,round(103+98*sin(t*3+j))))
    a=(i-cues['ripple']['start'])/story['fps']
    fall=(i-cues['fall']['start'])/story['fps']
    grow=smooth(u) if cue['id']=='grow' else 1.
    dip=grow if fall<0 else exp(-4*fall)*cos(14*fall)
    X,Y=400,395
    tip=138+24*dip
    if a>=0:
        for k in range(4):
            b=a-k*.27
            if b<=0:continue
            rad=155*b
            alpha=round(199*max(0,1-b/3.2)**1.4)
            oval(X,Y+3,rad,rad*.242,(2,54,72,alpha//2),2)
            oval(X,Y,rad,rad*.242,(249,222,151,alpha),2.3)
        if a<.58:
            for j in range(13):
                q=a/.58;v=sin(j*18.2)
                oval(X+q*90*v,Y-4*q*(1-q)*(33+24*cos(j*12.1)),3*(1-q)+1,5*(1-q)+1,(237,250,209,190))
    r=random.Random(81)
    for j in range(14):
        x=r.randrange(W);y=r.randrange(277,340);w=r.randrange(17,63)
        oval(x,y,w,w*.12,'#256363');oval(x,y-2,w,w*.11,'#599672');oval(x,y-3,w*.83,.8,'#b3bf79')
    for x,y,w in [(71,436,108),(199,473,117),(872,420,111),(765,403,72),(80,359,59),(603,390,52)]:
        oval(x,y+6,w,.2*w,'#0f4c51')
        oval(x,y,w,.20*w,'#34786a');oval(x,y-2,w,.18*w,'#57966c')
        for k in range(11):
            a=2*pi*k/11
            line([(x,y),(x+cos(a)*w*.92,y+sin(a)*w*.16)],(206,224,131,84),.8)
        poly([(x,y),(x+w,y-5),(x+w,y+6)],'#205557')
    delay=max(0,a-((750-X)**2+((403-Y)/.242)**2)**.5/155)
    bob=sin(delay*9)*exp(-delay*2)*12
    def flower(x,y,size):
        line(bez((x,401),(x-5,y+21),(x,y)),'#698e55',4)
        for j in [0,-1,1,-2,2,-3,3,-4,4]:
            f=abs(j)/4
            p=(x,y);q=(x+size*j*.27,y-size*(1.24-.92*f**1.95))
            leaf(p,(x+size*(j*.14-.44),y-size*.50),q,(x+size*(j*.14+.39),y-size*(.86-.98*f)),mix((255,190,167),(224,78,97),f),'#ffdab0')
        oval(x,y+1,9,3,'#ef9973')
    oval(750,409,26,4,(243,112,104,91))
    flower(750+bob*.53,369+bob,49)
    for k in [0,1,2]:
        x=910+k*37
        leaf((x,535),(x-33,391),(x+58,202+k*31),(x-7,417),'#114a4b','#71966b')
    leaf((-50,5),(94,5),(251,180+dip*7),(145,64),'#176065','#7dae74')
    p=(X,tip)
    leaf((-32,18),(195,-59),p,(230,43),'#145554','#bcce8a')
    leaf((-32,18),(204,-14),p,(230,43),'#317866','#579967')
    line(bez((-32,18),(189,-9),p),'#a8ba6b',1.3)
    if a<0:
        h=5+12*grow
        y=tip+h if fall<0 else 162+h+(Y-162-2*h)*u*u
        if fall<0:poly([(X-8,y-7),(X,tip-1),(X+8,y-7)],'#9dd7c8')
        oval(X,y,h*.84,h,(133,215,206,205))
        oval(X,y,h*.84,h,'#fff1c4',1.4)
        oval(X-4,y-5,h*.21,h*.28,(255,255,227,240))
        oval(X+4,y+6,h*.27,h*.12,(25,115,138,153))
    for j in range(8):
        x=6+j*32
        leaf((x,H+10),(x-23,455),(x-104,367+18*j),(x+9,495),'#103e41','#397160')
    return im.resize((W,H),Image.Resampling.LANCZOS).tobytes()
if __name__=='__main__':
    print(render(story,draw,(W,H),sys.argv[1] if len(sys.argv)>1 else 'Embun.mp4'))
