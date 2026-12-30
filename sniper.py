import json, os, time, urllib.request, urllib.error
from datetime import datetime, timezone

V = "SNIPER-V2"
HOOK = os.environ["HOOK"].strip()
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
MAX_POSTS, PER_MSG = 3, 7

shops = [l.strip() for l in open("shops.txt", encoding="utf-8") if l.strip() and not l.startswith("#")]
seen = set()
if os.path.exists("seen.json"):
    try:
        seen = set(json.load(open("seen.json")))
    except Exception:
        seen = set()

def get(u):
    last = "?"
    for _ in range(2):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept": "application/json"})
            return json.loads(urllib.request.urlopen(req, timeout=20).read())
        except Exception as e:
            last = type(e).__name__
            time.sleep(1.5)
    print("  KO", u, last)
    return None

GIFT_TYPES = ("cadeau", "gift", "echantillon", "échantillon", "sample", "goodies")

cands = []
for base in shops:
    b = base.rstrip("/")
    d = get(b + "/products.json?limit=250")
    if not d or "products" not in d:
        continue
    nv = 0
    for p in d["products"]:
        hidden = bool(p.get("template_suffix")) or str(p.get("product_type", "")).lower() in GIFT_TYPES
        ptype = str(p.get("product_type", "")).lower()
        for v in p.get("variants", []):
            nv += 1
            if not v.get("available"):
                continue
            try:
                pr = float(v.get("price") or 0)
                cmp_ = float(v.get("compare_at_price") or 0)
            except Exception:
                continue
            if pr <= 0.01:
                tag = "🎁 0 €" + (" (caché)" if hidden else "")
            elif pr <= 5:
                tag = "🟥 <5 €"
            elif cmp_ and pr and cmp_ >= pr * 3:
                tag = "🟧 -75%+"
            else:
                continue
            key = f"{base}:{v.get('id')}"
            if key in seen or any(key == c[2] for c in cands):
                continue
            host = b.replace("https://", "").replace("http://", "").rstrip("/")
            vid = v.get("id")
            if pr <= 0.01 or ptype in GIFT_TYPES:
                link = f"https://{host}/cart/{vid}:1"
            else:
                link = f"https://{host}/products/{p.get('handle')}?variant={vid}"
            line = (f"{tag} **{str(p.get('title', '?'))[:60]}** — {pr:.2f} €"
                    + (f" ~~{cmp_:.0f} €~~" if cmp_ else "")
                    + f"\n{link}")
            cands.append((pr, line, key))
    print(f"  OK {b}: {len(d['products'])} prod / {nv} var")

cands.sort(key=lambda x: x[0])
print(V, "| shops:", len(shops), "| trouvailles:", len(cands))

def post(txt):
    body = json.dumps({"username": "Radar", "content": txt[:1900],
                       "allowed_mentions": {"parse": []}}).encode()
    req = urllib.request.Request(HOOK, data=body, method="POST",
                                headers={"Content-Type": "application/json", "User-Agent": UA})
    for _ in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status
        except urllib.error.HTTPError as e:
            print("  post", e.code, e.read().decode("utf-8", "replace")[:200])
            if e.code == 429:
                time.sleep(5)
                continue
            return e.code
        except Exception as e:
            print("  post", type(e).__name__, e)
            time.sleep(3)
    return None

to_send = cands[:MAX_POSTS * PER_MSG]
if not to_send:
    print("  rien de neuf ->", post(f"👻 **Radar** : {len(shops)} boutiques scannées, rien de neuf dans le viseur."))
else:
    for i in range(0, len(to_send), PER_MSG):
        chunk = to_send[i:i + PER_MSG]
        head = "🎯 **Radar — trouvailles**" if i == 0 else "🎯 **la suite**"
        print("  message ->", post(head + "\n\n" + "\n\n".join(l for _, l, _ in chunk)))
        time.sleep(2)

for _, _, k in to_send:
    seen.add(k)
json.dump(sorted(seen), open("seen.json", "w"))
with open("log.jsonl", "a", encoding="utf-8") as f:
    for pr, line, _ in to_send:
        f.write(json.dumps({"ts": datetime.now(timezone.utc).isoformat(), "p": pr, "m": line}) + "\n")
for _, _, k in to_send: seen.add(k)
json.dump(sorted(seen), open("seen.json", "w"))
with open("log.jsonl", "a", encoding="utf-8") as f:
    for pr, line, _ in to_send:
        f.write(json.dumps({"ts": datetime.now(timezone.utc).isoformat(), "p": pr, "m": line}) + "\n")
