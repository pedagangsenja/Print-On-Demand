# Banding perkataan rujukan "Why fit in" dengan font calon (4 Dis 2026)
import json
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/-home-user/96360688-fd6f-55ed-b86d-29444dfc5b14/scratchpad/'
OUT='/mnt/project-files/poster-gaya-etsy/kajian-font/'
d={r['nama']:'/mnt/project-files/'+r['fail'] for r in json.load(open('/mnt/project-files/fonts/senarai.json'))}
names=['Samuella Script','Alisandra Script','Hillda','Khadija','Native Land','Sugar Cane','Rusty Cola','Tristan Brush','Home Brush','Hazelnut','Northshire Script','Joella','Love Sania','Blueberry','Austtin','Addictype','Rissa','Claudia','Signorita','Helena','Karla Script']
C=[(n,d[n]) for n in names if n in d]+[('P Mr Dafoe',S+'ff/MrDafoe-Regular.ttf'),('P Kaushan',S+'ff/KaushanScript-Regular.ttf'),('P Yesteryear',S+'ff/Yesteryear-Regular.ttf')]
ref=Image.open('/mnt/project-files/uploads/hearth/81da0448-854b-48e5-9f34-ebd3f201bd20').convert('RGB').crop((440,340,920,1080))
ref=ref.resize((int(ref.width*1.3),int(ref.height*1.3)))
lab=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',22)
cw,rh=1000,180; per=12
for p in range(0,len(C),per):
    sub=C[p:p+per]
    im=Image.new('RGB',(ref.width+cw*2,max(ref.height,((len(sub)+1)//2)*rh)),'white'); im.paste(ref,(0,0)); dr=ImageDraw.Draw(im)
    for i,(n,f) in enumerate(sub):
        x=ref.width+(i%2)*cw+10; y=(i//2)*rh
        ft=ImageFont.truetype(f,110)
        dr.text((x,y+40),'Why were born to Stand out?',font=ft,fill='black')
        dr.text((x,y+4),n,font=lab,fill=(200,0,0) if not n.startswith('P') else (0,90,200))
    im.save(OUT+'D-banding-%d.jpg'%(p//per+1),quality=85); print(OUT+'D-banding-%d.jpg'%(p//per+1),[n for n,_ in sub])
