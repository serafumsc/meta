import json
import os
import urllib.request

def fetch_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode('utf-8'))

COMMON_LIBS = [
    {"name": "org.ow2.asm:asm:9.6", "url": "https://maven.org"},
    {"name": "org.ow2.asm:asm-analysis:9.6", "url": "https://maven.org"},
    {"name": "org.ow2.asm:asm-commons:9.6", "url": "https://maven.org"},
    {"name": "org.ow2.asm:asm-tree:9.6", "url": "https://maven.org"},
    {"name": "org.ow2.asm:asm-util:9.6", "url": "https://maven.org"},
    {"name": "net.fabricmc:sponge-mixin:0.13.3+mixin.0.8.5", "url": "https://fabricmc.net"},
    {"name": "net.fabricmc:tiny-mappings-parser:0.3.0+build.17", "url": "https://fabricmc.net"},
    {"name": "net.fabricmc:tiny-remapper:0.8.2", "url": "https://fabricmc.net"},
    {"name": "net.fabricmc:access-widener:2.1.0", "url": "https://fabricmc.net"}
]

# 1. BABRIC (для Beta 1.7.3 с маппингами Barn)
try:
    os.makedirs("babric.loader", exist_ok=True)
    babric_loaders = fetch_json("https://glass-launcher.net")
    babric_versions = []
    for item in babric_loaders[:15]:
        v = item["version"]
        babric_versions.append({"version": v, "type": "release", "releaseTime": "2024-06-01T00:00:00+00:00"})
        pkg = {
            "formatVersion": 1,
            "name": "Babric Loader",
            "uid": "babric.loader",
            "version": v,
            "releaseTime": "2024-06-01T00:00:00+00:00",
            "mainClass": "net.fabricmc.loader.impl.launch.knot.KnotClient",
            "libraries": [
                {"name": f"babric:fabric-loader:{v}", "url": "https://glass-launcher.net"},
                {"name": "babric:barn:b1.7.3+build.12", "url": "https://glass-launcher.net"}
            ] + COMMON_LIBS
        }
        json.dump(pkg, open(f"babric.loader/{v}.json", "w"), indent=2)
    json.dump({"formatVersion": 1, "name": "Babric", "uid": "babric.loader", "versions": babric_versions}, open("babric.loader/index.json", "w"), indent=2)
    print("OK: Babric", len(babric_versions))
except Exception as e:
    print("ERR Babric:", e)

# 2. ORNITHE (с маппингами Calamus для старых версий)
try:
    os.makedirs("net.ornithemc.osl", exist_ok=True)
    orn_loaders = fetch_json("https://ornithemc.net")
    orn_versions = []
    for item in orn_loaders[:15]:
        v = item["version"]
        orn_versions.append({"version": v, "type": "release", "releaseTime": "2024-06-01T00:00:00+00:00"})
        pkg = {
            "formatVersion": 1,
            "name": "Ornithe",
            "uid": "net.ornithemc.osl",
            "version": v,
            "releaseTime": "2024-06-01T00:00:00+00:00",
            "mainClass": "net.fabricmc.loader.impl.launch.knot.KnotClient",
            "libraries": [
                {"name": f"net.fabricmc:fabric-loader:{v}", "url": "https://fabricmc.net"},
                {"name": "net.ornithemc:calamus-intermediary:b1.7.3+build.4", "url": "https://ornithemc.net"}
            ] + COMMON_LIBS
        }
        json.dump(pkg, open(f"net.ornithemc.osl/{v}.json", "w"), indent=2)
    json.dump({"formatVersion": 1, "name": "Ornithe", "uid": "net.ornithemc.osl", "versions": orn_versions}, open("net.ornithemc.osl/index.json", "w"), indent=2)
    print("OK: Ornithe", len(orn_versions))
except Exception as e:
    print("ERR Ornithe:", e)

# 3. LEGACY FABRIC
try:
    os.makedirs("net.legacyfabric.fabric-loader", exist_ok=True)
    lf_loaders = fetch_json("https://legacyfabric.net")
    lf_versions = []
    for item in lf_loaders[:15]:
        v = item["version"]
        lf_versions.append({"version": v, "type": "release", "releaseTime": "2024-06-01T00:00:00+00:00"})
        pkg = {
            "formatVersion": 1,
            "name": "Legacy Fabric",
            "uid": "net.legacyfabric.fabric-loader",
            "version": v,
            "releaseTime": "2024-06-01T00:00:00+00:00",
            "mainClass": "net.fabricmc.loader.impl.launch.knot.KnotClient",
            "libraries": [
                {"name": f"net.fabricmc:fabric-loader:{v}", "url": "https://fabricmc.net"}
            ] + COMMON_LIBS
        }
        json.dump(pkg, open(f"net.legacyfabric.fabric-loader/{v}.json", "w"), indent=2)
    json.dump({"formatVersion": 1, "name": "Legacy Fabric", "uid": "net.legacyfabric.fabric-loader", "versions": lf_versions}, open("net.legacyfabric.fabric-loader/index.json", "w"), indent=2)
    print("OK: Legacy Fabric", len(lf_versions))
except Exception as e:
    print("ERR Legacy Fabric:", e)

