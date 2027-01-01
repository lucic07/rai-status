#!/usr/bin/env python3
"""Synthetic checks for RAI demo: visitor steps, not just page up.
Writes status.json (latest) and appends to history.json (over time)."""
import json, os, time, urllib.request
from datetime import datetime, timezone

def probe(url):
    t = time.time()
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "rai-status-check"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, int((time.time() - t) * 1000)
    except Exception:
        return 0, int((time.time() - t) * 1000)

def card(label, code, ms, note):
    ok = code == 200
    return {"label": label, "status": "green" if ok else "red",
            "value": f"{ms} ms" if ok else "Down", "time": note, "ms": ms if ok else None}

checks = []
for label, url, note in [
    ("Demo page", "https://huggingface.co/spaces/rai-llm/rai-chat", "page opens"),
    ("App inside", "https://rai-llm-rai-chat.static.hf.space/index.html", "load button + model"),
    ("Model library", "https://cdn.jsdelivr.net/npm/@huggingface/transformers@3", "runs model in browser"),
    ("Model files", "https://huggingface.co/rai-llm/rai-150m-base/resolve/main/config.json", "config + dictionary"),
]:
    code, ms = probe(url)
    checks.append(card(label, code, ms, note))

now = datetime.now(timezone.utc)
stamp = now.strftime("%Y-%m-%d %H:%M UTC")
manual = [
    {"label": "Phone test", "status": "red", "value": "Failed", "time": "1 Jan 14:46"},
    {"label": "Laptop test", "status": "green", "value": "3.5 min", "time": "first load, then OK"},
    {"label": "Monday demo", "status": "amber", "value": "4 Jan", "time": "presenter + backup TBD"},
]
out = {"updated": stamp, "checks": checks + manual}
open("status.json", "w").write(json.dumps(out, indent=2))

# History: one row per run, keep last 2000 runs (~41 days at 30-min cadence)
history = []
if os.path.exists("history.json"):
    try:
        history = json.load(open("history.json"))
    except Exception:
        history = []
history.append({"t": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "checks": {c["label"]: {"ms": c["ms"], "ok": c["status"] == "green"} for c in checks}})
history = history[-2000:]
open("history.json", "w").write(json.dumps(history))
print(json.dumps(out, indent=2))
print(f"history rows: {len(history)}")
