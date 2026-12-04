import json, hashlib

idx = json.load(open("index.json"))
pkgs = {p["uid"]: p for p in idx.get("packages", [])}

for uid, name in [("babric.loader", "Babric"), ("net.ornithemc.osl", "Ornithe"), ("net.legacyfabric.fabric-loader", "Legacy Fabric")]:
    sub = json.load(open(f"{uid}/index.json"))
    for v in sub["versions"]:
        ver = v["version"]
        vdata = open(f"{uid}/{ver}.json", "rb").read()
        v["sha256"] = hashlib.sha256(vdata).hexdigest()
    json.dump(sub, open(f"{uid}/index.json", "w"), indent=2)
    
    data = open(f"{uid}/index.json", "rb").read()
    pkgs[uid] = {"name": name, "uid": uid, "sha256": hashlib.sha256(data).hexdigest()}

idx["packages"] = list(pkgs.values())
json.dump(idx, open("index.json", "w"), indent=2)
print("OK: SHA256 updated")
