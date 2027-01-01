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
    "SX": GAYA.format(a='A baby sloth in warm beige brown with a cream face and dark eye stripes rests on its tummy on top of one thick horizontal tree branch, hugging the branch, its two long arms hanging down on each side with curved claws, head upright facing the viewer, chin on the branch, sleepy happy closed eyes and a smile. The branch grows from a big natural tree trunk at the right side of the page, with leafy twigs.', w=''),
    "SY": GAYA.format(a='A baby sloth in warm beige brown with a cream face and dark eye stripes climbs a tall natural tree trunk at the right side of the page, seen from the side, its two long arms and two legs wrapped around the trunk with curved claws, head turned to the viewer, upright, happy closed eyes and a smile. The trunk runs up off the top of the page with leafy branches.', w=''),
    "MK": GAYA.format(a='Bright daytime. One slim baby meerkat in warm sandy beige stands tall and upright on two thin feet on a low sandy mound like a lookout, long slender body, narrow pointed face with a small dark nose, small round ears low on the side of its head, dark eye patches, two thin arms folded in front of its tummy, one long thin tail with a dark tip resting on the sand. A rounded acacia tree with a brown trunk stands behind at the upper left. A round honey sun with short rays is at the upper right.', w=', sand'),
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
