import json, subprocess, sys

def names(ref):
    out = subprocess.check_output(["git", "show", ref + ":registry.json"])
    return set(json.loads(out))

def norm(s):
    return s.lower().replace("-", "").translate(str.maketrans("0135", "oles"))

with open(".github/tlds.txt") as f:
    tlds = {l.strip().lower() for l in f if l.strip() and l[0] != "#"}
with open(".github/blocked.txt") as f:
    blocked = {norm(w) for w in f.read().split()}

for n in names("pr") - names("HEAD"):
    parts = n.split(".")
    if parts[-1] not in tlds:
        sys.exit(f"{n}: unknown ending")
    if any(norm(p) in blocked for p in parts[:-1]):
        sys.exit(f"{n}: blocked brand name")
