import json, urllib.request

ORN_MAVEN = "https://" + "maven.ornithemc.net/releases/"
candidates = [
    "net.ornithemc:calamus-intermediary:b1.7.3+build.1",
    "net.ornithemc:calamus-intermediary:b1.7.3+build.2",
    "net.ornithemc:calamus-intermediary:b1.7.3+build.3",
    "net.ornithemc:calamus-intermediary-gen2:b1.7.3+build.1",
    "net.ornithemc:calamus-intermediary-gen2:b1.7.3+build.2"
]

found = None
for c in candidates:
    grp, art, ver = c.split(":")
    path = f"{grp.replace('.', '/')}/{art}/{ver}/{art}-{ver}.jar"
    try:
        urllib.request.urlopen(ORN_MAVEN + path, timeout=5)
        found = c
        print("OK FOUND:", found)
        break
    except Exception:
        pass

if found:
    idx = json.load(open("net.ornithemc.osl/index.json"))
    for v in idx["versions"]:
        ver = v["version"]
        pkg = json.load(open(f"net.ornithemc.osl/{ver}.json"))
        for lib in pkg["libraries"]:
            if "calamus-intermediary" in lib["name"]:
                lib["name"] = found
                lib["url"] = ORN_MAVEN
        json.dump(pkg, open(f"net.ornithemc.osl/{ver}.json", "w"), indent=2)
else:
    print("NOT FOUND IN CANDIDATES")
