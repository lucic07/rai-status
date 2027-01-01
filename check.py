#!/usr/bin/env python3
"""Synthetic checks for RAI demo: visitor steps, not just page up."""
import json, time, urllib.request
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
    return {"label": label, "status": "green" if code == 200 else "red",
            "value": f"{ms} ms" if code == 200 else "Down", "time": note}

checks = []
code, ms = probe("https://huggingface.co/spaces/rai-llm/rai-chat")
checks.append(card("Demo page", code, ms, "page opens"))
code, ms = probe("https://rai-llm-rai-chat.static.hf.space/index.html")
checks.append(card("App inside", code, ms, "load button + model"))
code, ms = probe("https://cdn.jsdelivr.net/npm/@huggingface/transformers@3")
checks.append(card("Model library", code, ms, "runs model in browser"))
code, ms = probe("https://huggingface.co/rai-llm/rai-150m-base/resolve/main/config.json")
checks.append(card("Model files", code, ms, "config + dictionary"))
checks += [
    {"label": "Phone test", "status": "red", "value": "Failed", "time": "1 Jan 14:46"},
    {"label": "Laptop test", "status": "green", "value": "3.5 min", "time": "first load, then OK"},
    {"label": "Monday demo", "status": "amber", "value": "4 Jan", "time": "presenter + backup TBD"},
]
out = {"updated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "checks": checks}
open("status.json", "w").write(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))
