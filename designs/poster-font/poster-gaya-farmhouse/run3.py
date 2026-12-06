import sys;sys.path.insert(0,'/tmp/claude-0/s/w')
from poster2 import *
O='/mnt/project-files/poster-gaya-farmhouse/sampel-3/'
BS=F+'BarlowSemiCondensed-SemiBold.ttf'
A=dict(cap_h=0.068,track=0.1,wg=0.75,sgap=0.05)
B=dict(cap_h=0.036,track=0.13,wg=1.1,pitch=3.0,sgap=0.35,justify=True)
om=dict(S=OM,C=BS,thin=-5)
P=[
('A1',dict(xr=1.35,**om,**A),[('c','EVERY'),('s','little'),('c','MOMENT WITH YOU'),('c','FEELS LIKE'),('s','home')]),
('A2',dict(xr=1.35,**om,**A),[('c','AND THEN'),('s','slowly'),('c','THE STARS LEARNED'),('c','YOUR NAME'),('s','by heart')]),
('A3',dict(xr=1.35,**om,**A),[('c','YOU ARE'),('s','loved'),('c','MORE THAN ALL'),('c','THE FLOWERS IN'),('s','spring')]),
('B1',dict(xr=1.9,**om,**B),[('s','someday'),('c','THE QUIET MORNINGS'),('c','YOU ARE LIVING NOW'),('c','WILL BE THE STORIES'),('s','you smile about')]),
('B2',dict(xr=1.9,**om,**B),[('s','gently'),('c','BE KIND TO THE HEART'),('c','THAT HAS CARRIED YOU'),('c','THROUGH EVERY SEASON'),('s','of your life')]),
('B3',dict(xr=1.9,**om,**B),[('s','always'),('c','LEAVE A LITTLE ROOM'),('c','IN EVERY BUSY DAY'),('c','FOR THE SIMPLE JOY'),('s','of being here')]),
]
for k,v,l in P: poster(l,out=O+k+'_oceanmagic_barlow.png',**v)
import glob
fs=sorted(glob.glob(O+'*_kecil.png'));sh=Image.new('RGB',(3*620,2*960),'#e9e4dc');d=ImageDraw.Draw(sh);f=ImageFont.truetype(F+'Lato-Regular.ttf',22)
for i,p in enumerate(fs):
  x,y=(i%3)*620+10,(i//3)*960+10;sh.paste(Image.open(p).convert('RGB'),(x,y));d.text((x,y+910),p.split('/')[-1].replace('_kecil.png',''),font=f,fill='#333')
sh.save(O+'senarai.jpg',quality=88)
