"""Simpan hasil sebagai blob git (tiada commit) dan catat sha pada status commit "<nama>".

Artifact Actions tidak boleh dimuat turun dari sesi Claude, tetapi blob boleh. guna: hantar.py <fail> ...
"""
import base64
import json
import os
import sys
import urllib.request

API = f"https://api.github.com/repos/{os.environ.get('GITHUB_REPOSITORY')}/"


def api(laluan, data=None):
    r = urllib.request.Request(API + laluan, json.dumps(data).encode() if data else None, {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(r, timeout=120) as x:
        return json.load(x)


def hantar(f):
    sha = api("git/blobs", {"content": base64.b64encode(open(f, "rb").read()).decode(), "encoding": "base64"})["sha"]
    api("statuses/" + os.environ["GITHUB_SHA"], {"state": "success", "context": os.path.basename(f), "description": sha})
    print(f, sha, flush=True)


if __name__ == "__main__":
    for f in sys.argv[1:]:
        if os.path.exists(f):
            hantar(f)
