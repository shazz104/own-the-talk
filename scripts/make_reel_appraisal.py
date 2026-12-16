import subprocess, os, sys, math
exec(open('reel3.py').read().split("def sceneA")[0])
def title(d,txt,y,size,col,w='Black'):
    f=F(size*S,w)
    for l in wrap(d,txt,f,(W-140)*S):
        d.text(((W*S-d.textlength(l,font=f))/2,y),l,font=f,fill=col); y+=int(size*1.15)*S
    return y
def sceneA(t):
    im,d=canvas(GOLD)
    y=title(d,'APPRAISAL SEASON',230*S,56,INK)
    y=title(d,'STOP SAYING',y+20*S,64,INK)
    f2=F(104*S); hook='"I worked really hard."'
    for l in wrap(d,hook,f2,(W-120)*S):
        x=(W*S-d.textlength(l,font=f2))/2; d.text((x,y),l,font=f2,fill=INK)
        a=ease((t-0.6)/0.4)
        if a>0: d.rectangle((x-10*S,y+62*S,x-10*S+(d.textlength(l,font=f2)+20*S)*a,y+76*S),fill=BG)
        y+=122*S
    d.rectangle((0,1450*S,W*S,H*S),fill=(214,150,38))
    person(d,280*S,1450*S,EMER,arm=0.55+0.15*math.sin(t*8))
    bubble(d,80*S,800*S,440*S,150*S,'I worked really hard!',F(38*S,'Bold'),WHITE,INK,'left',1)
    person(d,800*S,1450*S,CREAM,arm=0.1,head_tilt=-4,side=-1)
    if t>1.0:
        bubble(d,600*S,830*S,360*S,130*S,'So did everyone.',F(38*S,'Bold'),INK,CREAM,'right',ease((t-1.0)/0.25))
    im2=done(im); im2.paste(MARK,(70,110),MARK); return zoom(im2,1+0.03*t/2.8)
def sceneB(t):
    im,d=canvas(BG)
    y=title(d,'SAY THIS INSTEAD',220*S,52,EMER,'ExtraBold')
    lines=['"This year I delivered [result]."','"The market pays [X] for this role."','"I\'d like to talk about [number]."']
    y+=30*S
    for i,l in enumerate(lines):
        a=ease((t-0.15-i*0.55)/0.3)
        if a<=0: continue
        col=tuple(int(BG[k]+(CREAM[k]-BG[k])*a) for k in range(3))
        f=F(60*S,'ExtraBold')
        for ll in wrap(d,l,f,(W-140)*S):
            d.text((70*S,y),ll,font=f,fill=col); y+=72*S
        y+=34*S
    d.rectangle((0,1450*S,W*S,H*S),fill=(24,48,40))
    person(d,280*S,1450*S,EMER,arm=0.35)
    nod=ease((t-1.9)/0.4)
    person(d,800*S,1450*S,CREAM,arm=0.1+0.5*nod,head_tilt=-4+8*nod,side=-1)
    if t>2.2:
        bubble(d,600*S,860*S,340*S,130*S,"Let's discuss.",F(38*S,'Bold'),GOLD,INK,'right',ease((t-2.2)/0.25))
    im2=done(im); im2.paste(MARK,(70,110),MARK); return zoom(im2,1+0.02*t/3.8)
def sceneC(t):
    im,d=canvas(BG)
    y=title(d,'Average hike expected in India for 2027:',560*S,52,CREAM,'ExtraBold')
    y=title(d,'9.1%',y+10*S,190,GOLD)
    y=title(d,'Results + market data beat effort.',y+30*S,52,CREAM,'ExtraBold')
    title(d,'Send this to someone with an appraisal coming up.',y+50*S,44,GOLD,'SemiBold')
    sf=F(26*S,'Medium'); src='Source: Aon Salary Increase Survey 2026-27'
    d.text(((W*S-d.textlength(src,font=sf))/2,1420*S),src,font=sf,fill=(150,165,155))
    im2=done(im); im2.paste(MARK,(70,110),MARK); return im2
SC=[(sceneA,2.8),(sceneB,3.8),(sceneC,2.4)]
if __name__=='__main__':
    if sys.argv[1]=='preview':
        for i,(fn,tt) in enumerate([(sceneA,0),(sceneA,1.6),(sceneB,3.0),(sceneC,1.0)]):
            fn(tt).save(f's{i}.png')
    else:
        i=int(sys.argv[1]); fn,dur=SC[i]; out=f'v4s{i}.tmp.mp4'
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
          '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for k in range(int(dur*FPS)): p.stdin.write(fn(k/FPS).tobytes())
        p.stdin.close()
        if p.wait()==0: os.replace(out,f'v4s{i}.mp4')
