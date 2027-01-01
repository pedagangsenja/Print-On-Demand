"""Haiwan cat air nursery (asal kita sendiri, teks ditambah kemudian dengan font). FLUX.2 klein 4B (Apache) atas CPU.
guna: jana.py <kod> <benih>. Hasil = blob git, sha dalam status commit "<kod>_<benih>"."""
import base64, gc, io, json, os, sys, time, urllib.request
import torch
from diffusers import Flux2KleinPipeline
from huggingface_hub import snapshot_download

GAYA = ("Sweet simple watercolor nursery print for a baby room, tall portrait page painted edge to edge on smooth warm ivory paper. {a} The animal "
        "is a cute rounded baby character with a big round head, chubby body and simple smooth shapes, painted in soft matte colour washes with "
        "light dry brush texture, soft edges and no dark outline, tiny black eyes or happy closed curved eyes, a small smile and round peach "
        "blush cheeks. The animal is large in the lower middle of the page. Lush layered jungle undergrowth fills both bottom corners and the "
        "whole bottom edge and runs off the page: tall upright stems with many small paired oval leaves in olive and straw yellow, a few dark "
        "dusty teal monstera leaves with cut slits, small sage fern fronds, and short soft grass in front of the animal's feet. Many leaves of "
        "different small and medium sizes overlap. The sky is clean empty paper with no loose leaves. Limited muted palette: dusty teal "
        "green, olive, straw yellow, caramel, honey, warm grey, peach{w}.")
KERJA = {
    "LM": GAYA.format(a='A baby ring tailed lemur stands on the grass on four slim legs, body seen from the side, soft warm grey back and cream tummy, small pointed fox like white face with black triangle patches around big amber eyes, a small narrow black nose tip, small pointed white ears, and one very long tail with black and white rings raised up in a tall curve behind it, head turned to the viewer with a gentle smile. A natural leafy tree with a brown trunk stands behind at the upper left.', w=', soft charcoal'),
    "CH": GAYA.format(a='A baby chameleon in soft sage green with honey yellow stripes walks on top of a mossy fallen log that lies on the grass across the middle of the page, seen from the side, four short legs standing on the log, a single tail curled in one neat spiral behind it, one big round eye, a small crest on its head, a gentle smile and a peach cheek. The upper half of the page is clean empty paper with a round honey sun with short rays and one pale cloud at the upper right.', w=', pale dusty blue'),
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

# pusingan 4b: badak air sahaja
