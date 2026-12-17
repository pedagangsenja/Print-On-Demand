#!/usr/bin/env python3
"""Tulis konfigurasi rclone ke argv[1] daripada secret. Utamakan RCLONE_CONF (konfigurasi penuh);
jika tiada, guna DRIVE_TOKEN = teks yang dicetak oleh `rclone authorize "drive"` antara '--->' dan '<---End paste'
(sama ada JSON token atau blob base64, kedua-dua diterima). Tiada apa dicetak ke log."""
import base64, json, os, sys
out = sys.argv[1]
conf = os.environ.get('RCLONE_CONF', '').strip()
if not conf:
    t = os.environ.get('DRIVE_TOKEN', '').strip()
    if '--->' in t:
        t = t.split('--->', 1)[1]
    t = t.split('<---', 1)[0].strip()
    if not t:
        sys.exit('Tiada secret RCLONE_CONF atau DRIVE_TOKEN')
    if not t.startswith('{'):
        t = base64.b64decode(t + '=' * (-len(t) % 4)).decode()
    d = json.loads(t)
    tok = d.get('token', d)
    if isinstance(tok, dict):
        tok = json.dumps(tok)
    json.loads(tok)
    conf = f'[drive]\ntype = drive\nscope = drive\ntoken = {tok}\n'
os.umask(0o077)
open(out, 'w').write(conf + '\n')
print('rclone.conf ditulis')
