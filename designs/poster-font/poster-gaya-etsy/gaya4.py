# Gaya 4: tiru rapat 3 rujukan Etsy (kajian 3 Dis 2026). Font sebenar, Pillow. 4800x7200.
import os,sys
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/-home-user/96360688-fd6f-55ed-b86d-29444dfc5b14/scratchpad/'
FF=S+'ff/'; P='/mnt/project-files/fonts/'; CM=P+'Sans/creative-market/'
LIB='/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
W,H=4800,7200
def F(spec,size):
    p,var=spec[0],(spec[1] if len(spec)>1 else None)
    f=ImageFont.truetype(p,size)
    if var: f.set_variation_by_axes(var)
    return f
def caph(f): b=f.getbbox('H'); return b[3]-b[1],b[1]
def lw(t,f,tr=0,sx=1.0): return (sum(f.getlength(c) for c in t)+tr*f.size*max(len(t)-1,0))*sx
def line(im,x,ytop,t,f,fill,tr=0,sx=1.0):
    ch,top=caph(f); w=int(lw(t,f,tr)+f.size); h=int(f.size*1.5)
    m=Image.new('L',(w,h),0); d=ImageDraw.Draw(m); cx=0
    for c in t: d.text((cx,0),c,font=f,fill=255); cx+=f.getlength(c)+tr*f.size
    if sx!=1.0: m=m.resize((int(w*sx),h),Image.LANCZOS)
    im.paste(Image.new('RGB',m.size,fill),(int(x),int(ytop-top)),m)
def fit(lines,spec,maxw,maxs,tr=0,sx=1.0):
    s=maxs
    while s>40:
        f=F(spec,s)
        if max(lw(l,f,tr,sx) for l in lines)<=maxw: return f
        s-=8
    return F(spec,s)
def sizecap(spec,capt):  # saiz font supaya tinggi huruf besar = capt
    f=F(spec,1000); return F(spec,int(1000*capt/caph(f)[0]))

def gayaA(out,fn,t):  # rujukan "Start Over": tajuk geometri tebal, rata kiri, garis penuh, perenggan Times
    bg=(242,243,243); fg=(15,15,15); im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im)
    L=560; R=W-560; y=880
    f=fit(t['head'],fn['head'],R-L,560,0,fn.get('sx',1.0)); ch,_=caph(f)
    for l in t['head']: line(im,L,y,l,f,fg,0,fn.get('sx',1.0)); y+=int(ch*1.42)
    y+=int(ch*0.05); d.rectangle((L,y,R,y+9),fill=fg); y+=110
    b=F((LIB,),118); words=t['para'].split(); rows=[]; cur=[]
    for w in words:
        if b.getlength(' '.join(cur+[w]))>R-L and cur: rows.append(cur); cur=[w]
        else: cur.append(w)
    rows.append(cur)
    for i,r in enumerate(rows):  # justify kecuali baris akhir
        if i<len(rows)-1 and len(r)>1:
            gap=(R-L-sum(b.getlength(w) for w in r))/(len(r)-1); x=L
            for w in r: d.text((x,y),w,font=b,fill=(35,35,35)); x+=b.getlength(w)+gap
        else: d.text((L,y),' '.join(r),font=b,fill=(35,35,35))
        y+=int(118*1.22)
    im.save(out,quality=95)

def gayaB(out,fn,t):  # rujukan "Nobody Cares": grotesk hitam sempit penuh lebar, garis pendek, senarai jarak luas
    bg=(244,237,224); fg=(14,14,14); im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im)
    L=520; R=W-430; y=620
    sx=fn.get('sx',1.0); f=fit(t['head'],fn['head'],(R-L)*0.86,2000,-0.005,sx); ch,_=caph(f)
    for l in t['head']: line(im,L,y,l,f,fg,-0.005,sx); y+=int(ch*1.13)
    y+=int(ch*0.12); d.rectangle((L+15,y,L+15+1000,y+14),fill=fg); y+=150
    s=sizecap(fn['small'],105)
    for l in t['list']: line(im,L+20,y,l,s,fg,0.32); y+=int(105*2.0)
    im.save(out,quality=95)

def gayaC(out,fn,t):  # rujukan "Discipline": latar hitam, kicker, garis, tajuk sempit, sub, garis, kaki
    bg=(16,16,16); fg=(238,238,236); gr=(150,150,150); im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im)
    L=560; R=W-560; y=760
    k=sizecap(fn['small'],80); line(im,L,y,t['kicker'],k,fg,0.42); y+=80+150
    d.rectangle((L,y,R,y+5),fill=gr); y+=360
    f=fit(t['head'],fn['head'],(R-L)*0.93,1400,0.005); ch,_=caph(f)
    for l in t['head']: line(im,L,y,l,f,fg,0.005); y+=int(ch*1.13)
    y+=int(ch*0.55); s=sizecap(fn['small'],72)
    for l in t['sub']: line(im,L,y,l,s,fg,0.2); y+=int(72*2.05)
    y+=140; d.rectangle((L,y,R,y+5),fill=gr); y+=190
    line(im,L,y,t['foot'],sizecap(fn['small'],58),(200,200,198),0.16)
    im.save(out,quality=95)

TA={'head':["DON'T WAIT","FOR THE PERFECT","MOMENT.","TAKE THE MOMENT","AND MAKE IT","PERFECT."],'para':"The right time rarely arrives on its own. Plans grow stronger when you act on them, and confidence grows every time you keep a promise to yourself. Start small, start messy, start scared if you must, but start. Progress belongs to the people who begin before they feel ready."}
TB={'head':['STAY','HUMBLE.','WORK','HARD.'],'list':['FOCUS.','LEARN.','BUILD.','REPEAT.']}
TC={'kicker':'MINDSET','head':['SMALL WINS','EVERY','SINGLE','DAY'],'sub':['CONSISTENCY BEATS INTENSITY','WHEN NOBODY IS WATCHING.'],'foot':'PLAN. EXECUTE. IMPROVE.'}
O='/mnt/project-files/poster-gaya-etsy/sampel-4/'; os.makedirs(O,exist_ok=True)
AR=FF+'Archivo%5Bwdth,wght%5D.ttf'
gayaA(O+'A-geometri-percuma.jpg',{'head':(FF+'Jost%5Bwght%5D.ttf',[700]),'sx':0.84},TA)
gayaA(O+'A-geometri-milik.jpg',{'head':(CM+'winner-sans/WinnerSans-NarrowBold.otf',)},TA)
gayaB(O+'B-tebal-percuma.jpg',{'head':(AR,[900,62]),'sx':0.9,'small':(AR,[600,100])},TB)
gayaB(O+'B-tebal-milik.jpg',{'head':(P+'Sans/artegra_sans-condensed-900-black.otf',),'sx':0.85,'small':(CM+'winner-sans/WinnerSans-Medium.otf',)},TB)
gayaC(O+'C-gelap-percuma.jpg',{'head':(AR,[650,62]),'small':(AR,[500,100])},TC)
gayaC(O+'C-gelap-milik.jpg',{'head':(CM+'highrise/HighriseFont-Bold.otf',),'small':(CM+'winner-sans/WinnerSans-Regular.otf',)},TC)
print('ok')
