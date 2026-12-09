import json
from PIL import Image, ImageDraw, ImageFont, ImageChops
import numpy as np
F='/mnt/project-files/fonts/'
ref=Image.open('/mnt/user-data/uploads/9f353f83-image.png').convert('L')
W=377
SANS={'POP':'Sans/ofl/poppins/Poppins-SemiBold.ttf','FIG':'Sans/ofl/figtree/Figtree-700.ttf','OUT':'Sans/ofl/outfit/Outfit-600.ttf','JAK':'Sans/ofl/plusjakartasans/PlusJakartaSans-700.ttf'}
SKR={'BRR':'Script/designbundles/BetterRattler/BetterRattlerRough-Regular.otf','HAL':'Script/designbundles/Hallelujah Brush/Hallelujah Brush.otf','STY':'Script/designbundles/Styledeep Brush Typeface/Styledeep Brush Typeface.otf','KRE':'Script/designbundles/Kreakers Brush/Kreakers.otf'}
def fit(path,text,targetw,S=400):
    f=ImageFont.truetype(F+path,S); bb=f.getbbox(text,anchor='ls'); return S*targetw/(bb[2]-bb[0])
out={}; tiles=[]
for sk,sp in SANS.items():
  for ck,cp in SKR.items():
    s1=fit(sp,'wondershare',327); f1=ImageFont.truetype(F+sp,round(s1))
    s2=fit(cp,'Creativity simplified!',299); f2=ImageFont.truetype(F+cp,round(s2))
    b1=f1.getbbox('wondershare',anchor='ls'); b2=f2.getbbox('Creativity simplified!',anchor='ls')
    capH=-f1.getbbox('H',anchor='ls')[1]
    bl2=91-b2[1]  # ink top 91
    im=Image.new('L',(W,163),0);d=ImageDraw.Draw(im)
    d.text((26-b1[0],51),'wondershare',font=f1,fill=255,anchor='ls')
    d.text((33-b2[0],bl2),'Creativity simplified!',font=f2,fill=255,anchor='ls')
    rgb=Image.merge('RGB',(ref,im,im)).point(lambda v:v)
    # red = ref only, cyan = ours only, white = both
    tiles.append((sk+'+'+ck,rgb))
    out[sk+'+'+ck]=dict(asc_px=-b1[1],capH=capH,word_sz=round(s1),scr_sz=round(s2),saiz_unit=round(s2/capH,3),dasar=round((bl2-51)/capH,3),scr_x0=33,word_x0=26,scr_w=299,word_w=327,scr_inktop=-b2[1],scr_desc=b2[3])
json.dump(out,open('/home/user/bs/kalib.json','w'),indent=1)
sheet=Image.new('RGB',(W*4,180*4),'gray');d=ImageDraw.Draw(sheet)
for i,(n,t) in enumerate(tiles):
    sheet.paste(t,((i%4)*W,(i//4)*180)); d.text(((i%4)*W+5,(i//4)*180+164),n,fill='yellow')
sheet.resize((W*4*2//2*1,180*4)).save('/home/user/bs/kalib.jpg',quality=90)
for k,v in out.items(): print(k,v)
