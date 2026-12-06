from PIL import Image,ImageDraw,ImageFont,ImageOps
U='/root/.claude/uploads/739632dd-8c55-5cd6-a9bc-3d6027733c58/';R='/mnt/project-files/fonts/Sans/';FR='/tmp/claude-0/s/free/'
k=1.266
refs=[('8fa0ed9a-IMG_5957.png',(385,565,545,610),'A PLACE'),('b25ac30e-IMG_5956.png',(292,570,632,605),'RIGHT DIRECTION ENDS UP'),
('f7fb50c1-IMG_5952.png',(292,495,635,532),'WHEN EVERY DAY YOU'),('178c451e-IMG_5958.png',(340,550,580,590),'LIFE IS NOW')]
C=[('Highrise Regular',R+'creative-market/highrise/HighriseFont-Regular.otf',None),('Highrise Condensed',R+'creative-market/highrise/HighriseFont-Condensed.otf',None),
('Winner Sans Cond Regular',R+'creative-market/winner-sans/WinnerSans-CondRegular.otf',None),('Winner Sans Cond Medium',R+'creative-market/winner-sans/WinnerSans-CondMedium.otf',None),
('Winner Sans Narrow Regular',R+'creative-market/winner-sans/WinnerSans-NarrowRegular.otf',None),('Winner Sans Comp Regular',R+'creative-market/winner-sans/WinnerSans-CompRegular.otf',None),
('Pointbreak',R+'creative-market/pointbreak/POINTBREAK_OTF.otf',None),('Pathfinder',R+'creative-market/pathfinder/Pathfinder-Regular.otf',None),
('Atlas Sans',R+'creative-market/atlas/Atlas_sans.otf',None),('Longreach',R+'longreach.otf',None),('Gingerly',R+'gingerly.otf',None),
('Popular Vote',R+'popular_vote.otf',None),
('Bebas Neue (free)',FR+'BebasNeue-Regular.ttf',None),('Oswald Regular (free)',FR+'Oswald%5Bwght%5D.ttf',[400]),('Oswald Light (free)',FR+'Oswald%5Bwght%5D.ttf',[300]),
('Antonio Regular (free)',FR+'Antonio%5Bwght%5D.ttf',[400]),('League Gothic (free)',FR+'LeagueGothic%5Bwdth%5D.ttf',None)]
CW,RH=440,80
def fit(im):
  b=ImageOps.invert(im).getbbox();im=im.crop(b) if b else im
  s=min((CW-16)/im.width,(RH-20)/im.height);im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.LANCZOS)
  c=Image.new('L',(CW,RH),255);c.paste(im,((CW-im.width)//2,(RH-im.height)//2));return c
def ref(f,b,_):
  im=Image.open(U+f).convert('L').crop(tuple(int(v*k) for v in b));return fit(im.point(lambda p:0 if p<110 else 255))
def rend(p,ax,t):
  F=ImageFont.truetype(p,160)
  if ax: F.set_variation_by_axes(ax)
  im=Image.new('L',(4000,500),255);d=ImageDraw.Draw(im);x=100;tr=160*0.22
  for ch in t: d.text((x,150),ch,font=F,fill=0);x+=F.getlength(ch)+tr
  return fit(im)
LW=250;rows=[('RUJUKAN',[ref(*r) for r in refs])]+[(n,[rend(p,a,r[2]) for r in refs]) for n,p,a in C]
out=Image.new('L',(LW+CW*len(refs),RH*len(rows)),255);d=ImageDraw.Draw(out);lf=ImageFont.truetype(FR+'Oswald%5Bwght%5D.ttf',22)
for i,(n,cells) in enumerate(rows):
  d.text((8,i*RH+25),f'{i}. {n}' if i else n,font=lf,fill=0)
  for j,c in enumerate(cells): out.paste(c,(LW+j*CW,i*RH))
  d.line((0,i*RH,out.width,i*RH),fill=200)
out.save('/tmp/claude-0/s/banding_caps.png');print(out.size)
