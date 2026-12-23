#!/usr/bin/env python3
"""Pinterest API v5 untuk Wallmotto: OAuth, papan, pin.
Token disimpan di luar repo: $PIN_TOKEN_DIR/.token.json (lalai /mnt/project-files/pinterest).
Skrip ini TIDAK pernah mencetak token atau rahsia."""
import base64, json, os, re, secrets, sys, time, urllib.parse
import requests

SANDBOX = os.environ.get("PIN_SANDBOX") == "1"  # Trial: pin hanya boleh dicipta di sandbox
API = "https://api-sandbox.pinterest.com/v5" if SANDBOX else "https://api.pinterest.com/v5"
DIR = os.environ.get("PIN_TOKEN_DIR", "/mnt/project-files/pinterest")
TOK = os.path.join(DIR, ".token.json")
STATE = os.path.join(DIR, ".state")
SBX = os.path.join(DIR, ".sandbox_token")  # token sandbox dari App console (Configure)
REDIRECT = "https://wallmotto.com/"
SCOPES = "boards:read,boards:write,pins:read,pins:write,user_accounts:read"


def creds():
    cid = os.environ.get("PINTEREST_APP_ID", "").strip()
    sec = os.environ.get("PINTEREST_APP_SECRET", "").strip()
    if not sec:  # env diisi dalam satu baris: "1657800, PINTEREST_APP_SECRET = xxx"
        m = re.search(r"SECRET\s*=\s*([0-9a-fA-F]+)", cid)
        if m:
            sec = m.group(1)
    m = re.match(r"\d+", cid)
    cid = m.group(0) if m else cid
    if not cid or not sec:
        sys.exit("PINTEREST_APP_ID / PINTEREST_APP_SECRET tiada dalam persekitaran")
    return cid, sec


def simpan(d):
    d["disimpan"] = int(time.time())
    fd = os.open(TOK, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(d, f)


def baca():
    with open(TOK) as f:
        return json.load(f)


def token_post(data):
    cid, sec = creds()
    auth = base64.b64encode(f"{cid}:{sec}".encode()).decode()
    r = requests.post(f"{API}/oauth/token", data=data, timeout=30,
                      headers={"Authorization": f"Basic {auth}"})
    if r.status_code != 200:
        sys.exit(f"token gagal {r.status_code}: {r.text[:300]}")
    return r.json()


def tamat_info(t):
    now = int(time.time())
    a = t.get("expires_in", 0) - (now - t["disimpan"])
    rr = t.get("refresh_token_expires_in", 0) - (now - t.get("refresh_disimpan", t["disimpan"]))
    return f"access baki {a//86400} hari, refresh baki {rr//86400} hari, skop: {t.get('scope')}"


def akses():
    if SANDBOX:
        return open(SBX).read().strip()
    t = baca()
    if t.get("expires_in", 0) - (int(time.time()) - t["disimpan"]) < 3 * 86400:
        segar()
        t = baca()
    return t["access_token"]


def segar():
    t = baca()
    n = token_post({"grant_type": "refresh_token", "refresh_token": t["refresh_token"],
                    "continuous_refresh": "true"})
    if "refresh_token" not in n:  # refresh token lama kekal sah
        n["refresh_token"] = t["refresh_token"]
        n["refresh_token_expires_in"] = t.get("refresh_token_expires_in")
        n["refresh_disimpan"] = t.get("refresh_disimpan", t["disimpan"])
    else:
        n["refresh_disimpan"] = int(time.time())
    simpan(n)
    print("token disegarkan;", tamat_info(baca()))


def call(method, path, **kw):
    r = requests.request(method, f"{API}{path}", timeout=60,
                         headers={"Authorization": f"Bearer {akses()}"}, **kw)
    try:
        j = r.json()
    except ValueError:
        j = {"teks": r.text[:300]}
    if r.status_code >= 300:
        sys.exit(f"{method} {path} -> {r.status_code}: {json.dumps(j)[:500]}")
    return j


def main(a):
    c = a[0] if a else "bantuan"
    if c == "url":
        cid, _ = creds()
        st = secrets.token_urlsafe(16)
        open(STATE, "w").write(st)
        q = urllib.parse.urlencode({"client_id": cid, "redirect_uri": REDIRECT,
                                    "response_type": "code", "scope": SCOPES, "state": st})
        print(f"https://www.pinterest.com/oauth/?{q}")
    elif c == "tukar":  # tukar "<URL redirect penuh>"
        q = urllib.parse.parse_qs(urllib.parse.urlparse(a[1]).query)
        if q.get("state", [""])[0] != open(STATE).read().strip():
            sys.exit("state tidak padan; jana pautan baharu dengan 'url'")
        t = token_post({"grant_type": "authorization_code", "code": q["code"][0],
                        "redirect_uri": REDIRECT})
        t["refresh_disimpan"] = int(time.time())
        simpan(t)
        os.remove(STATE)
        print("token disimpan;", tamat_info(baca()))
    elif c == "simpan-sandbox":  # token dibaca dari stdin, tidak dicetak
        tok = sys.stdin.read().strip()
        fd = os.open(SBX, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(tok)
        print("token sandbox disimpan, panjang", len(tok))
    elif c == "segar":
        segar()
    elif c == "status":
        print(tamat_info(baca()))
    elif c == "saya":
        u = call("GET", "/user_account")
        print({k: u.get(k) for k in ("username", "account_type", "website_url")})
    elif c == "papan":
        for b in call("GET", "/boards", params={"page_size": 100}).get("items", []):
            print(b["id"], b.get("privacy"), b["name"])
    elif c == "cipta-papan":  # cipta-papan "Nama" "Huraian"
        b = call("POST", "/boards", json={"name": a[1], "description": a[2] if len(a) > 2 else "",
                                           "privacy": "PUBLIC"})
        print(b["id"], b["name"])
    elif c == "pin":  # pin <fail.json> : {board_id,title,description,link,alt_text,image_url}
        p = json.load(open(a[1]))
        body = {"board_id": p["board_id"], "title": p["title"][:100],
                "description": p["description"][:800], "link": p["link"],
                "alt_text": p.get("alt_text", "")[:500],
                "media_source": {"source_type": "image_url", "url": p["image_url"]}}
        r = call("POST", "/pins", json=body)
        print(json.dumps({k: r.get(k) for k in ("id", "board_id", "title", "link", "created_at")}))
    elif c == "pins":
        for p in call("GET", "/pins", params={"page_size": 50}).get("items", []):
            print(p["id"], p.get("created_at"), p.get("title"), p.get("link"))
    else:
        print(__doc__)
        print("arahan: url | tukar <URL> | segar | status | saya | papan | cipta-papan <nama> [huraian] | pin <fail.json> | pins")


if __name__ == "__main__":
    main(sys.argv[1:])
