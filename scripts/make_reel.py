import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
BG=(16,33,27); GOLD=(216,155,58); CREAM=(242,235,221); EMER=(23,143,103); MUTED=(170,185,175)
MF='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def F(s,w='ExtraBold'):
    f=ImageFont.truetype(MF,s); f.set_variation_by_name(w); return f
subprocess.run(['rsvg-convert','-w','150','/home/claude/ott-repo/assets/logo/own-the-talk-mark-transparent.svg','-o','mark.png'],check=True)
MARK=Image.open('mark.png').convert('RGBA')
def wrap(d,text,font,maxw):
    out=[];line=''
    for w in text.split():
        t=(line+' '+w).strip()
        if d.textlength(t,font=font)<=maxw: line=t
        else: out.append(line); line=w
    out.append(line); return out
def ease(t): return 1-(1-min(max(t,0),1))**3
# scenes: (duration, kicker, lines, gold words, size)
S=[
 (2.6,None,"Confusion is expensive.",{'expensive.'},150),
 (2.8,None,"It costs you time, money and every yes you never say.",{'time,','money'},100),
 (2.6,"Question 1","What do I actually want?",{'want?'},120),
 (2.6,"Question 2","What am I afraid will happen?",{'afraid'},120),
 (2.6,"Question 3","What is the smallest step I can take today?",{'smallest','step'},110),
 (3.2,None,"Clarity isn't found. It's built.",{'built.'},120),
]
def frame(sc,t,dur,final):
    _,kick,text,gold,size=sc
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    f=F(size); lines=wrap(d,text,f,W-180); lh=int(size*1.18)
    y0=(H-len(lines)*lh)//2-40
    if kick:
        a=ease(t/0.35); kc=tuple(int(BG[i]+(EMER[i]-BG[i])*a) for i in range(3))
        d.text((90,y0-100),kick.upper(),font=F(44,'Bold'),fill=kc)
    # words appear one after another
    words=[(li,w) for li,l in enumerate(lines) for w in l.split()]
    per=min(0.12,0.9/len(words))
    x_cur={}
    for i,(li,w) in enumerate(words):
        a=ease((t-0.1-i*per)/0.25)
        if a<=0: 
            x_cur[li]=x_cur.get(li,90)+d.textlength(w+' ',font=f); continue
        col=GOLD if w.lower() in gold else CREAM
        c=tuple(int(BG[k]+(col[k]-BG[k])*a) for k in range(3))
        x=x_cur.get(li,90); y=y0+li*lh+int((1-a)*30)
        d.text((x,y),w,font=f,fill=c); x_cur[li]=x+d.textlength(w+' ',font=f)
    # brand footer always
    m=MARK.resize((90,90)); im.paste(m,(90,H-520),m)
    d.text((200,H-498),'OWN THE TALK',font=F(34,'SemiBold'),fill=CREAM)
    if final:
        a=ease((t-1.2)/0.4)
        if a>0:
            c=tuple(int(BG[k]+(MUTED[k]-BG[k])*a) for k in range(3))
            ff=F(40,'Medium')
            for j,l in enumerate(wrap(d,'Follow for clarity on life, business and sales.',ff,W-180)):
                d.text((90,y0+len(lines)*lh+50+j*54),l,font=ff,fill=c)
    # progress bar
    d.rectangle((0,H-12,int(W*(t/dur)),H),fill=GOLD)
    return im
if __name__=='__main__':
    if sys.argv[1]=='preview':
        for i,(si,tt) in enumerate([(0,2.0),(1,2.5),(4,2.4),(5,3.0)]):
            frame(S[si],tt,S[si][0],si==len(S)-1).save(f'p{i}.png')
    else:
        i=int(sys.argv[1]); sc=S[i]; dur=sc[0]; n=int(dur*FPS)
        out=f'scene{i}.tmp.mp4'
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
            '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for k in range(n): p.stdin.write(frame(sc,k/FPS,dur,i==len(S)-1).tobytes())
        p.stdin.close()
        if p.wait()==0: os.replace(out,f'scene{i}.mp4')
