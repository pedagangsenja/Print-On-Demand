import sys;sys.path.insert(0,'/tmp/claude-0/s/w')
from poster2 import *
O='/mnt/project-files/poster-gaya-farmhouse/sampel-2/'
BS=F+'BarlowSemiCondensed-SemiBold.ttf';WC=CM+'winner-sans/WinnerSans-CondMedium.otf'
A=dict(cap_h=0.068,track=0.1,wg=0.75,sgap=0.2)
B=dict(cap_h=0.036,track=0.13,wg=1.1,pitch=3.0,sgap=0.5,justify=True)
fm=dict(S=FM,thin=8,stk=0.035);hl=dict(S=HL,thin=12,stk=0.02)
P=[
('A1_fm_barlow',dict(C=BS,xr=1.7,**fm,**A),[('c','EVERY'),('s','little'),('c','MOMENT WITH YOU'),('c','FEELS LIKE'),('s','home')]),
('A2_fm_winner',dict(C=WC,xr=1.7,**fm,**A),[('c','AND THEN'),('s','slowly'),('c','THE STARS LEARNED'),('c','YOUR NAME'),('s','by heart')]),
('A3_hl_barlow',dict(C=BS,xr=1.55,**hl,**A),[('c','YOU ARE'),('s','loved'),('c','MORE THAN ALL'),('c','THE FLOWERS IN'),('s','spring')]),
('B1_fm_barlow',dict(C=BS,xr=2.4,**fm,**B),[('s','someday'),('c','THE QUIET MORNINGS'),('c','YOU ARE LIVING NOW'),('c','WILL BE THE STORIES'),('s','you smile about')]),
('B2_fm_winner',dict(C=WC,xr=2.4,**fm,**B),[('s','gently'),('c','BE KIND TO THE HEART'),('c','THAT HAS CARRIED YOU'),('c','THROUGH EVERY SEASON'),('s','of your life')]),
('B3_hl_barlow',dict(C=BS,xr=2.2,**hl,**B),[('s','always'),('c','LEAVE A LITTLE ROOM'),('c','IN EVERY BUSY DAY'),('c','FOR THE SIMPLE JOY'),('s','of being here')]),
]
for k,v,l in P: poster(l,out=O+k+'.png',**v);print(k)
import glob
fs=sorted(glob.glob(O+'*_kecil.png'));sh=Image.new('RGB',(3*620,2*960),'#e9e4dc');d=ImageDraw.Draw(sh);f=ImageFont.truetype(F+'Lato-Regular.ttf',22)
for i,p in enumerate(fs):
  x,y=(i%3)*620+10,(i//3)*960+10;sh.paste(Image.open(p).convert('RGB'),(x,y));d.text((x,y+910),p.split('/')[-1].replace('_kecil.png',''),font=f,fill='#333')
sh.save(O+'senarai.jpg',quality=88)
