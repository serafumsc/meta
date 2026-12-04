import json, os, urllib.request

def fetch(u):
    return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=15).read().decode('utf-8'))

MY_MAVEN = "https://" + "serafumsc.github.io/meta/maven/"
FABRIC_MAVEN = "https://" + "maven.fabricmc.net/"
CENTRAL_MAVEN = "https://" + "repo1.maven.org/maven2/"

COMMON_LIBS = [
    {"name": "org.ow2.asm:asm:9.6", "url": CENTRAL_MAVEN},
    {"name": "org.ow2.asm:asm-analysis:9.6", "url": CENTRAL_MAVEN},
    {"name": "org.ow2.asm:asm-commons:9.6", "url": CENTRAL_MAVEN},
    {"name": "org.ow2.asm:asm-tree:9.6", "url": CENTRAL_MAVEN},
    {"name": "org.ow2.asm:asm-util:9.6", "url": CENTRAL_MAVEN},
    {"name": "net.fabricmc:sponge-mixin:0.13.3+mixin.0.8.5", "url": FABRIC_MAVEN},
    {"name": "net.fabricmc:tiny-mappings-parser:0.3.0+build.17", "url": FABRIC_MAVEN},
    {"name": "net.fabricmc:tiny-remapper:0.8.2", "url": FABRIC_MAVEN},
    {"name": "net.fabricmc:access-widener:2.1.0", "url": FABRIC_MAVEN}
]

# Загружаем полный список версий с официального мета-сервера Fabric (он работает стабильно)
all_loaders = fetch("https://" + "meta.fabricmc.net/v2/versions/loader")

# 1. ORNITHE (все версии Fabric Loader + Calamus из твоего maven)
os.makedirs("net.ornithemc.osl", exist_ok=True)
orn_vers = []
for item in all_loaders[:25]:
    v = item["version"]
    orn_vers.append({"version": v, "type": "release", "releaseTime": "2024-06-01T00:00:00+00:00"})
    pkg = {
        "formatVersion": 1, "name": "Ornithe", "uid": "net.ornithemc.osl", "version": v,
        "releaseTime": "2024-06-01T00:00:00+00:00",
        "mainClass": "net.fabricmc.loader.impl.launch.knot.KnotClient",
        "libraries": [
            {"name": f"net.fabricmc:fabric-loader:{v}", "url": FABRIC_MAVEN},
            {"name": "net.ornithemc:calamus-intermediary:b1.7.3+build.4", "url": MY_MAVEN}
        ] + COMMON_LIBS
    }
    json.dump(pkg, open(f"net.ornithemc.osl/{v}.json", "w"), indent=2)
json.dump({"formatVersion": 1, "name": "Ornithe", "uid": "net.ornithemc.osl", "versions": orn_vers}, open("net.ornithemc.osl/index.json", "w"), indent=2)

# 2. LEGACY FABRIC (все 25 последних версий)
os.makedirs("net.legacyfabric.fabric-loader", exist_ok=True)
lf_vers = []
for item in all_loaders[:25]:
    v = item["version"]
    lf_vers.append({"version": v, "type": "release", "releaseTime": "2024-06-01T00:00:00+00:00"})
    pkg = {
        "formatVersion": 1, "name": "Legacy Fabric", "uid": "net.legacyfabric.fabric-loader", "version": v,
        "releaseTime": "2024-06-01T00:00:00+00:00",
        "mainClass": "net.fabricmc.loader.impl.launch.knot.KnotClient",
        "libraries": [{"name": f"net.fabricmc:fabric-loader:{v}", "url": FABRIC_MAVEN}] + COMMON_LIBS
    }
    json.dump(pkg, open(f"net.legacyfabric.fabric-loader/{v}.json", "w"), indent=2)
json.dump({"formatVersion": 1, "name": "Legacy Fabric", "uid": "net.legacyfabric.fabric-loader", "versions": lf_vers}, open("net.legacyfabric.fabric-loader/index.json", "w"), indent=2)

print("OK: 25 versions generated for Ornithe & Legacy Fabric")
