"""Haiwan cat air nursery (asal kita sendiri, teks ditambah kemudian dengan font). FLUX.2 klein 4B (Apache) atas CPU.
guna: jana.py <kod> <benih>. Hasil = blob git, sha dalam status commit "<kod>_<benih>"."""
import base64, gc, io, json, os, sys, time, urllib.request
import torch
from diffusers import Flux2KleinPipeline
from huggingface_hub import snapshot_download

GAYA = ("Whimsical watercolor safari nursery art print, one full tall portrait illustration on clean off-white paper. {a} Lush jungle plants "
        "frame the scene: slender leafy sprigs, rounded monstera leaves, ferns and tufts of grass cover the whole ground along the bottom edge "
        "and climb up both sides, a few loose small leaves float in the open sky. Muted earthy palette of sage green, dusty teal green, olive, "
        "warm ochre, caramel brown and soft peach, with {w}. Visible granulating watercolor washes, fine hand painted leaf veins, soft brush "
        "texture, simple rounded shapes, small dark friendly eyes, peach blush cheeks, gentle smile, calm storybook mood. The animal is large "
        "and fills the middle of the page. The sky is plain off-white paper.")
KERJA = {
    "SZ": GAYA.format(a="A baby zebra with soft charcoal stripes stands in side view and turns its head to the viewer, under a flat topped acacia "
                        "tree whose canopy spreads across the top of the page. Two small ochre butterflies fly near its ears.", w="soft charcoal grey"),
    "SR": GAYA.format(a="A chubby baby rhino with warm grey skin and one tiny horn sits facing the viewer. A small peach coloured bird stands on its "
                        "head. Large banana leaves arch in from the top left corner.", w="warm dove grey"),
    "SH": GAYA.format(a="A round baby hippo stands in a pale blue pond among lily pads, smiling to the left. A slender papyrus clump rises behind it "
                        "and a pale crescent moon hangs in the sky.", w="dusty blue"),
    "SL": GAYA.format(a="A sleepy leopard cub with golden fur and soft brown rosettes lies along a thick curved tree branch that crosses the page, "
                        "one paw hanging down. Leafy vines hang from the top.", w="golden honey yellow"),
    "SF": GAYA.format(a="A tall soft pink flamingo stands on one leg in shallow water with a tiny fluffy grey chick beside it. A few rounded clouds "
                        "in pale dusty blue float at the top.", w="dusty rose pink"),
    "SK": GAYA.format(a="A mother koala with fluffy grey fur hugs a pale eucalyptus trunk that runs up the page, with a baby koala riding on her "
                        "back. Long eucalyptus leaves hang from the top.", w="soft silver grey"),
}


def api(laluan, data):
    r = urllib.request.Request(f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/{laluan}", json.dumps(data).encode(),
                               {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(r, timeout=60) as x:
        return json.load(x)


k, benih = sys.argv[1], int(sys.argv[2])
t = time.time()
m = snapshot_download("black-forest-labs/FLUX.2-klein-4B", local_dir="model",
                      allow_patterns=["model_index.json", "scheduler/*", "transformer/*", "vae/*", "text_encoder/*", "tokenizer/*"])
p = Flux2KleinPipeline.from_pretrained(m, transformer=None, vae=None, torch_dtype=torch.bfloat16)
with torch.no_grad():
    emb = p.encode_prompt(KERJA[k])[0]
del p
gc.collect()
print("arahan dibaca", round(time.time() - t), "s", flush=True)
p = Flux2KleinPipeline.from_pretrained(m, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
im = p(prompt_embeds=emb, width=832, height=1248, num_inference_steps=4, guidance_scale=1.0,
       generator=torch.Generator("cpu").manual_seed(benih)).images[0]
b = io.BytesIO()
im.save(b, "PNG")
sha = api("git/blobs", {"content": base64.b64encode(b.getvalue()).decode(), "encoding": "base64"})["sha"]
api("statuses/" + os.environ["GITHUB_SHA"], {"state": "success", "context": f"{k}_{benih}", "description": sha})
print("SIAP", k, benih, round(time.time() - t), "s", flush=True)
