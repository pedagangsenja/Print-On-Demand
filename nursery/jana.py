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
    "SZ": GAYA.format(a="Bright daytime. A baby zebra with a few wide soft charcoal stripes stands on the grass on four short sturdy legs with four dark hooves, body turned a little to the side with a small tail, face to the viewer, closed happy eyes, beside a rounded acacia tree at the "
                        "upper left. One caramel butterfly flies beside its ear.", w=", soft charcoal"),
    "SR": GAYA.format(a="A baby rhinoceros in smooth warm grey sits facing forward, with one clear ivory white pointed rhino horn standing up on the middle of its nose and a tiny second horn above it. A small honey coloured bird stands on its "
                        "head. Two large broad banana leaves, one teal and one straw yellow, arch in from the upper left corner.", w=""),
    "SH": GAYA.format(a="Bright sunny daytime. A baby hippo calf in soft warm grey with a pink tinted muzzle stands on four short chubby legs in a shallow pale "
                        "blue pond, body seen from the side like a real hippo, head turned to the viewer with a gentle happy smile, tiny round ears and a little tail. "
                        "A round honey yellow sun with a smiling face and short rays shines in the upper right, with one pale cloud beside it.", w=", pale dusty blue"),
    "SJ": GAYA.format(a="Bright sunny daytime. A baby hippo calf in soft warm grey with a pink tinted muzzle relaxes in a pale blue pond, its big round head, "
                        "shoulders and rounded back above the water and the rest hidden under the water, soft ripples around it, closed happy eyes and a gentle smile. "
                        "Two round lily pads and one peach water lily float beside it. A round honey yellow sun with a smiling face and short rays shines in "
                        "the upper right, with one pale cloud beside it.", w=", pale dusty blue"),
    "SL": GAYA.format(a="A baby leopard in warm honey caramel with simple brown spots lies on a thick rounded tree branch, sleeping with closed eyes, "
                        "its short tail hanging down. A leafy vine hangs from the upper right corner.", w=""),
    "SF": GAYA.format(a="A baby flamingo in soft peach pink stands on two long thin straight bird legs, with a long curved S shaped neck, a small round head, "
                        "a short curved beak with a black tip and a round feathered body with one folded wing. A honey sun and two pale clouds are at the top.", w=", soft pink"),
    "SK": GAYA.format(a="A real eucalyptus tree with a smooth pale grey brown trunk grows from the grass at the right side and runs up off the top of the page, with "
                        "two natural side branches carrying hanging clusters of long narrow teal and olive leaves. A baby koala in smooth warm grey with big round "
                        "fluffy ears clings to the side of the trunk, seen from the side, both arms wrapped around the trunk with both paws visible on the bark, "
                        "feet gripping the trunk, eyes closed and smiling.", w=""),
    "SP": GAYA.format(a="A baby koala in smooth warm grey with big round fluffy ears and a white tummy sits on the grass facing forward, holding one small leafy "
                        "eucalyptus sprig in its two paws, two feet in front, eyes closed and smiling. Behind it at the upper left stands a natural eucalyptus tree "
                        "with a pale brown trunk, spreading branches and a full soft leafy crown in teal and olive.", w=""),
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
