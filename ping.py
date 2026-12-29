import json, os, time, urllib.request, urllib.error

H = os.environ["HOOK"].strip().strip('"').strip("'")
print("longueur:", len(H))            # attendu ~110-130
print("debut   :", H[:40] + "…")      # jamais le token en clair (repo public = logs publics)
parts = H.rstrip("/").split("/")
print("segments:", len(parts), "| token:", "ok" if len(parts[-1]) > 50 else "COURT")

BODY = json.dumps({"username": "Radar",
                   "content": "✅ radar branché — le tuyau marche"}).encode()

UAS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) RadarBot/1.0",
    "curl/8.5.0",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
]

ok = False
for i, ua in enumerate(UAS, 1):
    req = urllib.request.Request(H, data=BODY, method="POST", headers={
        "Content-Type": "application/json",
        "Accept": "*/*",
        "User-Agent": ua,
        "Origin": "https://github.com",
    })
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            print(f"essai {i}: {r.status} ✅")
            ok = True
            break
    except urllib.error.HTTPError as e:
        print(f"essai {i}: HTTP {e.code} → {e.read().decode('utf-8','replace')[:300]}")
        if e.code == 429:
            time.sleep(4)
    except Exception as e:
        print(f"essai {i}: {type(e).__name__} {e}")
    time.sleep(2)

if not ok:
    raise SystemExit("les 3 essais ont echoue - lis les lignes '→' ci-dessus")
