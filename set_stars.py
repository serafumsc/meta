import json

# Укажи версии, которые должны стоять со звёздочкой (остальные останутся в списке)
RECOMMENDED = {
    "babric.loader": "0.15.6-babric.2",
    "net.ornithemc.osl": "0.16.5",
    "net.legacyfabric.fabric-loader": "0.16.5"
}

for uid, rec_ver in RECOMMENDED.items():
    path = f"{uid}/index.json"
    idx = json.load(open(path))
    for v in idx["versions"]:
        v["recommended"] = (v["version"] == rec_ver)
    json.dump(idx, open(path, "w"), indent=2)
    print(f"OK: {uid} -> star on {rec_ver}")
