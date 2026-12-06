import sys;sys.path.insert(0,'/tmp/claude-0/s/w')
from poster import *
CM=R+'Script/creative-market/';WS=R+'Sans/creative-market/winner-sans/WinnerSans-CondRegular.otf'
RC=(CM+'romantic-couple/Romantic Couple Bold.otf',440);FE=(CM+'featherly/featherly.otf',420)
BB=FR+'BebasNeue-Regular.ttf';OS=FR+'Oswald%5Bwght%5D.ttf'
Q={
'J1_rc_winner_hope':dict(script=RC,caps=(WS,125),lines=[('c','HOLD ON TO'),('s','hope'),('c','IT KNOWS THE WAY'),('c','BACK TO THE'),('s','light')]),
'J2_rc_bebas_sunday':dict(script=RC,caps=(BB,125),lines=[('s','Sunday'),('c','IS FOR SLOW'),('c','COFFEE AND'),('s','soft hearts')]),
'J3_rc_winner_love':dict(script=RC,caps=(WS,125),lines=[('c','ALL WE NEED'),('c','IS A LITTLE'),('s','love'),('c','AND A LOT OF'),('s','laughter')]),
'J4_fe_winner_wild':dict(script=FE,caps=(WS,125),sw=3,lines=[('c','STAY'),('s','curious'),('c','KEEP WANDERING'),('c','AND NEVER STOP'),('s','dreaming')]),
'J5_fe_oswald_peace':dict(script=FE,caps=(OS,85),axes=[350],sw=3,lines=[('s','Peace'),('c','BEGINS WITH'),('c','A QUIET'),('s','mind')]),
'J6_fe_bebas_grateful':dict(script=FE,caps=(BB,125),sw=3,lines=[('c','TODAY I AM'),('s','grateful'),('c','FOR THE SMALL THINGS'),('c','THAT MAKE LIFE'),('s','beautiful')]),
}
for k,v in Q.items(): poster(dict(dict(track=0.25,ov=0.03),**v),f'/tmp/claude-0/s/out4/{k}.png')
