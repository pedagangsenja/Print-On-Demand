"""Jana bilik mockup (bingkai berisi kertas kosong) dengan FLUX.2 klein 4B atas CPU, satu demi satu.

guna: jana.py <bahagian> <minit>
Baca pusingan.json {"kerja": [[id, benih], ...], "bahagian": m}; ambil kerja[bahagian::m].
Setiap gambar siap terus disimpan sebagai blob git (tiada commit, tiada cawangan) dan sha-nya ditulis
sebagai status commit "<id>_<benih>", supaya hasil boleh dibaca sementara job masih berjalan.
"""
import base64
import gc
import io
import json
import os
import sys
import time
import urllib.request

import torch
from diffusers import Flux2KleinPipeline
from huggingface_hub import snapshot_download

import arahan

MODEL = "black-forest-labs/FLUX.2-klein-4B"
LEBAR, TINGGI = 960, 1440


def api(laluan, data):
    r = urllib.request.Request(f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/{laluan}", json.dumps(data).encode(),
                               {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Accept": "application/vnd.github+json"})
    for cuba in range(5):
        try:
            with urllib.request.urlopen(r, timeout=60) as x:
                return json.load(x)
        except OSError as e:
            print("cuba lagi", laluan.split("/")[0], e, flush=True)
            time.sleep(15 * (cuba + 1))
    raise SystemExit("GitHub API gagal 5 kali; berhenti")


def hantar(nama, im):
    b = io.BytesIO()
    im.save(b, "JPEG", quality=96, subsampling=0)
    sha = api("git/blobs", {"content": base64.b64encode(b.getvalue()).decode(), "encoding": "base64"})["sha"]
    api("statuses/" + os.environ["GITHUB_SHA"], {"state": "success", "context": nama, "description": sha})


def main():
    bahagian, minit = int(sys.argv[1]), float(sys.argv[2])
    mula = time.time()
    p = json.load(open("pusingan.json"))
    kerja = p["kerja"][bahagian::p["bahagian"]]
    torch.set_num_threads(4)
    m = snapshot_download(MODEL, local_dir="model", allow_patterns=["model_index.json", "scheduler/*", "transformer/*", "vae/*", "text_encoder/*", "tokenizer/*"])
    semua = arahan.bina()
    p = Flux2KleinPipeline.from_pretrained(m, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    with torch.no_grad():
        emb = {k: p.encode_prompt(semua[k]["p"])[0] for k, _ in kerja}
    del p
    gc.collect()
    print("arahan dibaca", len(emb), round(time.time() - mula), "s", flush=True)
    p = Flux2KleinPipeline.from_pretrained(m, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
    p.set_progress_bar_config(disable=True)
    lama = 0
    for k, benih in kerja:
        if time.time() - mula + lama > minit * 60:
            break
        t = time.time()
        with torch.no_grad():
            im = p(prompt_embeds=emb[k], width=LEBAR, height=TINGGI, num_inference_steps=4, guidance_scale=1.0,
                   generator=torch.Generator().manual_seed(benih)).images[0]
        lama = time.time() - t
        hantar(f"{k}_{benih}", im)
        print("KEPUTUSAN", k, benih, round(lama), "s", flush=True)


if __name__ == "__main__":
    main()
