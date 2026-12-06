import glob,os
from PIL import Image,ImageDraw,ImageFont
R='/mnt/project-files/fonts/'
fs=sorted(glob.glob(R+'Script/creative-market/*/*.[ot]tf')+glob.glob(R+'Script/*.otf')+glob.glob(R+'Handwritten/*.otf'))
fs=[f for f in fs if 'webfont' not in f.lower()]
cols=4;w=500;h=110
im=Image.new('L',(cols*w,((len(fs)+cols-1)//cols)*h),255);d=ImageDraw.Draw(im)
for i,f in enumerate(fs):
  x,y=(i%cols)*w,(i//cols)*h
  try:
    F=ImageFont.truetype(f,64);d.text((x+10,y+15),'wonderful',font=F,fill=0)
  except Exception as e: pass
  d.text((x+10,y+92),str(i)+' '+os.path.basename(f)[:40],fill=120)
im.save('/tmp/claude-0/s/w/sheet.png');print(len(fs))
for i,f in enumerate(fs):print(i,f.replace(R,''))
