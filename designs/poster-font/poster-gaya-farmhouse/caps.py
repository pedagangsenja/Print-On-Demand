import sys;sys.path.insert(0,'/tmp/claude-0/s/w')
from poster import *
from PIL import Image,ImageDraw,ImageFont
F='/tmp/claude-0/s/free/';CM=R+'Sans/creative-market/'
C=[('REF',None,None),
('Montserrat 400 (OFL)',F+'Montserrat.ttf',[400]),('Montserrat 500 (OFL)',F+'Montserrat.ttf',[500]),
('Poppins Regular (OFL)',F+'Poppins-Regular.ttf',None),('Josefin Sans 400 (OFL)',F+'JosefinSans.ttf',[400]),
('Raleway 500 (OFL)',F+'Raleway.ttf',[500]),('Quicksand 500 (OFL)',F+'Quicksand.ttf',[500]),('Work Sans 400 (OFL)',F+'WorkSans.ttf',[400]),
('Winner Sans Regular (milik)',CM+'winner-sans/WinnerSans-Regular.otf',None),('Winner Sans Light (milik)',CM+'winner-sans/WinnerSans-Light.otf',None),
('Novecento Wide Book (milik)',R+'Sans/Novecentowide-Book.otf',None),('Fanatix Light (milik)',CM+'fanatix/Fanatix-Light.otf',None),
('Areno Regular (milik)',CM+'areno/ArenoRegular.otf',None),('Atlas Sans (milik)',CM+'atlas/Atlas_sans.otf',None),('Pathfinder (milik)',CM+'pathfinder/Pathfinder-Regular.otf',None)]
ref=Image.open('/root/.claude/uploads/3ffcaf33-5ff9-54c8-b795-0d827aad3c94/8943fdbb-image.png').convert('L').crop((72,92,160,125))
ref=ref.resize((ref.width*8,ref.height*8),Image.LANCZOS)
rows=[]
lab=ImageFont.truetype(F+'Lato-Regular.ttf',34)
for name,p,ax in C:
  if p is None: im=ref
  else:
    f=font(p,120,ax);a=line_img('LIFE IS NOW',f,int(120*0.2));b=line_img("YOU'RE IN THE",f,int(120*0.2))
    im=Image.new('L',(max(a.width,b.width)+40,a.height+b.height+70),0);im.paste(a,((im.width-a.width)//2,10));im.paste(b,((im.width-b.width)//2,a.height+60))
    im=Image.eval(im,lambda v:255-v)
  rows.append((name,im))
w=max(i.width for _,i in rows)+40;sh=Image.new('L',(w,sum(i.height+70 for _,i in rows)),255);d=ImageDraw.Draw(sh);y=0
for n,i in rows: d.text((20,y+5),n,font=lab,fill=90);sh.paste(i,(20,y+50));y+=i.height+70
sh=sh.resize((sh.width*3//5,sh.height*3//5),Image.LANCZOS);sh.save('/tmp/claude-0/s/out/caps.png');print(sh.size)
