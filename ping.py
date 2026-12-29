import json, os, urllib.request, urllib.error

HOOK = os.environ["HOOK"].strip()
print("longueur URL:", len(HOOK))          # doit faire ~110-130, sinon tronquée

data = json.dumps({"content": "✅ radar branché — le tuyau marche"}).encode("utf-8")

req = urllib.request.Request(
    HOOK,
    data=data,
    method="POST",
    headers={
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) RadarBot/1.0",
    },
)

try:
    with urllib.request.urlopen(req, timeout=15) as r:
        print("status:", r.status)          # 204 = victoire
except urllib.error.HTTPError as e:
    print("HTTP", e.code, e.read().decode("utf-8", "replace"))
    raise
