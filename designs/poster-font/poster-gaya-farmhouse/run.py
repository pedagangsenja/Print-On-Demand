import sys;sys.path.insert(0,'/tmp/claude-0/s/w')
from poster import *
F='/tmp/claude-0/s/free/';CM=R+'Sans/creative-market/'
FM=R+'Script/farm_market.otf';HL=R+'Script/creative-market/heartland/Heartland.otf'
O='/mnt/project-files/poster-gaya-farmhouse/sampel-1/'
P=[
('1_farm_josefin',dict(script=(FM,420),caps=(F+'JosefinSans.ttf',120),axes=[500]),[('c','EVERY'),('s','morning'),('c','IS A QUIET CHANCE'),('c','TO BEGIN AGAIN'),('c','WITH A'),('s','grateful heart')]),
('2_farm_winnernarrow',dict(script=(FM,420),caps=(CM+'winner-sans/WinnerSans-NarrowRegular.otf',125)),[('s','Slowly'),('c','THE LITTLE THINGS'),('c','WE DO EACH DAY'),('c','BECOME THE STORY'),('s','we love most')]),
('3_farm_fanatix',dict(script=(FM,420),caps=(CM+'fanatix/Fanatix-Medium.otf',125)),[('c','HOME IS'),('s','wherever'),('c','WE LAUGH TOGETHER'),('c','AND LEAVE THE'),('s','porch light on')]),
('4_heart_poppins',dict(script=(HL,400),caps=(F+'Poppins-Regular.ttf',115)),[('s','Bloom'),('c','RIGHT WHERE YOU'),('c','ARE PLANTED AND'),('c','LET THE SEASONS'),('s','do their work')]),
('5_heart_montserrat',dict(script=(HL,400),caps=(F+'Montserrat.ttf',115),axes=[500]),[('c','THIS KITCHEN IS'),('c','SEASONED WITH'),('s','love'),('c','AND SERVED WITH'),('s','a little laughter')]),
('6_heart_winnernarrow',dict(script=(HL,400),caps=(CM+'winner-sans/WinnerSans-NarrowMedium.otf',125)),[('s','Today'),('c','I CHOOSE PEACE OVER'),('c','PERFECT AND JOY'),('c','OVER'),('s','hurry')]),
]
for k,b,l in P:
  poster(dict(b,track=0.22,ov=0.05,lead=0.85,lines=l),O+k+'.png');print(k)
