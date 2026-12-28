import hashlib, json, os, urllib.parse, urllib.request

s = chr(47)
H = "https:" + s + s
MOJANG_META = H + "piston-meta." + "mojang.com"
MOJANG_NOTES = H + "launchercontent." + "mojang.com"
PRISM_META = H + "meta." + "prismlauncher.org"
BABRIC_META = H + "meta." + "babric.glass"
BABRIC_MAVEN = H + "maven." + "glass-launcher.net" + s + "babric" + s
BC_BASE = H + "betacraft." + "uk"


def write_json(path, obj):
    if os.path.dirname(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    with open(path, "wb") as f:
        f.write(raw)
    return hashlib.sha256(raw).hexdigest()


def file_sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def add_package(uid, name, sha):
    idx = json.load(open("index.json", "r", encoding="utf-8")) if os.path.exists("index.json") else {"formatVersion": 1, "packages": []}
    pkgs = [p for p in idx.get("packages", []) if p.get("uid") != uid]
    pkgs.append({"name": name, "uid": uid, "sha256": sha})
    idx["packages"] = pkgs
    write_json("index.json", idx)


def classify_mc_type(vid, orig_type):
    low = vid.lower()
    if "combat" in low:
        return "combat-test"
    if "-lwjgl3" in low:
        return "lwjgl3"
    if "unobfuscated" in low:
        return "unobfuscated"
    if "demo" in low or "pc-gamer" in low:
        return "demo"
    if low.startswith("pc-") or low.endswith("-pc"):
        return "pc"
    if low.startswith("rd-"):
        return "pre-classic"
    if "_st" in low or "survival-test" in low:
        return "survival-test"
    if "multiplayer-test" in low or low.startswith((
        "c0.0.15", "c0.0.16", "c0.0.17", "c0.0.18", "c0.0.19",
        "c0.0.20", "c0.0.21", "c0.0.22", "c0.0.23"
    )):
        return "multiplayer-test"
    if low.startswith("c0.") or low.startswith("classic-"):
        return "classic"
    if low.startswith("in-") or low.startswith("indev-"):
        return "indev"
    if low.startswith("inf-") or low.startswith("infdev-"):
        return "infdev"
    if orig_type in ("betacraft", "omniarchive"):
        return orig_type
    return orig_type


def sync_prism_component(uid, display_name, full_sync=True):
    base_url = f"{PRISM_META}{s}v1{s}{uid}"
    try:
        idx_data = fetch_json(f"{base_url}{s}index.json")
        valid_versions = []
        for v in idx_data.get("versions", []):
            ver = v.get("version")
            if not ver:
                continue
            target_file = f"{uid}/{ver}.json"
            if full_sync and not os.path.exists(target_file):
                try:
                    v_data = fetch_json(f"{base_url}{s}{urllib.parse.quote(ver)}.json")
                    write_json(target_file, v_data)
                except Exception:
                    continue
            if os.path.exists(target_file):
                v["sha256"] = file_sha256(target_file)
                if uid == "net.minecraft":
                    v["type"] = classify_mc_type(ver, v.get("type", "release"))
                valid_versions.append(v)
        idx_data["versions"] = valid_versions
        idx_sha = write_json(f"{uid}/index.json", idx_data)
        add_package(uid, idx_data.get("name", display_name), idx_sha)
        print(f"Synced {uid}: {len(valid_versions)}")
        return idx_data
    except Exception as e:
        print(f"Error {uid}:", e)
        return None


for comp_uid, comp_name in [
    ("org.lwjgl3", "LWJGL 3"),
    ("org.lwjgl", "LWJGL 2"),
    ("net.minecraft.java", "Java Runtimes"),
    ("net.minecraftforge", "Forge"),
    ("net.neoforged", "NeoForge"),
    ("net.fabricmc.fabric-loader", "Fabric Loader"),
    ("net.fabricmc.intermediary", "Intermediary Mappings"),
    ("org.quiltmc.quilt-loader", "Quilt Loader"),
    ("com.mumfrey.liteloader", "LiteLoader"),
]:
    sync_prism_component(comp_uid, comp_name, full_sync=True)

mc_idx_path = "net.minecraft/index.json"
existing_mc = json.load(open(mc_idx_path, "r", encoding="utf-8")).get("versions", []) if os.path.exists(mc_idx_path) else []
mc_map = {}
for v in existing_mc:
    vid = v["version"]
    t_file = f"net.minecraft/{vid}.json"
    if os.path.exists(t_file):
        v["sha256"] = file_sha256(t_file)
        v["type"] = classify_mc_type(vid, v.get("type", "release"))
        mc_map[vid] = v

prism_mc = sync_prism_component("net.minecraft", "Minecraft", full_sync=True)
if prism_mc:
    for v in prism_mc.get("versions", []):
        vid = v["version"]
        t_file = f"net.minecraft/{vid}.json"
        if os.path.exists(t_file):
            v["sha256"] = file_sha256(t_file)
            v["type"] = classify_mc_type(vid, v.get("type", "release"))
            mc_map[vid] = v

try:
    manifest = fetch_json(f"{MOJANG_META}{s}mc{s}game{s}version_manifest_v2.json")
    for v in manifest.get("versions", []):
        vid = v["id"]
        t_file = f"net.minecraft/{vid}.json"
        vtype = classify_mc_type(vid, v["type"])
        if vid not in mc_map or not os.path.exists(t_file):
            v_detail = fetch_json(v["url"])
            v_obj = {
                "formatVersion": 1, "name": "Minecraft", "uid": "net.minecraft", "version": vid,
                "releaseTime": v["releaseTime"], "type": vtype,
                "mainClass": v_detail.get("mainClass", "net.minecraft.client.main.Main"),
                "assetIndex": v_detail.get("assetIndex", {}),
                "mainJar": {
                    "downloads": {"artifact": v_detail.get("downloads", {}).get("client", {})},
                    "name": f"com.mojang:minecraft:{vid}:client"
                },
                "libraries": v_detail.get("libraries", [])
            }
            sha = write_json(t_file, v_obj)
            mc_map[vid] = {"version": vid, "type": vtype, "releaseTime": v["releaseTime"], "sha256": sha}
except Exception as e:
    print("Mojang error:", e)

try:
    bc_repo = fetch_json(f"{BC_BASE}{s}versions{s}index.json")
    for entry in bc_repo if isinstance(bc_repo, list) else bc_repo.get("versions", []):
        vid = entry.get("id") or entry.get("version")
        dl_url = entry.get("url") or entry.get("client")
        if not vid or not dl_url or vid in mc_map:
            continue
        r_time = entry.get("releaseTime", "2010-01-01T00:00:00+00:00")
        v_obj = {
            "formatVersion": 1, "name": "Minecraft", "uid": "net.minecraft", "version": vid,
            "releaseTime": r_time, "type": "betacraft",
            "mainClass": "net.minecraft.client.Minecraft",
            "mainJar": {
                "downloads": {"artifact": {"url": dl_url}},
                "name": f"com.mojang:minecraft:{vid}:client"
            },
            "libraries": [{"name": "org.lwjgl:lwjgl:2.9.4-nightly-20150209"}]
        }
        sha = write_json(f"net.minecraft/{vid}.json", v_obj)
        mc_map[vid] = {"version": vid, "type": "betacraft", "releaseTime": r_time, "sha256": sha}
except Exception as e:
    print("BetaCraft note:", e)

all_mc = sorted(mc_map.values(), key=lambda x: x.get("releaseTime", ""), reverse=True)
if all_mc:
    mc_sha = write_json(mc_idx_path, {"formatVersion": 1, "name": "Minecraft", "uid": "net.minecraft", "versions": all_mc})
    add_package("net.minecraft", "Minecraft", mc_sha)

try:
    notes = fetch_json(f"{MOJANG_NOTES}{s}javaPatchNotes.json")
    upd_map = {}
    for entry in notes.get("entries", []):
        ver = entry.get("version", "").strip()
        title = entry.get("title", "").strip()
        if ver and title:
            upd_map[ver] = title
    write_json("net.minecraft/updates.json", {"formatVersion": 1, "updates": upd_map})
except Exception as e:
    print("Patch notes error:", e)

for b_inter_uid in ["babric.intermediary", "babric/intermediary"]:
    bi_sha = write_json(f"{b_inter_uid}/b1.7.3.json", {
        "formatVersion": 1, "name": "Babric Intermediary", "uid": b_inter_uid, "version": "b1.7.3",
        "releaseTime": "2024-01-01T00:00:00+00:00", "requires": [{"equals": "b1.7.3", "uid": "net.minecraft"}],
        "libraries": [{"name": "babric:intermediary:b1.7.3", "url": BABRIC_MAVEN}],
        "+tweakers": ["net.fabricmc.loader.launch.knot.KnotTweaker"]
    })
    bi_idx_sha = write_json(f"{b_inter_uid}/index.json", {
        try:
    lw2_url = f"{PRISM_META}{s}v1{s}org.lwjgl{s}2.9.4-nightly-20150209.json"
    lw2_data = fetch_json(lw2_url)
    lw2_sha = write_json("org.lwjgl/2.9.4-nightly-20150209.json", lw2_data)
    lw2_idx_path = "org.lwjgl/index.json"
    lw2_idx = json.load(open(lw2_idx_path, "r", encoding="utf-8")) if os.path.exists(lw2_idx_path) else {"formatVersion": 1, "name": "LWJGL 2", "uid": "org.lwjgl", "versions": []}
    lw2_vers = [v for v in lw2_idx.get("versions", []) if v.get("version") != "2.9.4-nightly-20150209"]
    lw2_vers.append({"version": "2.9.4-nightly-20150209", "releaseTime": "2015-02-09T00:00:00+00:00", "sha256": lw2_sha, "recommended": True})
    lw2_idx["versions"] = lw2_vers
    add_package("org.lwjgl", "LWJGL 2", write_json(lw2_idx_path, lw2_idx))
except Exception as e:
    print("LWJGL 2.9.4 sync note:", e)

for b_inter_uid in ["babric.intermediary", "babric/intermediary"]:
    bi_sha = write_json(f"{b_inter_uid}/b1.7.3.json", {
        "formatVersion": 1, "name": "Babric Intermediary", "uid": b_inter_uid, "version": "b1.7.3",
        "releaseTime": "2024-01-01T00:00:00+00:00", "requires": [{"equals": "b1.7.3", "uid": "net.minecraft"}],
        "libraries": [{"name": "babric:intermediary:b1.7.3", "url": BABRIC_MAVEN}],
        "+tweakers": ["net.fabricmc.loader.launch.knot.KnotTweaker"]
    })
    bi_idx_sha = write_json(f"{b_inter_uid}/index.json", {
        "formatVersion": 1, "name": "Babric Intermediary", "uid": b_inter_uid,
        "versions": [{"version": "b1.7.3", "releaseTime": "2024-01-01T00:00:00+00:00", "requires": [{"equals": "b1.7.3", "uid": "net.minecraft"}], "sha256": bi_sha, "recommended": True}]
    })
    add_package(b_inter_uid, "Babric Intermediary", bi_idx_sha)

babric_versions = [("0.16.10", "babric:fabric-loader:0.16.10"), ("0.15.11", "babric:fabric-loader:0.15.11")]
try:
    babric_meta = fetch_json(f"{BABRIC_META}{s}v2{s}versions{s}loader")
    fetched_b = [(v.get("version"), v.get("maven")) for v in babric_meta if v.get("version")]
    if fetched_b:
        babric_versions = fetched_b
except Exception:
    pass

for uid, bname, reqs in [
    ("babric.fabric-loader", "Babric", [{"uid": "babric.intermediary"}]),
    ("babric/fabric-loader", "Babric", [{"uid": "babric/intermediary"}]),
    ("babric.bta", "Babric (BTA)", [])
]:
    b_vers = []
    for i, (ver_str, mvn) in enumerate(babric_versions):
        v_obj = {
            "formatVersion": 1, "name": bname, "uid": uid, "version": ver_str,
            "releaseTime": "2024-01-01T00:00:00+00:00", "requires": reqs,
            "mainClass": "net.fabricmc.loader.impl.launch.knot.KnotClient",
            "libraries": [
                {"name": mvn or f"babric:fabric-loader:{ver_str}", "url": BABRIC_MAVEN},
                {"name": "org.ow2.asm:asm:9.7", "url": "https://maven.org"},
                {"name": "org.ow2.asm:asm-analysis:9.7", "url": "https://maven.org"},
                {"name": "org.ow2.asm:asm-commons:9.7", "url": "https://maven.org"},
                {"name": "org.ow2.asm:asm-tree:9.7", "url": "https://maven.org"},
                {"name": "org.ow2.asm:asm-util:9.7", "url": "https://maven.org"},
                {"name": "net.fabricmc:sponge-mixin:0.15.3+mixin.0.8.7", "url": "https://fabricmc.net"}
            ]
        }
        sha = write_json(f"{uid}/{ver_str}.json", v_obj)
        b_vers.append({"version": ver_str, "releaseTime": "2024-01-01T00:00:00+00:00", "requires": reqs, "sha256": sha, "recommended": i == 0})
    if b_vers:
        idx_sha = write_json(f"{uid}/index.json", {"formatVersion": 1, "name": bname, "uid": uid, "versions": b_vers})
        add_package(uid, bname, idx_sha)

for uid, lname, lver, req_mc in [
    ("net.modificationstation.stationapi", "StationAPI", "2.0-alpha.3", "b1.7.3"),
    ("com.risugami.modloader", "ModLoader", "b1.7.3", "b1.7.3"),
    ("org.dimdev.rift", "Rift", "1.0.4-77", "1.13.2"),
    ("com.unascribed.nilloader", "NilLoader", "1.3.6", None),
    ("com.cleanroommc.cleanroom", "Cleanroom", "0.2.4-alpha", "1.12.2"),
    ("net.legacyfabric.fabric-loader", "Legacy Fabric", "0.16.10", None),
    ("net.ornithemc.osl", "OrnitheMC", "0.16.10", None),
]:
    reqs = [{"equals": req_mc, "uid": "net.minecraft"}] if req_mc else []
    v_obj = {"formatVersion": 1, "name": lname, "uid": uid, "version": lver, "releaseTime": "2023-01-01T00:00:00+00:00", "requires": reqs}
    sha = write_json(f"{uid}/{lver}.json", v_obj)
    idx_sha = write_json(f"{uid}/index.json", {"formatVersion": 1, "name": lname, "uid": uid, "versions": [{"version": lver, "releaseTime": "2023-01-01T00:00:00+00:00", "requires": reqs, "sha256": sha, "recommended": True}]})
    add_package(uid, lname, idx_sha)

print("All done cleanly!")


