"""Jana bilik mockup (bingkai berisi kertas kosong) dengan FLUX.2 klein 4B atas CPU, satu demi satu.

guna: jana.py <bahagian> <minit>
Baca pusingan.json {"kerja": [[id, benih], ...], "bahagian": m}; ambil kerja[bahagian::m] (rebut.py memilih bahagian).
Setiap gambar siap terus disimpan sebagai blob git (tiada commit, tiada cawangan) dan sha-nya ditulis
sebagai status commit "<id>_<benih>", supaya hasil boleh dibaca sementara job masih berjalan.
"""
import base64
import gc
import io
import json
import os
import sys
import threading
import time

import torch
from diffusers import Flux2KleinPipeline
from huggingface_hub import snapshot_download

import arahan
import ganti
import gaya
import hangat
import jauh
import lakar
import segar
import variasi
import varian
from rebut import SHA, api

MODEL = "black-forest-labs/FLUX.2-klein-4B"
LEBAR, TINGGI = 960, 1440


def hantar(nama, im):
    b = io.BytesIO()
    im.save(b, "JPEG", quality=96, subsampling=0)
    sha = api("git/blobs", {"content": base64.b64encode(b.getvalue()).decode(), "encoding": "base64"})["sha"]
    api("statuses/" + SHA, {"state": "success", "context": nama, "description": sha})


def jaga(minit):
    """keluar jika mesin terlalu perlahan (gambar biasa ~5 minit); baki bahagian dijana semula dalam pusingan seterusnya"""
    def henti():
        print("mesin perlahan: lebih", minit, "minit, berhenti", flush=True)
        os._exit(3)
    t = threading.Timer(minit * 60, henti)
    t.daemon = True
    t.start()
    return t


def main():
    bahagian, minit = int(sys.argv[1]), float(sys.argv[2])
    mula = time.time()
    had = jaga(25)  # muat turun model + baca arahan + gambar pertama
    p = json.load(open("pusingan.json"))
    kerja = p["kerja"][bahagian::p["bahagian"]]
    torch.set_num_threads(4)
    m = snapshot_download(MODEL, local_dir="model", allow_patterns=["model_index.json", "scheduler/*", "transformer/*", "vae/*", "text_encoder/*", "tokenizer/*"])
    jauhan = jauh.bina()  # J.. bilik jauh + P.. ganti 24: lakaran 3D, bingkai dikunci, arahan sudah lengkap
    semua = {} if all(x[0] in jauhan for x in kerja) else {**arahan.bina(), **gaya.bina(), **varian.bina(), **hangat.bina(), **segar.bina(), **variasi.bina(), **ganti.bina()}
    p = Flux2KleinPipeline.from_pretrained(m, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    with torch.no_grad():
        emb = {k: p.encode_prompt(jauhan[k]["p"] if k in jauhan else lakar.AWAL + semua[k]["p"])[0] for k in {x[0] for x in kerja}}
    del p
    gc.collect()
    print("arahan dibaca", len(emb), round(time.time() - mula), "s", flush=True)
    p = Flux2KleinPipeline.from_pretrained(m, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
    p.set_progress_bar_config(disable=True)
    lama = 0
    for k, benih, *uji in kerja:  # uji = [lebih nisbah], pilihan
        if time.time() - mula + lama > minit * 60:
            break
        t = time.time()
        if k in jauhan:
            # uji = [langkah kunci]; lalai 3 bagi bilik, 0 bagi pandangan atas (kunci meninggalkan kawasan licin pada kain)
            kunci = int(uji[0]) if uji else (0 if jauhan[k]["sudut"] == "rata" else 3)
            im = jauh.jana(p, emb[k], jauh.lakaran(jauhan[k], benih), benih, kunci)
        else:
            lebih = uji[0] if uji else lakar.tetapan(semua[k])
            im = lakar.jana(p, emb[k], lakar.lukis(semua[k], benih, LEBAR, TINGGI, lebih)[0], benih)
        lama = time.time() - t
        had.cancel()
        had = jaga(9)
        hantar(f"{k}_{benih}" + "".join(f"_{u}" for u in uji), im)
        print("KEPUTUSAN", k, benih, round(lama), "s", flush=True)


if __name__ == "__main__":
    main()
