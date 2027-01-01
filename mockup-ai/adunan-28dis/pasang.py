"""pasang.py a b : helaian lama|baru, 30 pasang setiap helaian"""
import json,sys,os
from PIL import Image,ImageDraw,ImageFont
from multiprocessing import Pool
S={x['id']:x for x in json.load(open('/mnt/project-files/mockup-ai/my-mockup/senarai.json'))}; K=json.load(open('klas.json')); M=sorted(K['A']+K['B']+K['C']); Ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
CW,CH=190,285
def sel(m):
    B=Image.open(f'akhir/{m}.jpg'); W,H=B.size; q=S[m]['Q']; x=[p[0] for p in q]; y=[p[1] for p in q]; cx,cy=(min(x)+max(x))/2,(min(y)+max(y))/2; h=max((max(y)-min(y))*1.35,(max(x)-min(x))*1.35*1.5); h=min(h,H); w=h/1.5; x0=min(max(cx-w/2,0),W-w); y0=min(max(cy-h/2,0),H-h); k=640/W
    o=Image.new('RGB',(CW*2+4,CH+16),'white'); L=Image.open(f'lw/{m}.webp').convert('RGB')
    o.paste(L.crop([int(v*k) for v in(x0,y0,x0+w,y0+h)]).resize((CW,CH),Image.LANCZOS),(0,16)); o.paste(B.crop([int(v) for v in(x0,y0,x0+w,y0+h)]).resize((CW,CH),Image.LANCZOS),(CW+1,16)); ImageDraw.Draw(o).text((2,0),m+(' A' if m in K['A'] else ' B' if m in K['B'] else ' C'),font=Ft,fill='red'); return o
def hel(i):
    v=[m for m in M[i*30:i*30+30] if os.path.exists(f'akhir/{m}.jpg')]; o=Image.new('RGB',(5*(CW*2+8),6*(CH+18)),'white')
    for j,m in enumerate(v): o.paste(sel(m),(j%5*(CW*2+8),j//5*(CH+18)))
    o.save(f'hp/{i:02d}.jpg',quality=88); return i,len(v)
if __name__=='__main__':
    os.makedirs('hp',exist_ok=True)
    with Pool(4) as p: print(p.map(hel,range(int(sys.argv[1]),int(sys.argv[2]))))
