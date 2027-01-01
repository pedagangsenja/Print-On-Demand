"""Jana bilik bayi cerah dengan tiga bingkai kertas kosong 24x36 (pandangan lurus) untuk mockup set 3.
guna: bilik.py <kod bilik> <benih>; lakaran susun atur = gambar rujukan FLUX.2 klein 4B, hasil = blob git + status commit."""
import base64
import gc
import io
import json
import os
import sys
import time
import urllib.request

from PIL import Image, ImageDraw

S = 1184
KAYU = "#D9B98C"
KERTAS = [(112, 90, 382, 495), (457, 90, 727, 495), (802, 90, 1072, 495)]  # 2:3
AWAL = ("Turn the simple layout sketch into a real photograph. Keep the three picture frames exactly where they are, same size, same shape and same spacing: three "
        "identical tall portrait frames in a straight row on the wall, thin pale oak wood, each holding one completely blank plain white sheet of paper that fills the "
        "whole frame, no mat, no picture, no text. Straight on front view. ")
AKHIR = (" Bright airy soft morning daylight, gentle even light on the wall and frames, warm cream and sage palette, clean and calm, lovely cosy baby nursery, editorial "
         "interior photography, natural textures, sharp focus. Nothing touches or overlaps the frames.")
BILIK = {
    "B1": ("#F1E9DC", "A warm cream wall. Below the frames stands a pale oak baby crib with slim vertical bars, white fitted sheet and a folded sage green muslin blanket over "
                      "the rail, one small cream plush bunny inside. A round woven jute rug on a light oak floor. A woven basket with a folded blanket on the right."),
    "B2": ("#CBD3C0", "A soft pale sage green wall. Below the frames stands a wide low pale oak dresser with six plain drawers and small round wooden knobs, on top a small "
                      "brown teddy bear, a short stack of plain cream books and a small white vase with short dried grass. Light oak floor and a cream rug."),
    "B3": ("#EADCCB", "A warm beige wall. On the left below the frames a cream boucle armchair with a sage green cushion, on the right a low pale oak cube shelf with woven baskets "
                      "and one small plush giraffe on top. Light oak floor and a round cream rug."),
    "B4": ("#F4EFE8", "A clean warm white wall. Below the frames a low pale oak toddler bed seen from the side with white linen, a sage green knitted blanket and two cream "
                      "pillows, one small grey plush elephant on the bed. Light oak floor, a cream rug and a small wooden toy on it."),
}


def lakar(k):
    im = Image.new("RGB", (S, S), BILIK[k][0])
    d = ImageDraw.Draw(im)
    d.rectangle((0, 1000, S, S), fill="#D8BE98")
    d.rectangle((0, 980, S, 1000), fill="#F7F4EE")
    for a, b, c, e in KERTAS:
        d.rectangle((a - 9, b - 9, c + 9, e + 9), fill=KAYU)
        d.rectangle((a, b, c, e), fill="white")
    d.ellipse((170, 1060, 1014, 1170), fill="#EBDDC6")
    if k == "B1":
        d.rectangle((250, 660, 934, 690), fill=KAYU)
        d.rectangle((250, 1010, 934, 1040), fill=KAYU)
        for x in range(250, 935, 36):
            d.rectangle((x, 660, x + 12, 1040), fill=KAYU)
        d.rectangle((262, 900, 922, 1000), fill="white")
        d.rectangle((640, 655, 780, 830), fill="#A9B79B")
        d.rectangle((990, 920, 1130, 1060), fill="#B98F5C")
    elif k == "B2":
        d.rectangle((200, 720, 984, 1040), fill=KAYU)
        for i in range(3):
            for j in range(2):
                d.rectangle((215 + i * 256, 740 + j * 145, 455 + i * 256, 870 + j * 145), outline="#A98556", width=4)
        d.ellipse((290, 625, 380, 722), fill="#A9774A")
        d.rectangle((520, 680, 660, 720), fill="#F3EBDD")
        d.rectangle((820, 650, 870, 720), fill="white")
    elif k == "B3":
        d.rounded_rectangle((110, 680, 500, 1060), 60, fill="#F3EEE4")
        d.rounded_rectangle((220, 780, 390, 900), 20, fill="#A9B79B")
        d.rectangle((620, 780, 1080, 1050), fill=KAYU)
        for i in range(3):
            d.rectangle((640 + i * 147, 860, 765 + i * 147, 1035), fill="#B98F5C")
        d.rectangle((820, 670, 870, 780), fill="#E0B878")
    else:
        d.rectangle((170, 700, 210, 1050), fill=KAYU)
        d.rectangle((974, 780, 1014, 1050), fill=KAYU)
        d.rectangle((210, 820, 974, 980), fill="white")
        d.rectangle((190, 960, 994, 1030), fill=KAYU)
        d.rectangle((620, 810, 900, 1000), fill="#A9B79B")
        d.rounded_rectangle((225, 730, 400, 840), 30, fill="#F3EBDD")
        d.ellipse((440, 740, 530, 830), fill="#A8A5A3")
    return im


def api(laluan, data):
    r = urllib.request.Request(f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/{laluan}", json.dumps(data).encode(),
                               {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(r, timeout=60) as x:
        return json.load(x)


def main():
    import torch
    from diffusers import Flux2KleinPipeline
    from huggingface_hub import snapshot_download

    k, benih, t = sys.argv[1], int(sys.argv[2]), time.time()
    m = snapshot_download("black-forest-labs/FLUX.2-klein-4B", local_dir="model",
                          allow_patterns=["model_index.json", "scheduler/*", "transformer/*", "vae/*", "text_encoder/*", "tokenizer/*"])
    p = Flux2KleinPipeline.from_pretrained(m, transformer=None, vae=None, torch_dtype=torch.bfloat16)
    with torch.no_grad():
        emb = p.encode_prompt(AWAL + BILIK[k][1] + AKHIR)[0]
    del p
    gc.collect()
    p = Flux2KleinPipeline.from_pretrained(m, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
    im = p(image=lakar(k), prompt_embeds=emb, width=S, height=S, num_inference_steps=4, guidance_scale=1.0,
           generator=torch.Generator("cpu").manual_seed(benih)).images[0]
    b = io.BytesIO()
    im.save(b, "PNG")
    sha = api("git/blobs", {"content": base64.b64encode(b.getvalue()).decode(), "encoding": "base64"})["sha"]
    api("statuses/" + os.environ["GITHUB_SHA"], {"state": "success", "context": f"{k}_{benih}", "description": sha})
    print("SIAP", k, benih, round(time.time() - t), "s", flush=True)


if __name__ == "__main__":
    main()
