import sys;sys.path.insert(0,'/tmp/claude-0/s/w')
from poster import *
CM=R+'Script/creative-market/';SA=R+'Sans/creative-market/'
specs={
'S1_angelline_highrise':dict(script=(CM+'angelline/Angelline.otf',420),caps=(SA+'highrise/HighriseFont-Regular.otf',165),track=0.3,ov=0.04,
  lines=[('c','SLOW'),('s','mornings'),('c','COFFEE IN HAND'),('c','AND A HEART FULL OF'),('s','gratitude')]),
'S2_olesia_winnercondlight':dict(script=(CM+'olesia/Olesia-Regular.otf',420),caps=(SA+'winner-sans/WinnerSans-CondLight.otf',130),
  lines=[('c','YOU ARE'),('s','enough'),('c','JUST AS YOU ARE'),('c','RIGHT HERE'),('s','right now')]),
'S3_strangelovepen_oswald':dict(script=(CM+'strangelove/StrangelovePen.otf',380),caps=(FR+'Oswald%5Bwght%5D.ttf',120),axes=[300],
  lines=[('s','Dream'),('c','BIG, WORK HARD,'),('c','STAY HUMBLE AND'),('c','ENJOY THE'),('s','journey')]),
'S4_oceanmagic_josefin':dict(script=(CM+'ocean-magic/Ocean Magic.otf',560),ov=0.0,caps=(FR+'JosefinSans%5Bwght%5D.ttf',115),axes=[400],track=0.3,
  lines=[('c','BE'),('s','kind'),('c','TO YOURSELF'),('c','AND TO EVERYONE'),('c','YOU MEET')]),
'S5_romanticcouple_bebas':dict(script=(CM+'romantic-couple/Romantic Couple.otf',420),caps=(FR+'BebasNeue-Regular.ttf',130),
  lines=[('s','Home'),('c','IS WHERE OUR STORY'),('c','BEGINS AND LOVE'),('c','NEVER'),('s','ends')]),
'S6_burningdaylight_winnercomp':dict(script=(CM+'burning-daylight/BurningDaylight-Regular.otf',420),caps=(SA+'winner-sans/WinnerSans-CompRegular.otf',140),
  lines=[('c','THIS IS OUR'),('s','happy'),('s','place')]),
}
for k,v in specs.items(): poster(v,f'/tmp/claude-0/s/out/{k}.png');print(k)
