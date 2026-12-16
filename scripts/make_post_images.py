from PIL import Image, ImageDraw, ImageFont
import subprocess, textwrap
BG=(16,33,27); GOLD=(216,155,58); CREAM=(242,235,221); EMER=(23,143,103); MUTED=(170,185,175)
MF='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def F(size,w='Bold'):
    f=ImageFont.truetype(MF,size); f.set_variation_by_name(w); return f
subprocess.run(['rsvg-convert','-w','220','assets/logo/own-the-talk-mark-transparent.svg','-o','/tmp/mark.png'],check=True)
MARK=Image.open('/tmp/mark.png').convert('RGBA')
def wrap(d,text,font,maxw):
    out=[]
    for para in text.split('\n'):
        line=''
        for w in para.split():
            t=(line+' '+w).strip()
            if d.textlength(t,font=font)<=maxw: line=t
            else: out.append(line); line=w
        out.append(line)
    return out
def base(W,H,label=None):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    m=MARK.resize((110,110),Image.LANCZOS); im.paste(m,(80,80),m)
    d.rectangle((80,H-150,180,H-144),fill=GOLD)
    d.text((80,H-125),'OWN THE TALK',font=F(30,'SemiBold'),fill=CREAM)
    d.text((W-80-d.textlength('@ownthetalk',font=F(28,'Medium')),H-123),'@ownthetalk',font=F(28,'Medium'),fill=MUTED)
    return im,d
def post(name,label,kicker,headline,sub,hl_gold=None,W=1080,H=1350):
    im,d=base(W,H,label)
    y=330
    if kicker:
        d.text((80,y),kicker.upper(),font=F(32,'SemiBold'),fill=EMER); y+=70
    hf=F(92,'ExtraBold')
    for ln in wrap(d,headline,hf,W-160):
        x=80
        for word in ln.split(' '):
            col=GOLD if hl_gold and word.strip('.,"\'').lower() in hl_gold else CREAM
            d.text((x,y),word,font=hf,fill=col); x+=d.textlength(word+' ',font=hf)
        y+=108
    y+=30
    sf=F(40,'Medium')
    for ln in wrap(d,sub,sf,W-160):
        d.text((80,y),ln,font=sf,fill=MUTED); y+=56
    assert y < H-190, (name,y)
    im.save(name)
post('assets/posts/01-intro.png',None,'Life · Business · Sales',
     "Most people don't lack talent. They lack the words to own the room.",
     "Practical lessons on thinking clearly, growing your business and closing conversations.",
     hl_gold={'own','room'})
post('assets/posts/02-talk-up-01.png',None,'Talk Up #1 · Sales objection',
     '"It\'s too expensive." Don\'t drop the price.',
     'Agree calmly, then ask: "Compared to what?" Their answer tells you exactly what to explain next.',
     hl_gold={'drop','price'})
post('assets/posts/03-clarity.png',None,'Clarity',
     'Confusion is expensive.',
     '1. What do I actually want?\n2. What am I afraid will happen?\n3. What is the smallest step I can take today?',
     hl_gold={'expensive'})
# templates
post('assets/templates/post-template-4x5.png',None,'Kicker line','Your headline goes here in two lines.','Supporting line that explains the idea in one or two short sentences.',hl_gold={'headline'})
im,d=base(1080,1920)
d.text((80,690),'TALK UP #',font=F(40,'SemiBold'),fill=EMER)
hf=F(110,'ExtraBold'); y=760
for ln in ['YOUR','TOPIC','HERE']:
    d.text((80,y),ln,font=hf,fill=GOLD if ln=='TOPIC' else CREAM); y+=130
d.text((80,y+30),'Episode subtitle line',font=F(44,'Medium'),fill=MUTED)
im.save('assets/templates/reel-cover-9x16.png')
print('done')

# ---------- Unbranded images for LinkedIn / X (no logo, no handle, no brand name, different look) ----------
WHITE=(250,250,248); INK=(28,30,34); GREY=(95,100,108); BLUEISH=(38,70,110)
def plain(name,kicker,headline,sub,hl=None,W=1080,H=1350):
    im=Image.new('RGB',(W,H),WHITE); d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,14),fill=BLUEISH)
    y=300
    d.text((90,y),kicker.upper(),font=F(32,'SemiBold'),fill=BLUEISH); y+=75
    hf=F(88,'ExtraBold')
    for ln in wrap(d,headline,hf,W-180):
        x=90
        for word in ln.split(' '):
            col=BLUEISH if hl and word.strip('.,"\'').lower() in hl else INK
            d.text((x,y),word,font=hf,fill=col); x+=d.textlength(word+' ',font=hf)
        y+=104
    y+=36
    sf=F(40,'Medium')
    for ln in wrap(d,sub,sf,W-180):
        d.text((90,y),ln,font=sf,fill=GREY); y+=56
    assert y<H-120,(name,y)
    im.save(name)
plain('assets/share/02-talk-up-01.png','Sales strategy',
      'Discounting is the most expensive way to handle a price objection.',
      'Ask "Compared to what?" before you touch the price.',hl={'expensive'})
plain('assets/share/03-clarity.png','Decision making',
      'Confusion is expensive.',
      '1. What do I actually want?\n2. What am I afraid will happen?\n3. What is the smallest step I can take today?',hl={'expensive'})
plain('assets/share/04-checking-in.png','Sales follow-ups',
      'Stop sending "just checking in."',
      'Lead with new value: "I found something that could save you time this quarter. Got 10 minutes?"',hl={'checking','in."'})
plain('assets/share/05-appraisal.png','Appraisal season',
      '"I worked really hard" is not an argument.',
      'Bring results, market data and a number. Average hike projected for 2027 in India: 9.1% (Aon).',hl={'argument.'})
