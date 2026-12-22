"""Standard Lettering v1.2, langkah 4 (Jana): model yang SAMA (MOSS + LoRA 8 langkah, FLUX 3 Image Klein) di GPU Space
Hugging Face, bukan CPU sesi. Prompt, seed, kanvas dan bilangan langkah sama dengan gen_moss.py / gen_flux3.py.
Dipanggil oleh run_v12.sh bila GEN_DEVICE=space; untuk kad decode, sentiasa melalui `enjin.py jana` (sekatan).
Had: kuota GPU harian akaun; bila habis, imej itu gagal, direkod, dan skrip pulang kod 1.
Guna: GEN_DEVICE=space python3 gen_space.py <moss|klein3> [id...]
"""
import json
import os
import shutil
import sys
import time
from pathlib import Path

from gradio_client import Client

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
W, H = int(os.environ.get("GEN_W", "768")), int(os.environ.get("GEN_H", "1024"))
import kad  # noqa: E402
import pembina  # noqa: E402

pembina.W, pembina.H = W, H
SEEDS = [int(s) for s in os.environ.get("GEN_SEEDS", "42,7,123").split(",")]
OUT = Path(os.environ.get("GEN_OUT", HERE / "raw" / "v12-space"))
SPACE = {
    "moss": dict(url="https://hugging-apps-moss-image-8-step-dmd.hf.space", steps=8, repo="OpenMOSS-Team/MOSS-Image-SFT",
                 args=lambda p, s: dict(prompt=p, height=H, width=W, num_steps=8, seed=s, randomize_seed=False,
                                        lora_strength=0.7)),
    "klein3": dict(url="https://black-forest-labs-flux-3-image-klein.hf.space", steps=16,
                   repo="black-forest-labs/flux-3-image-klein",
                   args=lambda p, s: dict(prompt=p, input_images=[], mode_choice="Distilled (16 steps)", seed=s,
                                          randomize_seed=False, width=W, height=H, num_inference_steps=16,
                                          guidance_scale=1.0, prompt_upsampling=False)),
}


def laluan(x):
    """Laluan fail imej dalam hasil Space (str, dict fail, atau senarai galeri)."""
    if isinstance(x, str):
        return x if Path(x).is_file() else None
    if isinstance(x, dict):
        return next((r for r in map(laluan, x.values()) if r), None)
    if isinstance(x, (list, tuple)):
        return next((r for r in map(laluan, x) if r), None)
    return None


def main():
    from PIL import Image
    nama, ids = sys.argv[1], sys.argv[2:]
    s, out = SPACE[nama], OUT / nama
    out.mkdir(parents=True, exist_ok=True)
    c, gagal = None, 0
    for kod in ids:
        kid, aid = kod[:-1], kod[-1]
        p = pembina.bina(nama, kid, aid)[0]
        err = pembina.semak(nama, kid, aid, p)
        if err:
            print(nama, kod, "LANGKAU: prompt gagal semakan 3.11:", err, flush=True)
            gagal += 1
            continue
        for seed in SEEDS:
            f = out / f"{kod}_s{seed}.png"
            if f.exists():
                continue
            t0 = time.time()
            try:
                c = c or Client(s["url"], verbose=False)
                img = laluan(c.predict(**s["args"](p, seed), api_name="/generate"))
                if not img:
                    raise RuntimeError("tiada fail imej dalam hasil Space")
                shutil.copy(img, str(f) + ".asal")
                im = Image.open(str(f) + ".asal").convert("RGB")
                im.save(f)
                os.remove(str(f) + ".asal")
            except Exception as e:  # noqa: BLE001  (kuota habis / Space sibuk: rekod dan teruskan)
                print(nama, kod, seed, "GAGAL", type(e).__name__, str(e)[:300], flush=True)
                gagal += 1
                continue
            sec = round(time.time() - t0, 1)
            row = dict(id=kod, kad=kid, ayat=aid, laluan=kad.AYAT[aid]["laluan"], model=nama, repo=s["repo"], space=s["url"],
                       langkah=s["steps"], seed=seed, w=im.width, h=im.height, saat=sec, peranti="HF Space (GPU)",
                       prompt=p, pembina=pembina.VERSI, varian_prompt="pembina", rev=pembina.rev(nama),
                       uji=sorted(pembina.UJI) or None, masa=time.strftime("%Y-%m-%dT%H:%M:%S"))
            with open(out / "log.jsonl", "a") as fh:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(nama, kod, seed, im.size, sec, "s", flush=True)
    sys.exit(1 if gagal else 0)


if __name__ == "__main__":
    main()
