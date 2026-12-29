import json, urllib.request, concurrent.futures as cf

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}

def check(line):
    dom = line.strip().lower()
    if not dom or dom.startswith("#"):
        return None
    base = dom if dom.startswith("http") else "https://" + dom
    base = base.rstrip("/")
    try:
        req = urllib.request.Request(base + "/products.json?limit=250", headers=UA)
        d = json.loads(urllib.request.urlopen(req, timeout=20).read())
    except Exception:
        return None
    if "products" not in d:
        return None
    n = low = deal = 0
    for p in d["products"]:
        for v in p.get("variants", []):
            n += 1
            try:
                pr = float(v.get("price") or 0)
                cmp_ = float(v.get("compare_at_price") or 0)
            except Exception:
                continue
            if 0 < pr <= 5: low += 1
            if cmp_ and pr and cmp_ >= pr * 3: deal += 1
    return (base, len(d["products"]), n, low, deal)

doms = [l for l in open("candidates.txt", encoding="utf-8") if l.strip() and not l.startswith("#")]

res = []
with cf.ThreadPoolExecutor(12) as ex:
    for r in ex.map(check, doms):
        if r:
            res.append(r)
            print("OK  %-30s %4d prod  %5d var  %3d <5EUR  %3d -70%%" % (
                r[0].replace("https://", ""), r[1], r[2], r[3], r[4]))

res.sort(key=lambda r: -(r[3] + r[4]))
open("shops.txt", "w", encoding="utf-8").write("\n".join(r[0] for r in res) + "\n")
print("\n=== %d boutiques Shopify sur %d candidates -> shops.txt ===" % (len(res), len(doms)))
boutique vue sur un TikTok, un sponsor, un influenceur fr
