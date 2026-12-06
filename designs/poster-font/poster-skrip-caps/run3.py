import sys;sys.path.insert(0,'/tmp/claude-0/s/w')
from poster import *
OM=R+'Script/creative-market/ocean-magic/Ocean Magic.otf';WS=R+'Sans/creative-market/winner-sans/WinnerSans-CondRegular.otf'
base=dict(script=(OM,440),caps=(WS,125),track=0.25,sw=4,ov=0.03)
Q={
'H1_grow':[('c','KEEP'),('s','growing'),('c','EVEN WHEN'),('c','NO ONE IS'),('s','watching')],
'H2_coffee':[('s','Coffee'),('c','FIRST, THEN'),('c','WE TAKE ON'),('c','THE'),('s','world')],
'H3_slow':[('c','LIFE IS BETTER'),('c','WHEN YOU TAKE IT'),('s','slow')],
'H4_kind':[('s','Kindness'),('c','IS A LANGUAGE'),('c','EVERY HEART'),('s','understands')],
'H5_bloom':[('c','BLOOM'),('s','where'),('c','YOU ARE'),('s','planted')],
'H6_stars':[('c','YOU ARE MY'),('s','favorite'),('c','PLACE TO'),('c','COME HOME TO'),('s','always')],
}
for k,l in Q.items(): poster(dict(base,lines=l),f'/tmp/claude-0/s/out3/{k}.png')
