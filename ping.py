import json, os, urllib.request

HOOK = os.environ["HOOK"]
msg = {"content": "✅ radar branché — le tuyau marche"}
req = urllib.request.Request(
    HOOK,
    json.dumps(msg).encode(),
    {"Content-Type": "application/json"},
)
print("status:", urllib.request.urlopen(req, timeout=15).status)
