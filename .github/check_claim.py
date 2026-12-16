import json, re, subprocess, sys, urllib.request
from urllib.parse import urljoin, urlparse

LABEL = "[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?"
NAME_RE = re.compile(f"^{LABEL}[.]{LABEL}[.]{LABEL}$")
RESERVED = {"settings", "home", "help", "registry", "about",
            "newtab", "history", "downloads", "extensions"}
VERIFY = "/.well-known/zanka-verify.txt"

def sh(*a):
    return subprocess.check_output(a, text=True)

def fail(msg):
    print("::error::" + msg)
    sys.exit(1)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None

mb = sh("git", "merge-base", "HEAD", "pr").strip()
if sh("git", "diff", "--name-only", mb, "pr").split() != ["registry.json"]:
    fail("PR must change only registry.json")
old = json.loads(sh("git", "show", mb + ":registry.json"))
try:
    new = json.loads(sh("git", "show", "pr:registry.json"))
except Exception:
    fail("registry.json is not valid JSON")
if not isinstance(new, dict):
    fail("registry.json must be an object")
for k in old:
    if new.get(k) != old[k]:
        fail("existing entry changed or removed: " + k)
added = [k for k in new if k not in old]
if len(added) != 1:
    fail("a claim must add exactly one name")
name, e = added[0], new[added[0]]
if not NAME_RE.match(name) or name.split(".")[0] in RESERVED:
    fail("invalid or reserved name")
if not isinstance(e, dict) or set(e) != {"target", "verify_token"}:
    fail("entry may only have target and verify_token")
tok = e["verify_token"]
if not isinstance(tok, str) or not tok.strip():
    fail("verify_token must be a non-empty string")
if not tok.startswith(name + ":") or len(tok) < len(name) + 9:
    fail("verify_token must be '<name>:<at least 8 characters>'")
u = urlparse(e["target"]) if isinstance(e["target"], str) else None
if not u or u.scheme != "https" or not u.hostname:
    fail("target must be an https URL")
try:
    op = urllib.request.build_opener(NoRedirect)
    txt = op.open(urljoin(e["target"], VERIFY), timeout=15).read().decode()
except Exception as ex:
    fail("verify file not reachable: " + str(ex))
if txt.strip() != tok:
    fail("verify file does not match verify_token")
print("claim ok:", name)
