from PIL import Image, ImageDraw, ImageFont
import numpy as np
F='/mnt/project-files/fonts/'
ref=np.array(Image.open('/mnt/user-data/uploads/9f353f83-image.png').convert('L'))>110
c=[('Poppins-SemiBold','Sans/ofl/poppins/Poppins-SemiBold.ttf'),('Poppins-Medium','Sans/ofl/poppins/Poppins-Medium.ttf')]
import glob
for p in sorted(glob.glob(F+'Sans/ofl/*/*-[67]00.ttf')): c.append((p.split('/')[-1],p))
c.append(('Neos-Bold','Sans/little big bundle/Neos/Neos-Bold.ttf'))
for n,p in c:
  best=(0,0)
  for sx in np.linspace(0.85,1.15,13):
    f=ImageFont.truetype(p if p.startswith('/') else F+p,200)
    bb=f.getbbox('wondershare',anchor='ls')
    im=Image.new('L',(bb[2]-bb[0]+4,bb[3]-bb[1]+4),0);ImageDraw.Draw(im).text((2-bb[0],2-bb[1]),'wondershare',font=f,fill=255,anchor='ls')
    im=im.crop(im.getbbox()).resize((int(328*sx),44))  # height fixed to ref band 8..51
    a=np.zeros_like(ref);w=min(im.width,377-26);a[8:52,26:26+w]=np.array(im)[:, :w]>110
    r=ref[0:60]; o=a[0:60]
    iou=(r&o).sum()/(r|o).sum(); best=max(best,(iou,sx))
  print(f'{n:28s} iou={best[0]:.3f} skala_lebar={best[1]:.3f}')
