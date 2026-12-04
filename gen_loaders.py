import json
import os

MY_MAVEN = "https://" + "serafumsc.github.io/meta/maven/"
FABRIC_MAVEN = "https://" + "maven.fabricmc.net/"
CENTRAL_MAVEN = "https://" + "repo1.maven.org/maven2/"
ORNITHE_MAVEN = "https://" + "maven.ornithemc.net/releases/"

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

# 1. BABRIC
os.makedirs("babric.loader", exist_ok=True)
v_babric = "0.15.6-babric.2"
pkg_babric = {
    "formatVersion": 1,
    "name": "Babric Loader",
    "uid": "babric.loader",
    "version": v_babric,
    "releaseTime": "2024-06-01T00:00:00+00:00",
    "mainClass": "net.fabricmc.loader.impl.launch.knot.KnotClient",
    "libraries": [
        {"name": f"babric:fabric-loader:{v_babric}", "url": MY_MAVEN},
        {"name": "babric:intermediary-master:b1.7.3+build.2", "url": MY_MAVEN}
    ] + COMMON_LIBS
}
json.dump(pkg_babric, open(f"babric.loader/{v_babric}.json", "w"), indent=2)
json.dump({"formatVersion": 1, "name": "Babric", "uid": "babric.loader", "versions": [{"version": v_babric, "type": "release", "releaseTime": "2024-06-01T00:00:00+00:00"}]}, open("babric.loader/index.json", "w"), indent=2)
print("OK: Babric")

# 2. ORNITHE
os.makedirs("net.ornithemc.osl", exist_ok=True)
v_orn = "0.15.11"
pkg_orn = {
    "formatVersion": 1,
    "name": "Ornithe",
    "uid": "net.ornithemc.osl",
    "version": v_orn,
    "releaseTime": "2024-06-01T00:00:00+00:00",
    "mainClass": "net.fabricmc.loader.impl.launch.knot.KnotClient",
    "libraries": [
        {"name": f"net.fabricmc:fabric-loader:{v_orn}", "url": FABRIC_MAVEN},
        {"name": "net.ornithemc:calamus-intermediary:b1.7.3+build.4", "url": ORNITHE_MAVEN}
    ] + COMMON_LIBS
}
json.dump(pkg_orn, open(f"net.ornithemc.osl/{v_orn}.json", "w"), indent=2)
json.dump({"formatVersion": 1, "name": "Ornithe", "uid": "net.ornithemc.osl", "versions": [{"version": v_orn, "type": "release", "releaseTime": "2024-06-01T00:00:00+00:00"}]}, open("net.ornithemc.osl/index.json", "w"), indent=2)
print("OK: Ornithe")

# 3. LEGACY FABRIC
os.makedirs("net.legacyfabric.fabric-loader", exist_ok=True)
v_lf = "0.15.11"
pkg_lf = {
    "formatVersion": 1,
    "name": "Legacy Fabric",
    "uid": "net.legacyfabric.fabric-loader",
    "version": v_lf,
    "releaseTime": "2024-06-01T00:00:00+00:00",
    "mainClass": "net.fabricmc.loader.impl.launch.knot.KnotClient",
    "libraries": [
        {"name": f"net.fabricmc:fabric-loader:{v_lf}", "url": FABRIC_MAVEN}
    ] + COMMON_LIBS
}
json.dump(pkg_lf, open(f"net.legacyfabric.fabric-loader/{v_lf}.json", "w"), indent=2)
json.dump({"formatVersion": 1, "name": "Legacy Fabric", "uid": "net.legacyfabric.fabric-loader", "versions": [{"version": v_lf, "type": "release", "releaseTime": "2024-06-01T00:00:00+00:00"}]}, open("net.legacyfabric.fabric-loader/index.json", "w"), indent=2)
print("OK: Legacy Fabric")
