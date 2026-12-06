# Gaya D v2: tiru susunan rujukan "Why fit in" lebih rapat (4 Dis 2026). Tiada putaran blok; baris bertindih; garis berus kering.
import json,math,random,os
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/-home-user/96360688-fd6f-55ed-b86d-29444dfc5b14/scratchpad/'
W,H=4800,7200
SZ={'XL':1200,'L':1000,'M':620,'S':300}
def ink(text,f,stroke):
    b=f.getbbox(text,stroke_width=stroke); m=Image.new('L',(b[2]-b[0]+40,b[3]-b[1]+40),0)
    ImageDraw.Draw(m).text((20-b[0],20-b[1]),text,font=f,fill=255,stroke_width=stroke,stroke_fill=255); return m.crop(m.getbbox())
def brush_line(w,th,seed=3):
    random.seed(seed); m=Image.new('L',(w,th*3),0); d=ImageDraw.Draw(m)
    top=[];bot=[]
    for i in range(101):
        t=i/100; x=t*w; yc=th*1.6-t*th*0.7-math.sin(t*math.pi)*th*0.25
        r=th*0.5*(min(1,t*3)**0.7)*(1-max(0,t-0.85)/0.15*0.85)
        top.append((x,yc-r)); bot.append((x,yc+r))
    d.polygon(top+bot[::-1],fill=255)
    for k in range(9):  # calar berus kering di hujung
        y=th*1.6-th*0.5+random.random()*th; x0=random.choice([0,w*0.75])+random.random()*w*0.1
        d.line((x0,y,x0+w*(0.08+random.random()*0.15),y-th*0.1),fill=0,width=max(2,th//18))
    return m
def poster(out,font,lines,offs,stroke_k=0.01,ov=0.2,rot=2):
    ims=[ink(t,ImageFont.truetype(font,SZ[r]),int(SZ[r]*stroke_k)) for t,r in lines]
    y=0; pl=[]
    for i,m in enumerate(ims):
        if i: y+=ims[i-1].height-int(ov*min(ims[i-1].height,m.height))
        pl.append((m,offs[i],y))
    bw=max(m.width for m in ims); B=Image.new('L',(bw*2,y+ims[-1].height+600),0)
    for m,dx,yy in pl: B.paste(m,(int((B.width-m.width)/2+dx*bw),yy),m)
    ul=brush_line(int(bw*0.78),int(SZ['M']*0.17)); B.paste(ul,(int((B.width-ul.width)/2),y+ims[-1].height+20),ul)
    if rot: B=B.rotate(rot,resample=Image.BICUBIC,expand=True)
    B=B.crop(B.getbbox()); s=min(W*0.76/B.width,H*0.80/B.height); B=B.resize((int(B.width*s),int(B.height*s)),Image.LANCZOS)
    im=Image.new('RGB',(W,H),(250,250,248)); im.paste(Image.new('RGB',B.size,(17,17,17)),((W-B.width)//2,(H-B.height)//2),B); im.save(out,quality=93)
if __name__=='__main__':
    d={r['nama']:'/mnt/project-files/'+r['fail'] for r in json.load(open('/mnt/project-files/fonts/senarai.json'))}
    F={'nativeland':d['Native Land'],'claudia':d['Claudia'],'hazelnut':d['Hazelnut'],'kaushan-percuma':S+'ff/KaushanScript-Regular.ttf'}
    KAJ=[('Why','L'),('fit in','S'),('when you','M'),('were born to','M'),('Stand','XL'),('out?','L')]
    OFF=[0.0,0.03,0.04,0.0,-0.02,0.08]
    O='/mnt/project-files/poster-gaya-etsy/kajian-font/D-replika/'; os.makedirs(O,exist_ok=True)
    for k,p in F.items(): poster(O+'%s.jpg'%k,p,KAJ,OFF)
    from PIL import Image as I
    ref=I.open('/mnt/project-files/uploads/hearth/81da0448-854b-48e5-9f34-ebd3f201bd20').convert('RGB').crop((440,340,920,1080)).resize((480,740))
    t=I.new('RGB',(480*5,740),'white'); t.paste(ref,(0,0)); ImageDraw.Draw(t).text((10,10),'RUJUKAN',fill='red',font=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',30))
    for i,k in enumerate(F):
        im=I.open(O+k+'.jpg'); im.thumbnail((480,740)); j=i+1; t.paste(im,(j*480,0)); ImageDraw.Draw(t).text((j*480+10,10),k,fill='red',font=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',30))
    t.save('/mnt/project-files/poster-gaya-etsy/kajian-font/D-replika-banding.jpg',quality=88); print('ok')
