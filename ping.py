import json, os, urllib.request, urllib.error

V = "PING-V4"
H = os.environ.get("HOOK", "").strip().strip('"').strip("'")
print(V, "| longueur:", len(H), "| debut:", H[:38] + "…")
p = H.rstrip("/").split("/")
print("segments:", len(p), "| token_len:", len(p[-1]) if p else 0)

data = json.dumps({"username": "Radar",
                   "content": "✅ radar branché (" + V + ")"}).encode()

req = urllib.request.Request(H, data=data, method="POST", headers={
    "Content-Type": "application/json",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) RadarBot/1.0",
})
try:
    with urllib.request.urlopen(req, timeout=20) as r:
        print("VERDICT: OK", r.status)
except urllib.error.HTTPError as e:
    print("VERDICT: FAIL", e.code, "BODY:", e.read().decode("utf-8", "replace")[:400])
except Exception as e:
    print("VERDICT: FAIL", type(e).__name__, e)
