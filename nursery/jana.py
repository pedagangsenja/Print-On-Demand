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
    "PD": GAYA.format(a='A baby giant panda with black ears, black eye patches, black arms and legs and a white round tummy sits on the grass facing forward, holding one short green bamboo stalk with leaves in its two paws, two feet in front, happy closed eyes. A small grove of tall natural green bamboo with jointed stems and leafy tips grows from the ground at the left side up past the top of the page.', w=', soft black'),
    "TG": GAYA.format(a='Bright daytime. A baby tiger cub in soft honey orange with simple brown stripes and a cream muzzle and tummy stands on the grass on four short chubby legs, body seen from the side, head turned to the viewer with a gentle smile, one striped tail curved up behind it. A natural leafy tree with a brown trunk and a soft rounded crown stands behind at the upper right.', w=', soft orange'),
    "SX": GAYA.format(a='A baby sloth in warm beige brown with a cream face and dark eye stripes hangs upside down below one thick horizontal tree branch near the upper middle, holding the branch with two arms and two legs, each with curved claws, its round smiling face turned to the viewer. The branch grows from a big natural tree trunk at the right side of the page, with leafy twigs.', w=''),
    "TC": GAYA.format(a='A baby toucan with a soft charcoal body, cream chest and one big rounded beak in honey yellow and peach sits on a thick tree branch, seen from the side, two small feet holding the branch, one wing folded, one short tail. The branch grows from a natural tree trunk at the left side of the page, with a few green leaves and two peach blossoms.', w=', soft charcoal'),
    "CR": GAYA.format(a='Bright sunny daytime. A chubby baby crocodile in soft sage green with a cream tummy lies on a sandy river bank beside a pale blue river, seen from the side, four short legs, one long tail with small soft bumps along the back, mouth closed in a gentle smile, head turned a little to the viewer. A round honey sun with a smiling face and short rays and one pale cloud are at the upper right.', w=', pale dusty blue'),
    "MK": GAYA.format(a='Bright daytime. Two baby meerkats in warm sandy beige with dark eye patches stand upright side by side on a low smooth sandy mound, each on two feet with two small paws held in front of its tummy, looking at the viewer and smiling. A rounded acacia tree with a brown trunk stands behind them at the upper left. A round honey sun is at the upper right.', w=', sand'),
    "EL": GAYA.format(a='Bright daytime. A baby elephant in soft warm grey with large peach pink inner ears walks through the grass on four short chubby legs, body seen from the side, trunk hanging down and curling at the tip around one small peach flower, small tail, happy closed eye. Two small honey and white butterflies fly above its back. A round honey sun and one pale cloud are at the upper right.', w=', pale dusty blue'),
    "GF": GAYA.format(a='A baby giraffe in cream with simple caramel patches lies resting on the grass with its four legs folded under its body, its long neck upright, two small horns and two ears, head turned to the viewer with happy closed eyes and a gentle smile. A natural acacia tree with a brown trunk and soft rounded crown stands behind at the upper left.', w=''),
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
