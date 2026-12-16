import json, subprocess, sys

def names(ref):
    out = subprocess.check_output(["git", "show", ref + ":registry.json"])
    return set(json.loads(out))

with open(".github/tlds.txt") as f:
    tlds = {l.strip().lower() for l in f if l.strip() and l[0] != "#"}

for n in names("pr") - names("HEAD"):
    if n.split(".")[-1] not in tlds:
        sys.exit(f"{n}: unknown ending")
