import subprocess, os, sys, math
from PIL import Image, ImageDraw, ImageFont
exec(open('reel2.py').read().split("# scene A")[0])
SKIN=(176,124,90); HAIR=(40,30,28); TROUS=(45,52,60); WHITE=(255,255,255)
S=2  # supersample factor for smooth shapes
def person(d,x,y,shirt,arm=0.0,head_tilt=0,phone=False,s=1.0,side=1):
    # x,y = feet centre; drawn at supersample scale by caller
    k=S*s
    def P(a,b): return (x+a*k,y+b*k)
    # legs
    d.rounded_rectangle([*P(-34,-170),*P(-6,0)],radius=10*k,fill=TROUS)
    d.rounded_rectangle([*P(6,-170),*P(34,0)],radius=10*k,fill=TROUS)
    # body
    d.rounded_rectangle([*P(-50,-330),*P(50,-150)],radius=40*k,fill=shirt)
    # arms: left arm static, right arm raised by 'arm' (0 down .. 1 up)
    def armline(side,ang):
        sx,sy=P(side*44,-300); L=120*k
        ex,ey=sx+side*math.sin(ang)*L, sy+math.cos(ang)*L
        d.line([sx,sy,ex,ey],fill=shirt,width=int(26*k)); d.ellipse([ex-15*k,ey-15*k,ex+15*k,ey+15*k],fill=SKIN)
        return ex,ey
    armline(-side,0.25)
    hx,hy=armline(side,0.25+arm*2.2)
    if phone:
        d.rounded_rectangle([hx-20*k,hy-60*k,hx+20*k,hy-5*k],radius=6*k,fill=INK)
    # head
    cx,cy=P(head_tilt,-395)
    d.ellipse([cx-55*k,cy-55*k,cx+55*k,cy+55*k],fill=SKIN)
    d.chord([cx-58*k,cy-62*k,cx+58*k,cy+30*k],180,360,fill=HAIR)
def bubble(d,x,y,w,h,text,font,fill,tcol,tail='left',a=1.0):
    if a<=0: return
    k=S
    d.rounded_rectangle([x,y,x+w,y+h],radius=36*k,fill=fill)
    if tail=='left': d.polygon([(x+60*k,y+h),(x+40*k,y+h+50*k),(x+120*k,y+h)],fill=fill)
    else: d.polygon([(x+w-60*k,y+h),(x+w-40*k,y+h+50*k),(x+w-120*k,y+h)],fill=fill)
    lines=wrap(d,text,font,w-60*k); ly=y+(h-len(lines)*font.size*1.2)/2
    for l in lines:
        d.text((x+(w-d.textlength(l,font=font))/2,ly),l,font=font,fill=tcol); ly+=font.size*1.2
def canvas(bg):
    im=Image.new('RGB',(W*S,H*S),bg); return im,ImageDraw.Draw(im)
def done(im): return im.resize((W,H),Image.LANCZOS)

def sceneA(t):
    im,d=canvas(GOLD)
    f=F(64*S); d.text(((W*S-d.textlength('STOP SAYING',font=f))/2,300*S),'STOP SAYING',font=f,fill=INK)
    f2=F(120*S); hook='"Just checking in."'
    lines=wrap(d,hook,f2,(W-140)*S); y=400*S
    for l in lines:
        x=(W*S-d.textlength(l,font=f2))/2; d.text((x,y),l,font=f2,fill=INK)
        a=ease((t-0.6)/0.4)
        if a>0: d.rectangle((x-10*S,y+70*S,x-10*S+(d.textlength(l,font=f2)+20*S)*a,y+84*S),fill=BG)
        y+=140*S
    # floor
    d.rectangle((0,1450*S,W*S,H*S),fill=(214,150,38))
    # you: arm waves
    wave=0.6+0.25*math.sin(t*9)
    person(d,280*S,1450*S,EMER,arm=wave)
    bubble(d,90*S,760*S,430*S,170*S,'Just checking in...',F(40*S,'Bold'),WHITE,INK,'left',1)
    # buyer looking at phone, ignoring; 'seen' after 0.8s
    person(d,800*S,1450*S,CREAM,arm=0.45,phone=True,head_tilt=-6,side=-1)
    if t>0.9:
        sf=F(38*S,'Bold'); d.text((640*S,960*S),'Seen. No reply.',font=sf,fill=INK)
    im2=done(im); im2.paste(MARK,(70,110),MARK); return zoom(im2,1+0.03*t/2.6)

def sceneB(t):
    im,d=canvas(BG)
    f=F(56*S,'ExtraBold'); d.text(((W*S-d.textlength('SAY THIS INSTEAD',font=f))/2,250*S),'SAY THIS INSTEAD',font=f,fill=EMER)
    a=ease(t/0.3)
    bubble(d,70*S,380*S,(W-140)*S,330*S,'"I found something that could save you time this quarter. Got 10 minutes?"',F(54*S,'ExtraBold'),CREAM,INK,'left',a)
    d.rectangle((0,1450*S,W*S,H*S),fill=(24,48,40))
    person(d,280*S,1450*S,EMER,arm=0.35)
    # buyer turns: drops phone arm, raises thumbs-up after 1.2s
    up=ease((t-1.0)/0.5)
    person(d,800*S,1450*S,CREAM,arm=0.45+up*0.3,phone=(up<0.5),head_tilt=-6+12*up,side=-1)
    if t>1.3:
        b=ease((t-1.3)/0.3)
        bubble(d,560*S,690*S,400*S,150*S,'Sure, tell me more.',F(40*S,'Bold'),GOLD,INK,'right',b)
    im2=done(im); im2.paste(MARK,(70,110),MARK); return zoom(im2,1+0.02*t/3.6)

def sceneC(t):
    im,d=canvas(BG)
    f=F(80*S,'ExtraBold'); y=760*S
    for l in wrap(d,'Lead with value, not with "checking in".',f,(W-160)*S):
        d.text(((W*S-d.textlength(l,font=f))/2,y),l,font=f,fill=CREAM); y+=98*S
    sf=F(50*S,'SemiBold'); y+=60*S
    for l in wrap(d,'Send this to someone who still says it.',sf,(W-200)*S):
        d.text(((W*S-d.textlength(l,font=sf))/2,y),l,font=sf,fill=GOLD); y+=64*S
    im2=done(im); im2.paste(MARK,(70,110),MARK); return im2
SC=[(sceneA,2.6),(sceneB,3.6),(sceneC,1.8)]
if __name__=='__main__':
    if sys.argv[1]=='preview':
        for i,(fn,tt) in enumerate([(sceneA,0),(sceneA,1.5),(sceneB,0.5),(sceneB,2.5)]):
            fn(tt).save(f'r{i}.png')
    else:
        i=int(sys.argv[1]); fn,dur=SC[i]; out=f'v3s{i}.tmp.mp4'
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
          '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for k in range(int(dur*FPS)): p.stdin.write(fn(k/FPS).tobytes())
        p.stdin.close()
        if p.wait()==0: os.replace(out,f'v3s{i}.mp4')
