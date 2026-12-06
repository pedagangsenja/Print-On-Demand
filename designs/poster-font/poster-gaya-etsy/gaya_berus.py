# Gaya D: skrip berus tebal, saiz bercampur, tengah, senget naik, garis swash (rujukan Etsy "Why fit in", 4 Dis 2026).
import os,math
from PIL import Image,ImageDraw,ImageFont
P='/mnt/project-files/fonts/Script/creative-market/'
FF='/tmp/claude-0/-home-user/96360688-fd6f-55ed-b86d-29444dfc5b14/scratchpad/ff/'
W,H=4800,7200
SZ={'L':1050,'M':470,'S':250}
def render(text,font,stroke=0):
    b=font.getbbox(text,stroke_width=stroke); w,h=b[2]-b[0],b[3]-b[1]
    m=Image.new('L',(w+40,h+40),0); ImageDraw.Draw(m).text((20-b[0],20-b[1]),text,font=font,fill=255,stroke_width=stroke,stroke_fill=255)
    return m
def swash(w,th):
    m=Image.new('L',(w+200,th*4),0); d=ImageDraw.Draw(m); n=200
    for i in range(n+1):
        t=i/n; x=100+t*w; y=th*2+math.sin(t*math.pi)*-th*1.4-(t-0.5)*th*1.2
        r=th*0.5*math.sin(math.pi*min(1,t*1.15))**0.6+2
        d.ellipse((x-r,y-r,x+r,y+r),fill=255)
    return m
def poster(out,fontpath,lines,stroke_k=0.012,lead=0.78,rot=6,offs=None):
    canvas=Image.new('L',(W*2,H*2),0)
    ims=[]
    for i,(t,role) in enumerate(lines):
        f=ImageFont.truetype(fontpath,SZ[role]); ims.append(render(t,f,int(SZ[role]*stroke_k)))
    # skala supaya lebar maks ~ 0.78 W
    sc=min(1.0,W*0.74/max(m.width for m in ims))
    ims=[m.resize((int(m.width*sc),int(m.height*sc)),Image.LANCZOS) for m in ims]
    y=0; placed=[]; prev=None
    for i,m in enumerate(ims):
        dx=(offs[i] if offs else 0)*W
        if prev is not None: y+=prev.height-int(0.16*min(prev.height,m.height))
        placed.append((m,dx,y)); prev=m
    y=placed[-1][2]
    bw=max(m.width for m in ims); block=Image.new('L',(bw+800,y+ims[-1].height+600),0)
    for m,dx,yy in placed: block.paste(m,(int((block.width-m.width)/2+dx),yy),m)
    sw=swash(int(bw*0.62),int(SZ['M']*sc*0.16)); block.paste(sw,(int((block.width-sw.width)/2+bw*0.03),y+ims[-1].height-int(ims[-1].height*0.12)),sw)
    block=block.rotate(rot,resample=Image.BICUBIC,expand=True)
    bb=block.getbbox(); block=block.crop(bb)
    s=min(W*0.80/block.width,H*0.80/block.height); block=block.resize((int(block.width*s),int(block.height*s)),Image.LANCZOS)
    im=Image.new('RGB',(W,H),(250,250,248)); im.paste(Image.new('RGB',block.size,(18,18,18)),((W-block.width)//2,(H-block.height)//2),block)
    im.save(out,quality=95)
O='/mnt/project-files/poster-gaya-etsy/sampel-6/'
T1=[('Born','L'),('to be','S'),('real, not','M'),('to be','M'),('Perfect','L')]
OF1=[-0.02,0.04,0,-0.03,0.02]
F={'hillda':P+'hillda/Hillda.otf','samuella':P+'samuella-script/Samuella Script.otf','nativeland':P+'native-land/Native Land.otf','alisandra':P+'alisandra-script/Alisandra.otf','kaushan-percuma':FF+'KaushanScript-Regular.ttf','mrdafoe-percuma':FF+'MrDafoe-Regular.ttf'}
for k,p in F.items(): poster(O+'D-born-%s.jpg'%k,p,T1,offs=OF1)
T2=[('Do','L'),('more of','S'),('what makes','M'),('you','M'),('Happy','L')]
T3=[('Life','L'),('is too short','S'),('to wait for','M'),('the right','M'),('Moment','L')]
for k in ['kaushan-percuma','hillda','nativeland']:
    poster(O+'D-happy-%s.jpg'%k,F[k],T2,offs=[-0.03,0.05,0,0.03,0.0])
    poster(O+'D-life-%s.jpg'%k,F[k],T3,offs=[-0.02,0.05,0,-0.02,0.0])
print('ok')
