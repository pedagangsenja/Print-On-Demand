from PIL import Image,ImageDraw,ImageFont,ImageOps
U='/root/.claude/uploads/739632dd-8c55-5cd6-a9bc-3d6027733c58/'
CM='/mnt/project-files/fonts/Script/creative-market/'
k=1.266
refs=[('8fa0ed9a-IMG_5957.png',(355,380,585,505),'Home'),('8fa0ed9a-IMG_5957.png',(335,675,600,812),'feeling'),
('b25ac30e-IMG_5956.png',(325,395,612,492),'sometimes'),('178c451e-IMG_5958.png',(308,435,612,537),'wonderful'),
('f7fb50c1-IMG_5952.png',(330,322,598,432),'Success'),('b25ac30e-IMG_5956.png',(312,668,628,785),'of your life')]
C=[('Angelline','angelline/Angelline.otf'),('Amberlight','amberlight/Amberlight.otf'),('Beautylove','beautylove/Beautylove.otf'),
('Burning Daylight','burning-daylight/BurningDaylight-Regular.otf'),('Featherly','featherly/featherly.otf'),('Harvest','harvest/Harvest.otf'),
('HideAway','hide-away/HideAway.otf'),('Moonshine','moonshine/Moonshine.otf'),('Ocean Magic','ocean-magic/Ocean Magic.otf'),
('Olesia','olesia/Olesia-Regular.otf'),('Romantic Couple','romantic-couple/Romantic Couple.otf'),('Rosemary','rosemary/Rosemary-Regular.otf'),
('Strangelove Pen','strangelove/StrangelovePen.otf'),('Strangelove Pen Bold','strangelove/StrangelovePenBold.otf'),('Victoria Script','victoria-script/Victoria Script.ttf'),('Claudia','claudia/Claudia.otf')]
CW,RH=300,120
def fit(im):
  im=im.crop(ImageOps.invert(im).getbbox()) if ImageOps.invert(im).getbbox() else im
  s=min((CW-16)/im.width,(RH-16)/im.height);im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.LANCZOS)
  c=Image.new('L',(CW,RH),255);c.paste(im,((CW-im.width)//2,(RH-im.height)//2));return c
def ref(f,b,_):
  im=Image.open(U+f).convert('L').crop(tuple(int(v*k) for v in b))
  im=im.point(lambda p:0 if p<110 else 255);return fit(im)
def rend(p,t):
  F=ImageFont.truetype(CM+p,200);im=Image.new('L',(2000,700),255);ImageDraw.Draw(im).text((100,200),t,font=F,fill=0);return fit(im)
LW=190;rows=[('RUJUKAN',[ref(*r) for r in refs])]+[(n,[rend(p,r[2]) for r in refs]) for n,p in C]
out=Image.new('L',(LW+CW*len(refs),RH*len(rows)),255);d=ImageDraw.Draw(out)
try: lf=ImageFont.truetype('/tmp/claude-0/s/free/Oswald%5Bwght%5D.ttf',24)
except: lf=None
for i,(n,cells) in enumerate(rows):
  d.text((8,i*RH+45),f'{i}. {n}' if i else n,font=lf,fill=0)
  for j,c in enumerate(cells): out.paste(c,(LW+j*CW,i*RH))
  d.line((0,i*RH,out.width,i*RH),fill=200)
out.save('/tmp/claude-0/s/banding.png');print(out.size)
