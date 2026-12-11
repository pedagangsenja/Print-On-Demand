#!/bin/sh
# Bina semula dua fail zip yang dibaca oleh blueprint.json. Jalankan dari folder ini selepas mengubah tema/ atau persediaan/.
set -e
cd "$(dirname "$0")"
# Pintu gambar: bina dibatalkan jika ada gambar produk yang bukan dari mockup lulus QC.
python3 semak_gambar.py || { echo "Bina dibatalkan: gambar produk tidak lulus semakan."; exit 1; }
rm -f dist/kedai-fable11.zip dist/persediaan.zip
(cd tema && zip -qrX ../dist/kedai-fable11.zip kedai-fable11)
(cd persediaan && zip -qrX ../dist/persediaan.zip .)
ls -l dist
