# Panggil SEBELUM muat naik fail cetak ke Printify (peraturan Azim 11 Dis: Available sizes WAJIB = fail dicetak).
# Guna: python3 semak_sha_muatnaik.py <imej>.log.json <fail cetak yang akan dimuat naik> [...]
# LULUS (exit 0) hanya jika setiap fail ada dalam log dan sha256 sama, dan kelima-lima saiz dalam log dimuat naik.
import sys,json,hashlib,os
log=json.load(open(sys.argv[1])); ikut={s['fail']:s for s in log['saiz']}; salah=[];jumpa=set()
for p in sys.argv[2:]:
    n=os.path.basename(p); s=ikut.get(n)
    if not s: salah.append(f'{n}: tiada dalam log imej saiz'); continue
    if hashlib.sha256(open(p,'rb').read()).hexdigest()!=s['sha256']: salah.append(f'{n}: fail berubah selepas imej saiz dijana -> jana semula imej'); continue
    jumpa.add(n)
for n in ikut:
    if n not in jumpa and not any(n in x for x in salah): salah.append(f'{n}: saiz dalam imej tetapi tidak dimuat naik')
print('LULUS' if not salah else 'GAGAL', salah); sys.exit(1 if salah else 0)
