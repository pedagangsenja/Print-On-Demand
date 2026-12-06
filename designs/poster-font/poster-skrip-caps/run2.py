import sys;sys.path.insert(0,'/tmp/claude-0/s/w')
from poster import *
OM=R+'Script/creative-market/ocean-magic/Ocean Magic.otf';WS=R+'Sans/creative-market/winner-sans/WinnerSans-CondRegular.otf'
base=dict(script=(OM,440),caps=(WS,125),track=0.25,sw=4,ov=0.03)
Q={
'G1_home':[('s','Home'),('c','IS WHERE THE'),('c','HEART LEARNS'),('c','TO'),('s','rest')],
'G2_breathe':[('c','JUST'),('s','breathe'),('c','YOU ARE DOING'),('c','BETTER THAN'),('c','YOU THINK')],
'G3_little':[('c','ENJOY THE'),('s','little'),('c','THINGS, ONE DAY'),('c','YOU WILL SEE THEY'),('c','WERE THE'),('s','big things')],
'G4_brave':[('s','Brave'),('c','IS NOT THE ABSENCE'),('c','OF FEAR, IT IS'),('c','MOVING FORWARD'),('s','anyway')],
'G5_together':[('c','AND SO'),('s','together'),('c','WE BUILT A'),('s','life we love')],
'G6_kitchen':[('c','GATHER'),('s','here'),('c','WITH GRATEFUL HEARTS'),('c','AND FULL'),('s','bellies')],
}
for k,l in Q.items(): poster(dict(base,lines=l),f'/tmp/claude-0/s/out2/{k}.png');print(k)
