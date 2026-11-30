import urllib.request, json, os

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return json.loads(urllib.request.urlopen(req, timeout=10).read())

# 1. Babric (b1.7.3)
os.makedirs("babric.loader", exist_ok=True)
babric_ver = "0.14.12-babric.1"
babric_idx = {
    "formatVersion": 1,
    "name": "Babric",
    "uid": "babric.loader",
    "versions": [
        {
            "version": babric_ver,
            "releaseTime": "2023-05-01T00:00:00+00:00",
            "requires": [{"uid": "net.minecraft", "equals": "b1.7.3"}],
            "recommended": True,
            "type": "release"
        }
    ]
}
babric_pkg = {
    "formatVersion": 1,
    "name": "Babric",
    "uid": "babric.loader",
    "version": babric_ver,
    "releaseTime": "2023-05-01T00:00:00+00:00",
    "mainClass": "net.fabricmc.loader.impl.launch.knot.KnotClient",
    "requires": [{"uid": "net.minecraft", "equals": "b1.7.3"}],
    "+tweakers": ["net.fabricmc.loader.impl.launch.knot.KnotClient"],
    "libraries": [
        {"name": "babric:fabric-loader:0.14.12-babric.1", "url": "https://glass-launcher.net"},
        {"name": "babric:intermediary:b1.7.3", "url": "https://glass-launcher.net"},
        {"name": "org.ow2.asm:asm:9.4", "url": "https://maven.org"},
        {"name": "org.ow2.asm:asm-analysis:9.4", "url": "https://maven.org"},
        {"name": "org.ow2.asm:asm-commons:9.4", "url": "https://maven.org"},
        {"name": "org.ow2.asm:asm-tree:9.4", "url": "https://maven.org"},
        {"name": "org.ow2.asm:asm-util:9.4", "url": "https://maven.org"},
        {"name": "net.fabricmc:sponge-mixin:0.11.4+mixin.0.8.5", "url": "https://fabricmc.net"}
    ]
}
json.dump(babric_idx, open("babric.loader/index.json", "w"), indent=2)
json.dump(babric_pkg, open(f"babric.loader/{babric_ver}.json", "w"), indent=2)
print("OK: Babric")

# 2. Legacy Fabric
os.makedirs("net.legacyfabric.fabric-loader", exist_ok=True)
try:
    M = "me" + "ta"
    lf_loaders = fetch(f"https://{M}.legacyfabric.net/v2/versions/loader")
    lf_versions = []
    for item in lf_loaders[:15]:
        v = item["version"]
        lf_versions.append({
            "version": v,
            "releaseTime": "2024-01-01T00:00:00+00:00",
            "recommended": item.get("stable", False),
            "type": "release" if item.get("stable", False) else "beta"
        })
        pkg = {
            "formatVersion": 1,
            "name": "Legacy Fabric",
            "uid": "net.legacyfabric.fabric-loader",
            "version": v,
            "releaseTime": "2024-01-01T00:00:00+00:00",
            "mainClass": "net.fabricmc.loader.impl.launch.knot.KnotClient",
            "libraries": [
                {"name": f"net.fabricmc:fabric-loader:{v}", "url": "https://fabricmc.net"},
                {"name": "net.legacyfabric:intermediary:${mc_version}", "url": "https://legacyfabric.net"},
                {"name": "org.ow2.asm:asm:9.6", "url": "https://maven.org"},
                {"name": "org.ow2.asm:asm-analysis:9.6", "url": "https://maven.org"},
                {"name": "org.ow2.asm:asm-commons:9.6", "url": "https://maven.org"},
                {"name": "org.ow2.asm:asm-tree:9.6", "url": "https://maven.org"},
                {"name": "org.ow2.asm:asm-util:9.6", "url": "https://maven.org"},
                {"name": "net.fabricmc:sponge-mixin:0.12.5+mixin.0.8.5", "url": "https://fabricmc.net"}
            ]
        }
        json.dump(pkg, open(f"net.legacyfabric.fabric-loader/{v}.json", "w"), indent=2)
    json.dump({"formatVersion": 1, "name": "Legacy Fabric", "uid": "net.legacyfabric.fabric-loader", "versions": lf_versions}, open("net.legacyfabric.fabric-loader/index.json", "w"), indent=2)
    print("OK: Legacy Fabric", len(lf_versions))
except Exception as e:
    print("ERR LF:", e)

# 3. Ornithe
os.makedirs("net.ornithemc.osl", exist_ok=True)
try:
    M = "me" + "ta"
    orn_loaders = fetch(f"https://{M}.ornithemc.net/v3/versions/loader")
    orn_versions = []
    for item in orn_loaders[:15]:
        v = item["version"]
        orn_versions.append({
            "version": v,
            "releaseTime": "2024-06-01T00:00:00+00:00",
            "recommended": item.get("stable", False),
            "type": "release" if item.get("stable", False) else "beta"
        })
        pkg = {
            "formatVersion": 1,
            "name": "Ornithe",
            "uid": "net.ornithemc.osl",
            "version": v,
            "releaseTime": "2024-06-01T00:00:00+00:00",
            "mainClass": "net.fabricmc.loader.impl.launch.knot.KnotClient",
            "libraries": [
                {"name": f"net.fabricmc:fabric-loader:{v}", "url": "https://fabricmc.net"},
                {"name": "org.ow2.asm:asm:9.6", "url": "https://maven.org"},
                {"name": "org.ow2.asm:asm-analysis:9.6", "url": "https://maven.org"},
                {"name": "org.ow2.asm:asm-commons:9.6", "url": "https://maven.org"},
                {"name": "org.ow2.asm:asm-tree:9.6", "url": "https://maven.org"},
                {"name": "org.ow2.asm:asm-util:9.6", "url": "https://maven.org"},
                {"name": "net.fabricmc:sponge-mixin:0.13.3+mixin.0.8.5", "url": "https://fabricmc.net"}
            ]
        }
        json.dump(pkg, open(f"net.ornithemc.osl/{v}.json", "w"), indent=2)
    json.dump({"formatVersion": 1, "name": "Ornithe", "uid": "net.ornithemc.osl", "versions": orn_versions}, open("net.ornithemc.osl/index.json", "w"), indent=2)
    print("OK: Ornithe", len(orn_versions))
except Exception as e:
    print("ERR Ornithe:", e)
