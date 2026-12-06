import sys
from PIL import Image,ImageDraw,ImageFont
R='/mnt/project-files/fonts/';FR='/tmp/claude-0/s/free/'
W,H=4800,7200  # 16x24 in @300dpi (2:3)
def font(p,size,axes=None):
  f=ImageFont.truetype(p,size)
  if axes: f.set_variation_by_axes(axes)
  return f
def line_img(text,f,track,sw=0):
  # draw char by char with tracking, crop to ink
  chars=list(text);adv=[f.getlength(c) for c in chars]
  tw=int(sum(adv)+track*(len(chars)-1))+f.size*2;th=f.size*3
  im=Image.new('L',(tw,th),0);d=ImageDraw.Draw(im);x=f.size
  if track==0: d.text((x,f.size),text,font=f,fill=255,stroke_width=sw,stroke_fill=255)
  else:
    for c,a in zip(chars,adv): d.text((x,f.size),c,font=f,fill=255);x+=a+track
  return im.crop(im.getbbox())
def poster(spec,out):
  S,sz=spec['script'];C,cz=spec['caps'];ax=spec.get('axes')
  imgs=[]
  for kind,t in spec['lines']:
    if kind=='s': imgs.append(('s',line_img(t,font(S,sz),0,spec.get('sw',0))))
    else: imgs.append(('c',line_img(t,font(C,cz,ax),int(cz*spec.get('track',0.25)))))
  gapc=int(cz*spec.get('lead',0.9)); ov=spec.get('ov',0.12)
  ys=[];y=0
  for i,(k,im) in enumerate(imgs):
    if i:
      pk=imgs[i-1][0]
      g=gapc if (k=='c' and pk=='c') else -int(ov*im.height if k=='s' else ov*imgs[i-1][1].height)+gapc//2
      y+=g
    ys.append(y);y+=im.height
  bw=max(im.width for _,im in imgs);bh=y
  block=Image.new('L',(bw,bh),0)
  for (k,im),yy in zip(imgs,ys): block.paste(255,((bw-im.width)//2,yy),im) if False else block.paste(Image.composite(Image.new('L',im.size,255),block.crop(((bw-im.width)//2,yy,(bw-im.width)//2+im.width,yy+im.height)),im),((bw-im.width)//2,yy))
  mw,mh=W*0.70,H*0.62;s=min(mw/bw,mh/bh);block=block.resize((int(bw*s),int(bh*s)),Image.LANCZOS)
  canvas=Image.new('L',(W,H),255)
  canvas.paste(0,((W-block.width)//2,(H-block.height)//2-int(H*0.01)),block)
  canvas.save(out,dpi=(300,300))
  canvas.resize((600,900),Image.LANCZOS).save(out.replace('.png','_kecil.png'))
