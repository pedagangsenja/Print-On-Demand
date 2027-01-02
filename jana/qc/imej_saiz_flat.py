# Imej "AVAILABLE SIZES" (v2, 11 Dis): dijana TERUS daripada 5 fail cetak yang dihantar ke Printify.
# Guna: python3 imej_saiz_flat.py <folder cetak> <ID design> <out.jpg> [krim|putih]
# Peraturan Azim 11 Dis: saiz dalam imej WAJIB sama dengan yang dicetak. Skrip GAGAL (exit 1) jika:
#  - mana-mana daripada 5 fail cetak tiada / piksel tidak tepat (saiz placeholder Printify, 300 DPI + 9 px bleed)
#  - nisbah fail != nisbah label saiz (> 0.5%)
#  - lakaran dalam imej lari nisbah > 1% (lakaran = fail cetak itu sendiri dikecilkan, bleed 9 px dibuang)
# Log JSON (sha256 setiap fail cetak) ditulis di sebelah out: <out>.log.json -> dibanding semasa muat naik Printify.
import sys,os,json,hashlib,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
Image.MAX_IMAGE_PIXELS=None
# SATU sumber kebenaran: saiz produk (K5) -> fail cetak
SAIZ=[('8x10',8,10,'4x5_8x10',(2418,3018)),('11x14',11,14,'11x14',(3318,4218)),('16x20',16,20,'4x5_16x20',(4818,6018)),
      ('18x24',18,24,'3x4',(5418,7218)),('24x36',24,36,'2x3',(7218,10818))]
BLEED=9
DIR,ID,OUT=sys.argv[1:4]
LATAR=sys.argv[4] if len(sys.argv)>4 else 'krim'   # TETAP krim untuk semua (Azim 11 Dis 11:19 AM: satu warna sahaja); auto|putih hanya untuk ujian
FV=os.environ.get('FONT_INTER','/mnt/project-files/fonts/Sans/ofl/inter/Inter[opsz,wght].ttf')
def font(sz,wt):
    f=ImageFont.truetype(FV,sz)
    try: f.set_variation_by_axes([32,wt])
    except Exception: pass
    return f
log={'id':ID,'saiz':[],'lulus':True,'sebab':[]}
items=[]
for nama,w,h,kod,px in SAIZ:
    fn=f'{ID}_{kod}_{px[0]}x{px[1]}.jpg'; p=os.path.join(DIR,fn)
    if not os.path.exists(p): log['lulus']=False; log['sebab'].append(f'{nama}: fail tiada {fn}'); continue
    im=Image.open(p).convert('RGB')
    if im.size!=px: log['lulus']=False; log['sebab'].append(f'{nama}: piksel {im.size} != {px}')
    if (im.width-2*BLEED)!=w*300 or (im.height-2*BLEED)!=h*300: log['lulus']=False; log['sebab'].append(f'{nama}: bukan {w}x{h} in pada 300 DPI')
    r_fail=(im.width-2*BLEED)/(im.height-2*BLEED); beza=abs(r_fail/(w/h)-1)*100
    if beza>0.5: log['lulus']=False; log['sebab'].append(f'{nama}: nisbah fail {r_fail:.4f} lawan label {w/h:.4f}')
    sha=hashlib.sha256(open(p,'rb').read()).hexdigest()
    items.append((nama,w,h,im.crop((BLEED,BLEED,im.width-BLEED,im.height-BLEED))))
    log['saiz'].append({'saiz':nama,'fail':fn,'px':list(im.size),'sha256':sha,'nisbah_fail':round(r_fail,4),'beza_nisbah_pct':round(beza,3)})
if not log['lulus']:
    json.dump(log,open(OUT+'.log.json','w'),indent=1); print('GAGAL',log['sebab']); sys.exit(1)
KRIM,PUTIH=(244,241,236),(255,255,255)
if LATAR=='auto':
    k=np.asarray(items[-1][3].crop((0,0,60,60)),float).reshape(-1,3).mean(0)   # warna kertas (sudut poster 24x36)
    LATAR='putih' if np.abs(k-PUTIH).sum()>np.abs(k-KRIM).sum() else 'krim'
log['latar']=LATAR
W=H=2000; bg=PUTIH if LATAR=='putih' else KRIM; c=Image.new('RGB',(W,H),bg)
M=60; gap=2.8; ppi=(W-2*M)/(sum(i[1] for i in items)+gap*4)
LB,LC=72,48                     # label: ~15 px dan ~9.5 px pada skrin telefon 375 px
ph_max=round(36*ppi); blok=110+70+60+ph_max+40+LB+20+LC
y0=(H-blok)//2; base=y0+110+70+60+ph_max
d=ImageDraw.Draw(c)
d.text((W//2,y0+50),'AVAILABLE SIZES',font=font(92,800),fill=(28,28,28),anchor='mm')
d.text((W//2,y0+135),'Shown to scale',font=font(52,500),fill=(105,100,95),anchor='mm')
sh=Image.new('L',(W,H),0); sd=ImageDraw.Draw(sh); x=M; boxes=[]
for nama,w,h,im in items:
    pw,ph=round(w*ppi),round(h*ppi); y=base-ph; boxes.append((x,y,pw,ph,nama,w,h,im))
    sd.rectangle((x+8,y+14,x+pw+8,y+ph+14),fill=170); x+=pw+round(gap*ppi)
sh=sh.filter(ImageFilter.GaussianBlur(16)); c.paste(Image.new('RGB',(W,H),(110,102,94)),(0,0),sh)
d=ImageDraw.Draw(c)
for x,y,pw,ph,nama,w,h,im in boxes:
    t=im.resize((pw,ph),Image.LANCZOS); c.paste(t,(x,y))
    d.rectangle((x-1,y-1,x+pw,y+ph),outline=(188,184,178),width=2)  # garis tepi: poster cerah tak hilang atas latar putih
    e=[s for s in log['saiz'] if s['saiz']==nama][0]; e['lakaran_px']=[pw,ph]; e['inci_imej']=[round(pw/ppi,2),round(ph/ppi,2)]
    if abs((pw/ph)/(w/h)-1)>0.01: log['lulus']=False; log['sebab'].append(f'{nama}: lakaran nisbah lari')
    cx=x+pw//2
    d.text((cx,base+40+LB//2),f'{w}×{h}″',font=font(LB,800),fill=(28,28,28),anchor='mm')
    d.text((cx,base+40+LB+20+LC//2),f'{round(w*2.54)}×{round(h*2.54)} cm',font=font(LC,500),fill=(105,100,95),anchor='mm')
d.line((M-20,base+1,W-M+20,base+1),fill=(222,218,212),width=2)
c.save(OUT,quality=92)
log['ppi_imej']=round(ppi,2); json.dump(log,open(OUT+'.log.json','w'),indent=1)
print('LULUS' if log['lulus'] else 'GAGAL', log['sebab'], OUT)
sys.exit(0 if log['lulus'] else 1)
