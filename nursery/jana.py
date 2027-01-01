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
    "LN": GAYA.format(a='Bright daytime. A baby lion with a soft fluffy caramel mane lies resting on top of a low smooth warm grey rock, body seen from the side, two front paws crossed over the edge of the rock, one tail with a brown tuft lying along the rock, head turned to the viewer with happy closed eyes and a smile. A round honey sun with short rays and one pale cloud are at the upper right.', w=''),
    "MY": GAYA.format(a='A baby monkey in warm caramel brown with a cream face, round ears and a cream tummy sits on top of one thick tree branch facing the viewer, two feet on the branch, holding one small yellow banana in its two hands, one long curled tail hanging down below the branch. The branch grows from a big natural tree trunk at the left side of the page, with leafy twigs above.', w=''),
    "TU": GAYA.format(a='Bright sunny daytime. A baby tortoise in soft olive green with a round domed caramel shell with simple patches walks on the grass, seen from the side, four short legs, one small tail, head up and smiling with a round peach cheek. Three small daisies grow in the grass. A round honey sun with short rays and one pale cloud are at the upper right.', w=''),
    "PR": GAYA.format(a='A baby parrot in soft dusty teal and honey yellow with a cream face, a small rounded peach beak and a long folded tail sits on one thick tree branch, seen from the side, two small feet holding the branch, one wing folded, happy closed eye. The branch grows from a natural tree trunk at the right side of the page, with green leaves and two peach blossoms above.', w=''),
    "RP": GAYA.format(a='A baby red panda in soft rust orange with a cream face, cream eyebrows, pointed ears with cream edges, dark brown legs and one thick striped fluffy tail sits on the grass facing the viewer, two front paws together on its tummy, two feet in front, tail curled around its side, smiling. A natural tree with a brown trunk and a soft rounded crown stands behind at the upper right.', w=', soft rust'),
    "LM": GAYA.format(a='A baby ring tailed lemur in soft warm grey with a cream face, dark eye patches, a cream tummy and one long tail with black and white rings sits on the grass facing the viewer, two hands resting on its knees, two feet in front, the tail standing up in a curve behind it at one side. A natural leafy tree with a brown trunk stands behind at the upper left.', w=', soft charcoal'),
    "FW": GAYA.format(a='Bright daytime. A baby deer fawn in soft caramel with small cream spots on its back, a cream tummy and large ears stands on the grass on four slender legs, body seen from the side, one short tail, head turned to the viewer with a gentle smile. Small peach flowers grow in the grass. A natural leafy tree with a brown trunk stands behind at the upper left.', w=''),
    "CH": GAYA.format(a='A baby chameleon in soft sage green with honey yellow stripes walks along one thick horizontal tree branch, seen from the side, four short legs gripping the branch, one tail curled in a neat spiral, one big round eye, a gentle smile and a peach cheek. The branch grows from a natural tree trunk at the right side of the page, with a few large leaves above.', w=''),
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
