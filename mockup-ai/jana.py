"""Jana bilik mockup (bingkai berisi kertas kosong) dengan FLUX.2 klein 4B atas CPU, satu demi satu.

guna: jana.py <bahagian> <minit>
Baca pusingan.json {"ids": [...], "benih": n, "bahagian": m}; ambil ids[bahagian::m] yang belum siap.
Hasil: keluar/<id>_<benih>.jpg
"""
import gc
import json
import os
import sys
import time

import torch
from diffusers import Flux2KleinPipeline
from huggingface_hub import snapshot_download

import arahan

MODEL = "black-forest-labs/FLUX.2-klein-4B"
LEBAR, TINGGI = 960, 1440


def main():
    bahagian, minit = int(sys.argv[1]), float(sys.argv[2])
    mula = time.time()
    kerja = json.load(open("pusingan.json"))
    benih, ids = kerja["benih"], kerja["ids"][bahagian::kerja["bahagian"]]
    os.makedirs("keluar", exist_ok=True)
    os.makedirs("siap", exist_ok=True)
    baki = [k for k in ids if not os.path.exists(f"siap/{k}")]
    if not baki:
        return print("tiada baki")
    torch.set_num_threads(int(os.environ.get("BENANG", "4")))
    m = snapshot_download(MODEL, local_dir="model", allow_patterns=["model_index.json", "scheduler/*", "transformer/*", "vae/*", "text_encoder/*", "tokenizer/*"])
    if not os.path.exists("emb.pt"):
        semua = arahan.bina()
        p = Flux2KleinPipeline.from_pretrained(m, transformer=None, vae=None, torch_dtype=torch.bfloat16)
        with torch.no_grad():
            torch.save({k: p.encode_prompt(semua[k]["p"])[0] for k in ids}, "emb.pt")
        del p
        gc.collect()
        print("arahan dibaca", round(time.time() - mula), "s", flush=True)
    emb = torch.load("emb.pt")
    p = Flux2KleinPipeline.from_pretrained(m, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
    p.set_progress_bar_config(disable=True)
    lama = 0
    for k in baki:
        if time.time() - mula + lama > minit * 60:
            break
        t = time.time()
        with torch.no_grad():
            im = p(prompt_embeds=emb[k], width=LEBAR, height=TINGGI, num_inference_steps=4, guidance_scale=1.0,
                   generator=torch.Generator().manual_seed(benih)).images[0]
        im.save(f"keluar/{k}_{benih}.jpg", quality=97, subsampling=0)
        open(f"siap/{k}", "w").close()
        lama = time.time() - t
        print("KEPUTUSAN", k, benih, round(lama), "s", flush=True)


if __name__ == "__main__":
    main()
