import subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
BG=(16,33,27); GOLD=(232,170,48); CREAM=(242,235,221); EMER=(23,143,103); INK=(20,24,22)
MF='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def F(s,w='Black'):
    f=ImageFont.truetype(MF,s)
    try: f.set_variation_by_name(w)
    except Exception: f.set_variation_by_name('ExtraBold')
    return f
MARK=Image.open('mark.png').convert('RGBA').resize((80,80))
def wrap(d,text,font,maxw):
    out=[];line=''
    for w in text.split():
        t=(line+' '+w).strip()
        if d.textlength(t,font=font)<=maxw: line=t
        else: out.append(line); line=w
    out.append(line); return out
def zoom(im,s):
    if s<=1.0005: return im
    w,h=int(W*s),int(H*s); z=im.resize((w,h),Image.BILINEAR)
    return z.crop(((w-W)//2,(h-H)//2,(w-W)//2+W,(h-H)//2+H))
def ease(t): t=min(max(t,0),1); return 1-(1-t)**3
def center_block(d,lines,font,lh,cy,fill):
    y=cy-len(lines)*lh//2
    for l in lines:
        d.text(((W-d.textlength(l,font=font))/2,y),l,font=font,fill=fill); y+=lh
    return y
# scene A: hook, visible at frame 0
def sceneA(t):
    im=Image.new('RGB',(W,H),GOLD); d=ImageDraw.Draw(im)
    d.text(((W-d.textlength('STOP SAYING',font=F(84)))/2,620),'STOP SAYING',font=F(84),fill=INK)
    f=F(150); lines=['"Just','checking','in."']
    y0=760; lh=170
    for i,l in enumerate(lines):
        x=(W-d.textlength(l,font=f))/2; d.text((x,y0+i*lh),l,font=f,fill=INK)
    # strike line draws across from 0.5s
    a=ease((t-0.5)/0.5)
    if a>0:
        for i in range(3):
            l=lines[i]; x=(W-d.textlength(l,font=f))/2; wl=d.textlength(l,font=f)
            yy=y0+i*lh+95
            d.rectangle((x-10,yy,x-10+(wl+20)*a,yy+16),fill=BG)
    im.paste(MARK,(70,110),MARK)
    return zoom(im,1+0.04*t/2.4)
# scene B: answer
def sceneB(t):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    d.text(((W-d.textlength('SAY THIS INSTEAD',font=F(60,'ExtraBold')))/2,560),'SAY THIS INSTEAD',font=F(60,'ExtraBold'),fill=EMER)
    f=F(92,'ExtraBold'); txt='"I found something that could save you time this quarter. Got 10 minutes?"'
    lines=wrap(d,txt,f,W-160); a=ease(t/0.35)
    col=tuple(int(BG[k]+(CREAM[k]-BG[k])*a) for k in range(3))
    y=center_block(d,lines,f,110,1010,col)
    im.paste(MARK,(70,110),MARK)
    return zoom(im,1+0.03*t/3.8)
# scene C: share + loop
def sceneC(t):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    f=F(80,'ExtraBold')
    center_block(d,wrap(d,'Lead with value, not with "checking in".',f,W-160),f,98,880,CREAM)
    sf=F(50,'SemiBold')
    center_block(d,wrap(d,'Send this to someone who still says it.',sf,W-200),sf,64,1180,GOLD)
    im.paste(MARK,(70,110),MARK)
    return im
SC=[(sceneA,2.4),(sceneB,3.8),(sceneC,1.8)]
if __name__=='__main__':
    if sys.argv[1]=='preview':
        for i,(fn,tt) in enumerate([(sceneA,0),(sceneA,1.2),(sceneB,1.0),(sceneC,0.5)]):
            fn(tt).save(f'q{i}.png')
    else:
        i=int(sys.argv[1]); fn,dur=SC[i]; out=f'v2s{i}.tmp.mp4'
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
          '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for k in range(int(dur*FPS)): p.stdin.write(fn(k/FPS).tobytes())
        p.stdin.close()
        if p.wait()==0: os.replace(out,f'v2s{i}.mp4')
