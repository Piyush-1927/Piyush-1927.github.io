import json
p = "registry.json"
reg = json.load(open(p))
for v in reg.values():
    if isinstance(v, dict) and "status" not in v:
        v["status"] = "confirmation"
        v["verified"] = False
open(p, "w").write(json.dumps(reg, indent=2) + "\n")
