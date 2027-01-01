"""Jana bilik bayi cerah dengan SATU bingkai kertas kosong (Azim 1 Jan 2027: "saya nak utk 1 poster").
guna: bilik1.py <kod> <benih>. Lakaran = gambar rujukan FLUX.2 klein 4B; hasil = blob git + status commit (fungsi dari bilik.py)."""
import base64
import gc
import io
import os
import sys
import time

from PIL import Image, ImageDraw

from bilik import api

L, T = 1024, 1280
KAYU, ROTAN, KRIM, SAGE, PERANG, DAUN = "#D9B98C", "#C29A66", "#F3EBDD", "#A9B79B", "#CDB08A", "#7F9470"
AWAL = ("Turn the simple layout sketch into a real photograph. Keep the single picture frame exactly where it is, same size and same shape: one upright rectangular frame in thin "
        "pale oak wood, holding one completely blank plain white sheet of paper that fills the whole frame, no mat, no picture, no text. It is the only frame in the room. ")
AKHIR = (" Warm creamy white wall, palette of cream, oat, honey oak, natural rattan and a little sage green. Soft warm morning sunlight from a window on the left, gentle blurred leaf "
         "shadows low on the wall, never on the white paper. Bright, airy, cosy and lovely, rich tactile textures of boucle, linen, rattan and wool, professional children's interior "
         "magazine photograph, eye level, straight on, sharp focus, realistic proportions. Nothing touches or overlaps the frame.")
BILIK = {  # kertas (x0, y0, x1, y1), arahan
    "N1": ((292, 50, 732, 710), "The frame hangs on the wall. Below it on the right a small rounded cream boucle armchair with short oak legs, a sage green cushion and a cream bunny plush on the seat. "
                                "On the left a large sitting oatmeal teddy bear beside a round woven rattan pouf. Leafy olive tree branches reach in from the left edge. Thick cream wool rug with tiny "
                                "embroidered dots on a light oak floor."),
    "N2": ((302, 45, 722, 675), "The frame hangs on the wall above a pale oak baby crib with slim straight vertical bars, white fitted sheet, a sage green muslin blanket folded over the rail and one soft "
                                "grey elephant plush sitting inside. On the left a tall woven rattan basket with a leafy olive tree, on the right the edge of a pale oak dresser with a small potted plant. "
                                "Cream wool rug on a light oak floor."),
    "N3": ((212, 120, 812, 870), "Close view of a honey oak table top with the small frame standing upright on it. On the left a cream ceramic vase with eucalyptus stems and a soft oatmeal bunny plush sitting in front "
                                 "of it. On the right a table lamp with a cream linen shade and round wooden base, and a small wooden toy car with sage green wheels. In front two plain cream children's books. "
                                 "Softly blurred cream nursery behind."),
    "N4": ((262, 110, 782, 890), "The large frame stands on the light oak floor and leans against the wall. On the left a low pale oak bookshelf edge with folded knit blankets and a sitting oatmeal teddy bear on the floor. "
                                 "On the right a big woven rattan basket with a leafy olive tree. In front a thick cream wool rug with a few wooden building blocks in sage, cream and honey and a small wooden toy "
                                 "elephant on wheels."),
    "N5": ((302, 45, 722, 675), "The frame hangs on the wall above a long low pale oak toy shelf with four square compartments, each holding one woven rattan basket. On top of the shelf a row of pastel children's books, "
                                "a wooden stacking ring toy, a small wooden house and a trailing green plant in a cream pot. In front on a cream wool rug two small round oak children's stools and a soft cream "
                                "floor cushion."),
    "N6": ((112, 55, 552, 715), "The frame hangs on the wall on the left. On the right a cream linen children's teepee tent with thin wooden poles, open front, sage green and cream cushions and a soft bunny plush inside. "
                                "Under the frame a low pale oak bench with a folded oat knit blanket and a small woven basket of wooden toys. Cream wool rug with tiny dots on a light oak floor."),
}


def lakar(k):
    a, b, c, e = BILIK[k][0]
    im = Image.new("RGB", (L, T), "#F1E8DB")
    d = ImageDraw.Draw(im)
    R, E, P = d.rectangle, d.ellipse, d.polygon
    lantai = {"N3": 800, "N4": 860}.get(k, 1050)

    def pokok(x, y, n=7, s=1):
        for i in range(n):
            u, v = x + (-1) ** i * (20 + 12 * i) * s, y - 48 * i * s
            E((u - 44 * s, v - 18 * s, u + 44 * s, v + 18 * s), fill=DAUN)
        d.line((x, y + 60 * s, x, y - 48 * n * s), fill="#8A6B4A", width=8)

    def boneka(x, y, s, w):
        E((x - 70 * s, y - 130 * s, x + 70 * s, y), fill=w)
        E((x - 55 * s, y - 225 * s, x + 55 * s, y - 115 * s), fill=w)
        for t in (-1, 1):
            E((x + t * 45 * s - 20 * s, y - 245 * s, x + t * 45 * s + 20 * s, y - 205 * s), fill=w)
            E((x + t * 55 * s - 30 * s, y - 45 * s, x + t * 55 * s + 30 * s, y + 10 * s), fill=w)

    if k != "N3":
        R((0, lantai, L, T), fill="#DDC29A")
        R((0, lantai - 26, L, lantai), fill="#FAF6EF")
        E((60, lantai + 60, 964, T + 90), fill="#F2E9DB")
    else:
        R((0, lantai, L, T), fill="#D8B27C")
    R((a - 13, b - 13, c + 13, e + 13), fill=KAYU)
    R((a, b, c, e), fill="white")
    if k == "N1":
        pokok(40, 900, 7)
        d.rounded_rectangle((520, 800, 920, 1120), 110, fill=KRIM)
        d.rounded_rectangle((500, 950, 940, 1130), 60, fill="#F8F3EA")
        for x in (560, 860):
            R((x, 1130, x + 24, 1190), fill=KAYU)
        d.rounded_rectangle((590, 860, 700, 960), 20, fill=SAGE)
        boneka(780, 970, .6, "#E4D3BA")
        boneka(170, 1170, 1.15, "#D9C3A2")
        E((280, 1060, 490, 1190), fill=ROTAN)
    elif k == "N2":
        pokok(70, 900, 6)
        R((10, 940, 140, 1140), fill=ROTAN)
        R((930, 800, L, 1130), fill=PERANG)
        E((950, 720, 1020, 800), fill=DAUN)
        boneka(430, 1060, .9, "#B4B0AC")
        R((200, 1030, 860, 1110), fill="white")
        for x in range(190, 861, 42):
            R((x, 770, x + 10, 1130), fill=KAYU)
        R((180, 755, 880, 780), fill=KAYU)
        R((180, 1110, 880, 1140), fill=KAYU)
        for x in (180, 858):
            R((x, 755, x + 22, 1200), fill=KAYU)
        R((650, 750, 790, 940), fill=SAGE)
    elif k == "N3":
        pokok(45, 640, 7, .8)
        d.rounded_rectangle((20, 620, 150, 860), 30, fill=KRIM)
        boneka(110, 1010, 1.1, "#DCC8AB")
        R((845, 300, L, 560), fill="#F5EDDD")
        E((880, 560, L, 800), fill=KAYU)
        R((850, 900, 1000, 970), fill=KAYU)
        for x in (865, 945):
            E((x, 945, x + 48, 993), fill=SAGE)
        P([(230, 1060), (560, 1030), (600, 1110), (250, 1150)], fill=KRIM)
        P([(250, 1150), (600, 1110), (600, 1135), (250, 1180)], fill="#E2D3BC")
    elif k == "N4":
        R((0, 380, 110, 900), fill=KAYU)
        for y in (400, 560, 720):
            R((0, y, 96, y + 130), fill="#EFE4D2")
        boneka(130, 1040, 1.15, "#D9C3A2")
        pokok(985, 700, 9, .9)
        R((845, 740, 1010, 960), fill=ROTAN)
        for i, w in enumerate((SAGE, KRIM, "#D8AE6A")):
            R((430 + i * 75, 1070 + i % 2 * 30, 485 + i * 75, 1125 + i % 2 * 30), fill=w)
        R((720, 1060, 850, 1130), fill=KAYU)
    elif k == "N5":
        R((90, 810, 934, 1090), fill=KAYU)
        for i in range(4):
            R((112 + i * 205, 850, 300 + i * 205, 1070), fill="#8F6E47")
            R((120 + i * 205, 880, 292 + i * 205, 1068), fill=ROTAN)
        for i, w in enumerate((SAGE, KRIM, "#E3C7A4", "#B7C6C8", SAGE)):
            R((130 + i * 24, 725, 150 + i * 24, 810), fill=w)
        P([(390, 810), (420, 725), (450, 810)], fill="#D8AE6A")
        R((560, 745, 640, 810), fill=PERANG)
        E((760, 710, 880, 790), fill=DAUN)
        R((790, 770, 850, 810), fill=KRIM)
        for x in (250, 660):
            E((x, 1110, x + 130, 1150), fill=KAYU)
            for z in (15, 100):
                R((x + z, 1140, x + z + 14, 1225), fill=KAYU)
        E((420, 1150, 620, 1230), fill=KRIM)
    else:
        P([(800, 190), (1010, 1180), (590, 1180)], fill="#F7F1E6")
        P([(800, 430), (900, 1180), (700, 1180)], fill="#DCCDB6")
        for x0, x1 in ((830, 590), (770, 1015)):
            d.line((x0, 110, x1, 1190), fill=KAYU, width=12)
        d.rounded_rectangle((700, 1060, 800, 1170), 20, fill=SAGE)
        boneka(850, 1180, .7, "#DCC8AB")
        R((110, 900, 540, 940), fill=KAYU)
        for x in (130, 500):
            R((x, 940, x + 22, 1120), fill=KAYU)
        R((330, 860, 500, 900), fill="#E4D3BA")
        R((180, 1020, 330, 1130), fill=ROTAN)
    return im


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
    im = p(image=lakar(k), prompt_embeds=emb, width=L, height=T, num_inference_steps=4, guidance_scale=1.0,
           generator=torch.Generator("cpu").manual_seed(benih)).images[0]
    b = io.BytesIO()
    im.save(b, "PNG")
    sha = api("git/blobs", {"content": base64.b64encode(b.getvalue()).decode(), "encoding": "base64"})["sha"]
    api("statuses/" + os.environ["GITHUB_SHA"], {"state": "success", "context": f"{k}_{benih}", "description": sha})
    print("SIAP", k, benih, round(time.time() - t), "s", flush=True)


if __name__ == "__main__":
    main()
