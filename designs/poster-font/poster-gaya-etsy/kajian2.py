# Kajian font: banding crop rujukan Etsy dengan calon font (milik / percuma).
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/-home-user/96360688-fd6f-55ed-b86d-29444dfc5b14/scratchpad/'
FF=S+'ff/'; P='/mnt/project-files/fonts/'; CM=P+'Sans/creative-market/'; DM=P+'Display/creative-market/'
U='/mnt/project-files/uploads/hearth/'
OUT='/mnt/project-files/poster-gaya-etsy/kajian-font/'
lab=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',26)
def ld(path,var,size):
    f=ImageFont.truetype(path,size)
    if var:
        try: f.set_variation_by_axes(var)
        except Exception as e: print('var fail',path,e)
    return f
def sheet(name,ref,crop,text,cands,h=120):
    r=Image.open(U+ref).convert('RGB').crop(crop); r=r.resize((int(r.width*1000/r.height),1000))
    rows=len(cands); Wd=1500
    im=Image.new('RGB',(r.width+Wd,max(1000,rows*(h+50)+20)),'white'); im.paste(r,(0,0)); d=ImageDraw.Draw(im)
    y=10
    for nm,(p,var) in cands:
        f=ld(p,var,100); bb=f.getbbox('H'); ch=bb[3]-bb[1]; f=ld(p,var,int(100*h*0.72/ch))
        d.text((r.width+20,y),nm,font=lab,fill=(200,0,0) if nm.startswith('M') else (0,90,200))
        d.text((r.width+20,y+28),text,font=f,fill='black'); y+=h+50
    im.save(OUT+name,quality=88); print(name)
A=[('M Atlas',(CM+'atlas/Atlas_sans.otf',None)),('M Areno',(CM+'areno/ArenoRegular.otf',None)),('M Popular Vote',(P+'Sans/popular_vote.otf',None)),
 ('M Gingerly',(P+'Sans/gingerly.otf',None)),('M Versa Versa',(P+'Sans/versa-versa.otf',None)),('M Pathfinder',(CM+'pathfinder/Pathfinder-Regular.otf',None)),
 ('M Fanatix Bold',(CM+'fanatix/Fanatix-Bold.otf',None)),('M Longreach',(P+'Sans/longreach.otf',None)),('M Winner Sans Bold',(CM+'winner-sans/WinnerSans-Bold.otf',None)),
 ('M Winner Sans NarrowBold',(CM+'winner-sans/WinnerSans-NarrowBold.otf',None)),
 ('P Jost 700',(FF+'Jost%5Bwght%5D.ttf',[700])),('P Jost 800',(FF+'Jost%5Bwght%5D.ttf',[800])),('P League Spartan 700',(FF+'LeagueSpartan%5Bwght%5D.ttf',[700])),
 ('P Outfit 700',(FF+'Outfit%5Bwght%5D.ttf',[700])),('P Montserrat 700',(FF+'Montserrat%5Bwght%5D.ttf',[700]))]
B=[('M Artegra Sans Cn Black',(P+'Sans/artegra_sans-condensed-900-black.otf',None)),('M Winner CondBlack',(CM+'winner-sans/WinnerSans-CondBlack.otf',None)),
 ('M Winner NarrowBlack',(CM+'winner-sans/WinnerSans-NarrowBlack.otf',None)),('M Winner CondExtraBold',(CM+'winner-sans/WinnerSans-CondExtraBold.otf',None)),
 ('M Highrise Bold',(CM+'highrise/HighriseFont-Bold.otf',None)),('M Fanatix Heavy',(CM+'fanatix/Fanatix-Heavy.otf',None)),('M Pure Black',(DM+'pure-black/Pure Black VMF.otf',None)),
 ('M Hockeynight',(DM+'hockeynight-sans/HockeynightSans-Bold.otf',None)),
 ('P Archivo wdth62 900',(FF+'Archivo%5Bwdth,wght%5D.ttf',[62,900])),('P Archivo wdth75 900',(FF+'Archivo%5Bwdth,wght%5D.ttf',[75,900])),
 ('P Anton',(FF+'Anton-Regular.ttf',None)),('P Roboto Cond 900',(FF+'RobotoCondensed%5Bwght%5D.ttf',[900])),('P Oswald 700',(FF+'Oswald%5Bwght%5D.ttf',[700])),('P Inter Tight 900',(FF+'InterTight%5Bwght%5D.ttf',[900]))]
C=[('M Winner CompBold',(CM+'winner-sans/WinnerSans-CompBold.otf',None)),('M Winner CompExtraBold',(CM+'winner-sans/WinnerSans-CompExtraBold.otf',None)),
 ('M Winner CondBold',(CM+'winner-sans/WinnerSans-CondBold.otf',None)),('M Winner UltraCompBold',(CM+'winner-sans/WinnerSans-UltraCompBold.otf',None)),
 ('M Highrise Regular',(CM+'highrise/HighriseFont-Regular.otf',None)),('M Highrise Bold',(CM+'highrise/HighriseFont-Bold.otf',None)),('M Highrise Condensed',(CM+'highrise/HighriseFont-Condensed.otf',None)),
 ('P Oswald 600',(FF+'Oswald%5Bwght%5D.ttf',[600])),('P Antonio 700',(FF+'Antonio%5Bwght%5D.ttf',[700])),('P Bebas Neue',(FF+'BebasNeue-Regular.ttf',None)),
 ('P League Gothic',(FF+'LeagueGothic%5Bwdth%5D.ttf',None)),('P Roboto Cond 700',(FF+'RobotoCondensed%5Bwght%5D.ttf',[700])),('P Archivo wdth62 800',(FF+'Archivo%5Bwdth,wght%5D.ttf',[62,800]))]
A2=[('P Open Sans wdth75 800',(FF+'OpenSans%5Bwdth,wght%5D.ttf',[800,75])),('P Open Sans wdth75 700',(FF+'OpenSans%5Bwdth,wght%5D.ttf',[700,75])),('P Open Sans wdth87 800',(FF+'OpenSans%5Bwdth,wght%5D.ttf',[800,87])),('M Winner NarrowBold',(CM+'winner-sans/WinnerSans-NarrowBold.otf',None)),('M Winner NarrowExtraBold',(CM+'winner-sans/WinnerSans-NarrowExtraBold.otf',None))]
B2=[('P Archivo wdth62 900',(FF+'Archivo%5Bwdth,wght%5D.ttf',[900,62])),('P Archivo wdth70 900',(FF+'Archivo%5Bwdth,wght%5D.ttf',[900,70])),('P Archivo wdth75 800',(FF+'Archivo%5Bwdth,wght%5D.ttf',[800,75])),('M Artegra Sans Cn Black',(P+'Sans/artegra_sans-condensed-900-black.otf',None)),('P Roboto Cond 900',(FF+'RobotoCondensed%5Bwght%5D.ttf',[900]))]
C2=[('P Archivo wdth62 700',(FF+'Archivo%5Bwdth,wght%5D.ttf',[700,62])),('P Archivo wdth62 600',(FF+'Archivo%5Bwdth,wght%5D.ttf',[600,62])),('P Antonio 700',(FF+'Antonio%5Bwght%5D.ttf',[700])),('M Highrise Bold',(CM+'highrise/HighriseFont-Bold.otf',None)),('M Winner CompExtraBold',(CM+'winner-sans/WinnerSans-CompExtraBold.otf',None))]
sheet('A2.jpg','9977df2a-64f9-4f2f-9309-c15fa57ab76e',(380,420,820,1100),'STARTING FROM SCRATCH,',A2)
sheet('B2.jpg','b1bf4b23-b4e0-45eb-af87-b5fe8504d284',(400,400,920,1150),'NOBODY CARES. WORK',B2)
sheet('C2.jpg','2a3efd25-98d1-45b1-ba50-94d17bdc4ffa',(500,500,920,1080),'DISCIPLINE TODAY',C2)
