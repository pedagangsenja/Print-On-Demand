"""Haiwan cat air nursery (asal kita sendiri, teks ditambah kemudian dengan font). FLUX.2 klein 4B (Apache) atas CPU.
guna: jana.py <kod> <benih>. Hasil = blob git, sha dalam status commit "<kod>_<benih>"."""
import base64, gc, io, json, os, sys, time, urllib.request
import torch
from diffusers import Flux2KleinPipeline
from huggingface_hub import snapshot_download

GAYA = ("Sweet simple watercolor nursery print for a baby room, tall portrait page painted edge to edge on warm ivory paper. {a} The animal is a "
        "cute rounded baby character with a very big round head, a small chubby body, short legs and simple smooth shapes, painted as soft "
        "colour washes with blurry gentle edges instead of drawn lines, flat simple fur, tiny black dot eyes or happy closed curved eyes, a "
        "small smile and round peach blush cheeks. The animal is very large and takes up the middle and lower half of the page. Big broad "
        "leaves in two tones, deep dusty teal green and pale straw yellow olive, with thin white veins, rise from the bottom corners and run "
        "off the page edges on the left, right and bottom, above a strip of short soft grass. A couple of single leaf sprigs float in the sky. "
        "Limited muted palette: dusty teal green, pale olive yellow, caramel, honey, warm grey, peach{w}. Mottled watercolor pigment texture.")
KERJA = {
    "SZ": GAYA.format(a="A baby zebra with a few wide soft charcoal stripes sits and smiles with closed happy eyes, under a rounded acacia tree at the "
                        "upper left. One caramel butterfly flies beside its ear.", w=", soft charcoal"),
    "SR": GAYA.format(a="A baby rhino in smooth warm grey with one small rounded horn sits facing forward. A small honey coloured bird stands on its "
                        "head. A large broad banana leaf arches in from the upper left corner.", w=""),
    "SH": GAYA.format(a="A baby hippo in smooth blue grey stands in a small pale blue puddle and smiles. A pale honey crescent moon with a sleepy smiling "
                        "face hangs in the upper right, with two small dusty blue clouds.", w=", dusty blue"),
    "SL": GAYA.format(a="A baby leopard in honey yellow with a few simple caramel spots lies on a thick rounded tree branch, sleeping with closed eyes, "
                        "its short tail hanging down. A leafy vine hangs from the upper right corner.", w=""),
    "SF": GAYA.format(a="A baby flamingo in soft peach pink with a round fluffy body stands on one leg in a small pale blue puddle. Two dusty blue clouds and "
                        "a small honey sun float at the top.", w=", soft pink"),
    "SK": GAYA.format(a="A baby koala in smooth warm grey with big round fluffy ears hugs a pale tree trunk with caramel bands, eyes closed and smiling. "
                        "Broad leaves spread from the top of the trunk.", w=""),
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
