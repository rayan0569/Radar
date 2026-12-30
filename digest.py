import json, os, time, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta

V = "DIGEST-V1"
HOOK = (os.environ.get("HOOK_CANAL") or os.environ.get("HOOK", "")).strip()
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) RadarBot/1.0"

cut = datetime.now(timezone.utc) - timedelta(hours=24)
rows = []
if os.path.exists("log.jsonl"):
    for l in open("log.jsonl", encoding="utf-8"):
        try:
            r = json.loads(l)
            if datetime.fromisoformat(r["ts"]) > cut:
                rows.append(r)
        except Exception:
            continue

rows.sort(key=lambda r: r.get("p", 999))
top = rows[:4]

if top:
    head = f"☠️ **Le radar a trouvé ça** — {len(rows)} trouvailles / 24 h"
    body = "\n\n".join(r["m"] for r in top)
else:
    head = "☠️ **Radar**"
    body = "RAS cette nuit — le radar tourne, garde l'œil."

txt = (head + "\n\n" + body)[:1900]
print(V, "| trouvailles 24h:", len(rows), "| envoi:", len(txt), "car")

body = json.dumps({"username": "Radar", "content": txt,
                   "allowed_mentions": {"parse": []}}).encode()
req = urllib.request.Request(HOOK, data=body, method="POST",
    headers={"Content-Type": "application/json", "User-Agent": UA})
for _ in range(3):
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            print("  message ->", r.status)
            break
    except urllib.error.HTTPError as e:
        print("  post", e.code, e.read().decode("utf-8", "replace")[:200])
        if e.code == 429:
            time.sleep(5)
            continue
        break
    except Exception as e:
        print("  post", type(e).__name__, e)
        time.sleep(3)
