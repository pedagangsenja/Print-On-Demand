# Enjin v2 gaya farmhouse: ukuran dari rujukan (4 Dis 2026)
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R='/mnt/project-files/fonts/';F='/tmp/claude-0/s/free/';CM=R+'Sans/creative-market/'
FM=R+'Script/farm_market.otf';HL=R+'Script/creative-market/heartland/Heartland.otf'
W,H=4800,7200
def fnt(p,size,ax=None):
  f=ImageFont.truetype(p,size)
  if ax: f.set_variation_by_axes(ax)
  return f
def ink(text,f,track=0,word=None,target_w=None,thin=0):
  word=word
  """render mask; caps: tracking + optional justify to target_w via word gaps"""
  words=text.split(' ')
  def wimg(w):
    ch=list(w);adv=[f.getlength(c) for c in ch];tw=int(sum(adv)+track*len(ch))+f.size*2
    im=Image.new('L',(tw,f.size*3),0);d=ImageDraw.Draw(im);x=f.size
    if track==0: d.text((x,f.size),w,font=f,fill=255)
    else:
      for c,a in zip(ch,adv): d.text((x,f.size),c,font=f,fill=255);x+=a+track
    return im
  ims=[wimg(w) for w in words]
  # common vertical crop by full line bbox
  boxes=[i.getbbox() or (0,0,1,1) for i in ims];top=min(b[1] for b in boxes);bot=max(b[3] for b in boxes)
  ims=[i.crop((b[0],top,b[2],bot)) for i,b in zip(ims,boxes)]
  gap=word if word is not None else f.getlength(' ')+track
  if target_w and len(ims)>1: gap=(target_w-sum(i.width for i in ims))/(len(ims)-1)
  w=int(sum(i.width for i in ims)+gap*(len(ims)-1));out=Image.new('L',(w,bot-top),0);x=0
  for i in ims: out.paste(i,(int(x),0));x+=i.width+gap
  if thin:
    import numpy as np;from scipy import ndimage as nd
    a=np.array(out)>127
    if thin>0: a=(nd.distance_transform_edt(a)>thin).astype('uint8')*255
    else: out=Image.fromarray(np.pad(a,int(-thin)+4).astype('uint8')*255);a=np.array(out)>127;a=(nd.distance_transform_edt(~a)<=-thin).astype('uint8')*255
    out=Image.fromarray(a).filter(ImageFilter.GaussianBlur(2)).point(lambda v:255 if v>127 else 0).filter(ImageFilter.GaussianBlur(1.2))
  return out
OM=R+'Script/creative-market/ocean-magic/Ocean Magic.otf'
XH={FM:0.436,HL:0.461,OM:0.40}
def poster(lines,S,C,out,cap_h=0.06,xr=1.35,track=0.14,pitch=2.2,justify=False,thin=0,stk=0,wg=0.55,
           sgap=0.55,fg=(38,36,34),bg=(253,252,249),cax=None,sax=None,block_w=None,maxw=0.70,maxh=0.62):
  """cap_h: tinggi huruf besar / W. sc_ratio: lebar skrip relatif (saiz skrip = sc_ratio*capsize*?)."""
  cf=fnt(C,200,cax);chh=cf.getbbox('H');k=(chh[3]-chh[1])/200
  csz=int(cap_h*W/k);cf=fnt(C,csz,cax);CH=cap_h*W
  ssz=int(xr*CH/XH.get(S,0.44));sf=fnt(S,ssz,sax)
  tw=None
  if justify: tw=max(ink(t,cf,int(csz*track),word=wg*CH).width for k_,t in lines if k_=='c')
  rend=[]
  for kd,t in lines:
    if kd=='c': im=ink(t,cf,int(csz*track),word=wg*CH,target_w=tw if (justify and len(t.split())>1) else None)
    else: im=ink(t,sf,int(stk*ssz),thin=thin*ssz/1000)
    rend.append((kd,im))
  # vertical: caps lines baseline-to-baseline pitch*CH; script spaced by sgap*CH
  ys=[];y=0
  for i,(kd,im) in enumerate(rend):
    if i:
      pk,pim=rend[i-1]
      if kd=='c' and pk=='c': y+= pitch*CH - pim.height
      else: y+= sgap*CH
    ys.append(y);y+=im.height
  bh=int(y);bw=max(im.width for _,im in rend)
  blk=Image.new('L',(bw,bh),0)
  for (kd,im),yy in zip(rend,ys): blk.paste(255,((bw-im.width)//2,int(yy)),im)
  s=min(1,maxw*W/bw,maxh*H/bh)
  if s<1: blk=blk.resize((int(bw*s),int(bh*s)),Image.LANCZOS)
  mask=Image.new('L',(W,H),0);mask.paste(blk,((W-blk.width)//2,(H-blk.height)//2))
  img=Image.new('RGB',(W,H),bg);img.paste(Image.new('RGB',(W,H),fg),(0,0),mask)
  img.save(out,dpi=(300,300));sm=img.resize((600,900),Image.LANCZOS);sm.save(out.replace('.png','_kecil.png'))
  return sm
