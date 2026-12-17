#!/usr/bin/env python3
"""Baca fail permintaan jana/minta/<nama>.json dan bahagi nombor ayat kepada julat untuk job selari (output GitHub).
Medan: seed, ayat (laluan dalam repo), aset (laluan rclone fail aset .tar.gpg), tujuan (folder rclone),
       mula/akhir (pilihan), sejob (design setiap job; lalai = bahagi rata kepada `serentak` job, lalai 20 -> 100 ayat = 20 job x 5, 1000 ayat = 20 job x 50), simpan {cetak, digital} (lalai true)."""
import json, os, sys
f = sys.argv[1]
m = json.load(open(f))
n = len(json.load(open(m['ayat'])))
mula, akhir = m.get('mula', 1), min(m.get('akhir', n), n)
SERENTAK = m.get('serentak', 20)  # had job serentak pelan GitHub Free (Pro 40, Team 60)
sj = m.get('sejob') or max(1, -(-(akhir - mula + 1) // SERENTAK))  # lalai: satu gelombang, semua job serentak
julat = [f'{a}-{min(a + sj - 1, akhir)}' for a in range(mula, akhir + 1, sj)]
assert julat, 'tiada ayat dalam julat'
assert len(julat) <= 256, 'terlalu banyak job (had matriks 256)'
assert os.path.isfile(os.path.join('jana/seed', m['seed'], 'resipi.json')), 'resipi seed tiada'
print('minta=' + os.path.basename(f))
print('julat=' + json.dumps(julat))
print('seed=' + m['seed'])
print('tujuan=' + m['tujuan'])
