import sys;sys.path.insert(0,'/tmp/claude-0/s/w')
from poster2 import *
L1=[('c','HOW'),('s','wonderful'),('c','LIFE IS NOW'),('c',"YOU'RE IN THE"),('s','world')]
L2=[('s','sometimes'),('c','THE SMALLEST STEP IN THE'),('c','RIGHT DIRECTION ENDS UP'),('c','BEING THE BIGGEST STEP'),('s','of your life')]
U='/root/.claude/uploads/3ffcaf33-5ff9-54c8-b795-0d827aad3c94/'
r1=Image.open(U+'8943fdbb-image.png').convert('RGB').crop((52,23,181,204)).resize((600,842),Image.LANCZOS)
r2=Image.open(U+'528bab77-image.png').convert('RGB').crop((26,26,150,206)).resize((600,871),Image.LANCZOS).crop((0,0,600,842))
BS=F+'BarlowSemiCondensed-SemiBold.ttf'
A=dict(cap_h=0.068,track=0.1,wg=0.75,sgap=0.2)
V=[('Rujukan 1',r1),('FM nipis + Barlow SC SB',dict(L=L1,S=FM,C=BS,thin=8,stk=0.035,xr=1.7,**A)),('HL nipis + Barlow SC SB',dict(L=L1,S=HL,C=BS,thin=12,stk=0.02,xr=1.55,**A)),
('Rujukan 2',r2),('FM nipis, caps justify',dict(L=L2,S=FM,C=BS,thin=8,stk=0.035,xr=1.9,cap_h=0.05,wg=0.6,pitch=3.0,track=0.15,sgap=0.35,justify=True)),
('HL nipis, caps justify',dict(L=L2,S=HL,C=BS,thin=12,stk=0.02,xr=1.7,cap_h=0.05,wg=0.6,pitch=3.0,track=0.15,sgap=0.35,justify=True))]
ims=[]
for n,v in V:
  if isinstance(v,dict): L=v.pop('L');v=poster(L,out='/tmp/claude-0/s/out/r.png',**v).crop((0,29,600,871))
  ims.append((n,v))
sh=Image.new('RGB',(3*620,2*900),'#ddd');d=ImageDraw.Draw(sh);lf=ImageFont.truetype(F+'Lato-Regular.ttf',24)
for i,(n,im) in enumerate(ims):
  x,y=(i%3)*620+10,(i//3)*900+10;sh.paste(im,(x,y));d.text((x,y+848),n,font=lf,fill='#222')
sh.save(sys.argv[1],quality=88)
