# 3 gaya poster tipografi (rujukan Etsy 3 Dis 2026), font sebenar via Pillow. 4800x7200 (2:3, 16x24 in @300dpi).
import sys,os
from PIL import Image,ImageDraw,ImageFont
FF='/tmp/claude-0/-home-user/96360688-fd6f-55ed-b86d-29444dfc5b14/scratchpad/ff/'
P='/mnt/project-files/fonts/'
W,H=4800,7200
def F(*a):
    path=a[0]; size=a[-1]; var=a[1] if len(a)==3 else None
    f=ImageFont.truetype(path,size)
    if var:
        try: f.set_variation_by_axes(var)
        except Exception: pass
    return f
def tracked(d,xy,text,font,fill,track=0.0,anchor_right=False):
    x,y=xy; sz=font.size
    for ch in text:
        d.text((x,y),ch,font=font,fill=fill); x+=font.getlength(ch)+track*sz
    return x
def twidth(text,font,track=0.0): return sum(font.getlength(c) for c in text)+track*font.size*max(len(text)-1,0)
def fit_lines(lines,ft,maxw,maxsize,track=0.0):
    s=maxsize
    while s>40:
        f=F(*ft,s)
        if max(twidth(l,f,track) for l in lines)<=maxw: return f
        s-=8
    return F(*ft,40)
def cap_h(f):
    b=f.getbbox('H'); return b[3]-b[1], b[1]
def block(d,x,y,lines,f,fill,lead=0.92,track=0.0,skew=None):
    ch,top=cap_h(f)
    for l in lines:
        tracked(d,(x,y-top),l,f,fill,track); y+=int(ch/lead*1.0) if lead<1 else int(ch*lead)
    return y
def style1(out,fonts,txt):
    bg=(14,14,14); fg=(240,238,232)
    im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im)
    L=520; R=W-520; y=1500
    small=F(*fonts['small'],110)
    tracked(d,(L,y),txt['kicker'],small,fg,0.45); y+=230
    d.rectangle((L,y,R,y+8),fill=(150,150,150)); y+=260
    head=fit_lines(txt['head'],fonts['head'],R-L,1400)
    ch,top=cap_h(head)
    for l in txt['head']:
        tracked(d,(L,y-top),l,head,fg,0.0); y+=int(ch*1.13)
    y+=180
    s2=F(*fonts['small'],100)
    for l in txt['sub']: tracked(d,(L,y),l,s2,(200,198,192),0.3); y+=170
    y+=140; d.rectangle((L,y,R,y+6),fill=(150,150,150)); y+=170
    tracked(d,(L,y),txt['foot'],F(*fonts['small'],90),(200,198,192),0.3)
    im.save(out,quality=95)
def style2(out,fonts,txt):
    bg=(244,238,224); fg=(16,16,16)
    im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im)
    L=480; R=W-480; y=900
    head=fit_lines(txt['head'],fonts['head'],R-L,2000,track=-0.01)
    ch,top=cap_h(head)
    for l in txt['head']:
        tracked(d,(L,y-top),l,head,fg,-0.01); y+=int(ch*1.08)
    y+=200; d.rectangle((L+20,y,L+1100,y+22),fill=fg); y+=230
    s=F(*fonts['small'],125)
    for l in txt['list']: tracked(d,(L+30,y),l,s,fg,0.4); y+=215
    im.save(out,quality=95)
def style3(out,fonts,txt):
    bg=(250,250,248); fg=(18,18,18)
    im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im)
    L=620; R=W-620; y=1250
    head=fit_lines(txt['head'],fonts['head'],R-L,900)
    ch,top=cap_h(head)
    for l in txt['head']:
        tracked(d,(L,y-top),l,head,fg,0.0); y+=int(ch*1.25)
    y+=120; d.rectangle((L,y,L+int((R-L)*0.85),y+12),fill=fg); y+=110
    bs=fonts.get('bs',96); body=F(*fonts['body'],bs)
    words=txt['para'].split(); line=''; maxw=int((R-L)*0.85)
    for w in words:
        t=(line+' '+w).strip()
        if body.getlength(t)>maxw: d.text((L,y),line,font=body,fill=(40,40,40)); y+=int(bs*1.4); line=w
        else: line=t
    if line: d.text((L,y),line,font=body,fill=(40,40,40))
    im.save(out,quality=95)
TXT1={'kicker':'MINDSET','head':['SMALL STEPS','EVERY','SINGLE','DAY'],'sub':['PROGRESS IS QUIET.','KEEP GOING ANYWAY.'],'foot':'SHOW UP. BUILD. REPEAT.'}
TXT2={'head':['STOP','WAITING.','START','DOING.'],'list':['PLAN.','ACT.','LEARN.','REPEAT.']}
TXT3={'head':["YOU'RE ALLOWED","TO GROW SLOWLY.","SLOW GROWTH","IS STILL GROWTH."],'para':"Some seasons are for blooming and some are for building roots. Every quiet day of effort is shaping who you are becoming. Be patient with your pace; you are further along than you think, and you are not finished yet."}
OUT='/mnt/project-files/poster-gaya-etsy/sampel-1/'; os.makedirs(OUT,exist_ok=True)
CM=P+'Sans/creative-market/'
mine1={'head':(CM+'winner-sans/WinnerSans-CondBold.otf',),'small':(P+'Sans/Novecentowide-Book.otf',)}
free1={'head':(FF+'BebasNeue-Regular.ttf',),'small':(FF+'Montserrat%5Bwght%5D.ttf',[500])}
mine2={'head':(CM+'winner-sans/WinnerSans-CompBlack.otf',),'small':(P+'Sans/Novecentowide-Bold.otf',)}
free2={'head':(FF+'Anton-Regular.ttf',),'small':(FF+'Montserrat%5Bwght%5D.ttf',[600])}
mine3={'head':(P+'Handwritten/honey_cakes.otf',),'body':(FF+'LibreBaskerville%5Bwght%5D.ttf',)}
free3={'head':(FF+'PermanentMarker-Regular.ttf',),'body':(FF+'EBGaramond%5Bwght%5D.ttf',),'bs':118}
import sys
if not ({'b2','b3'}&set(sys.argv)):
    style1(OUT+'g1-discipline-milik.jpg',mine1,TXT1); style1(OUT+'g1-discipline-percuma.jpg',free1,TXT1)
    style2(OUT+'g2-tebal-milik.jpg',mine2,TXT2); style2(OUT+'g2-tebal-percuma.jpg',free2,TXT2)
    style3(OUT+'g3-tangan-milik.jpg',mine3,TXT3); style3(OUT+'g3-tangan-percuma.jpg',free3,TXT3)
elif 'b2' in sys.argv:
    O2='/mnt/project-files/poster-gaya-etsy/sampel-2/'; os.makedirs(O2,exist_ok=True)
    B1={'kicker':'FOCUS','head':['DO THE','HARD THING','FIRST'],'sub':['COMFORT WILL WAIT.','YOUR GOALS WILL NOT.'],'foot':'ONE TASK. FULL ATTENTION.'}
    B2={'head':['DREAM','BIG.','WORK','BIGGER.'],'list':['FOCUS.','PUSH.','RISE.','REPEAT.']}
    B3={'head':["BE GENTLE","WITH YOURSELF.","YOU ARE DOING","YOUR BEST."],'para':"Rest is not a reward you have to earn. Some days your best looks like big wins, and some days it looks like simply getting through. Both count. Take a breath, drink some water, and remember that you are allowed to go slowly and still arrive."}
    style1(O2+'g1-focus-milik.jpg',mine1,B1); style1(O2+'g1-focus-percuma.jpg',free1,B1)
    style2(O2+'g2-dream-milik.jpg',mine2,B2); style2(O2+'g2-dream-percuma.jpg',free2,B2)
    style3(O2+'g3-gentle-milik.jpg',mine3,B3); style3(O2+'g3-gentle-percuma.jpg',free3,B3)
if 'b3' in sys.argv:
    O3='/mnt/project-files/poster-gaya-etsy/sampel-3/'; os.makedirs(O3,exist_ok=True)
    C1={'kicker':'DISCIPLINE','head':['MOTIVATION','FADES.','HABITS','STAY.'],'sub':['BUILD THE ROUTINE.','TRUST THE PROCESS.'],'foot':'EARLY. CONSISTENT. HONEST.'}
    C2={'head':['NO','EXCUSES.','JUST','RESULTS.'],'list':['WAKE UP.','SHOW UP.','NEVER GIVE UP.']}
    C3={'head':["GOOD THINGS","TAKE TIME.","KEEP PLANTING","SEEDS."],'para':"You will not see every result today, and that is okay. Water what matters, protect your peace, and keep showing up for the life you are building. One day you will look back and be glad you did not quit."}
    m1={'head':(P+'Sans/artegra_sans-condensed-900-black.otf',),'small':(P+'Sans/creative-market/areno/ArenoRegular.otf',)}
    f1={'head':(FF+'Oswald%5Bwght%5D.ttf',[650]),'small':(FF+'JosefinSans%5Bwght%5D.ttf',[500])}
    m2={'head':(P+'Display/nuuk_black.otf',),'small':(P+'Sans/creative-market/pathfinder/Pathfinder-Regular.otf',)}
    f2={'head':(FF+'ArchivoBlack-Regular.ttf',),'small':(FF+'Inter%5Bopsz,wght%5D.ttf',[32,600])}
    m3={'head':(P+'Handwritten/creative-market/kind-days/Kind Days.otf',),'body':(P+'Serif/Quatrain.otf',),'bs':100}
    f3={'head':(FF+'CaveatBrush-Regular.ttf',),'body':(FF+'Lora%5Bwght%5D.ttf',),'bs':100}
    style1(O3+'g1-habits-milik.jpg',m1,C1); style1(O3+'g1-habits-percuma.jpg',f1,C1)
    style2(O3+'g2-noexcuses-milik.jpg',m2,C2); style2(O3+'g2-noexcuses-percuma.jpg',f2,C2)
    style3(O3+'g3-seeds-milik.jpg',m3,C3); style3(O3+'g3-seeds-percuma.jpg',f3,C3)
print('ok')
