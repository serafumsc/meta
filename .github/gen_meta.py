import hashlib, json, os, urllib.parse, urllib.request

s = chr(47)
H = "https:" + s + s

def write_json(path, obj):
    if os.path.dirname(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    with open(path, "wb") as f:
        f.write(raw)
    return hashlib.sha256(raw).hexdigest()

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

def sync_prism_component(uid, display_name, full_sync=True):
    base_url = f"{H}meta.prismlauncher.org{s}v1{s}{uid}"
    try:
        idx_data = fetch_json(f"{base_url}{s}index.json")
        versions = idx_data.get("versions", [])
        if full_sync:
            for v in versions:
                ver = v.get("version")
                if not ver:
                    continue
                target_file = f"{uid}/{ver}.json"
                if not os.path.exists(target_file):
                    try:
                        v_data = fetch_json(f"{base_url}{s}{urllib.parse.quote(ver)}.json")
                        sha = write_json(target_file, v_data)
                        v["sha256"] = sha
                    except Exception as ve:
                        print(f"Skip {uid} {ver}:", ve)
        idx_sha = write_json(f"{uid}/index.json", idx_data)
        add_package(uid, idx_data.get("name", display_name), idx_sha)
        print(f"Synced {uid}: {len(versions)} versions")
        return idx_data
    except Exception as e:
        print(f"Prism component sync error ({uid}):", e)
        return None

def get_rel(repo, ext, tag=None):
    u = f"{H}https://github.com{s}repos{s}{repo}{s}releases{s}" + (f"tags{s}{tag}" if tag else "latest")
    h = {"User-Agent": "Mozilla/5.0"}
    t = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if t:
        h["Authorization"] = f"Bearer {t}"
    rel = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=20).read().decode("utf-8"))
    for a in rel.get("assets", []):
        n = a["name"].lower()
        if n.endswith(ext) and "linux" not in n and "mac" not in n and "source" not in n:
            return rel.get("tag_name", "latest"), a["name"], a["browser_download_url"]
    return None, None, None

# 1. Утилиты (Tools)
specs = [
    ("Tool Screen (1.20-1.21+ / Java 17+)", "jojoe77777/Toolscreen", ".jar", None, 17, ["1.20", "1.21"], True, "EyeZoom & screen mirror"),
    ("Ninjabrain Bot (1.16-1.21+ / Java 17+)", "Ninjabrain1/Ninjabrain-Bot", ".jar", None, 17, ["1.16", "1.17", "1.18", "1.19", "1.20", "1.21"], True, "Stronghold calculator"),
    ("Ninjabrain Bot Legacy (Java 8+)", "Ninjabrain1/Ninjabrain-Bot", ".jar", "1.4.2", 8, ["1.16", "1.17", "1.18", "1.19", "1.20"], False, "Stronghold calc for Java 8"),
    ("Jingle (1.16-1.21+ / Java 17+)", "DuncanRuns/Jingle", ".jar", None, 17, ["1.16", "1.17", "1.18", "1.19", "1.20", "1.21"], False, "Speedrun macros & resizer"),
    ("MCEdit Unified (1.0 - 1.12.2)", "Podshot/MCEdit-Unified", ".zip", None, 0, ["1.0.", "1.1.", "1.2.", "1.3.", "1.4.", "1.5.", "1.6.", "1.7.", "1.8.", "1.9.", "1.10.", "1.11.", "1.12."], True, "Classic world editor"),
    ("MCEdit 2 (1.8 - 1.11)", "mcedit/mcedit2", ".exe", "2.0.0-beta14", 0, ["1.8", "1.9", "1.10", "1.11"], False, "MCEdit 2 beta"),
    ("Amulet Editor (1.12 - 1.21+)", "Amulet-Team/Amulet-Map-Editor", ".zip", "0.10.44", 0, ["1.12", "1.13", "1.14", "1.15", "1.16", "1.17", "1.18", "1.19", "1.20", "1.21"], True, "Modern world editor"),
    ("NBTExplorer (All Versions)", "jaquadro/NBTExplorer", ".zip", None, 0, [], False, "NBT & level.dat editor"),
    ("RetroWrapper (Alpha / Beta / Java 8)", "NeRdTheNed/RetroWrapper", ".jar", None, 8, ["a1.", "b1.", "c0.", "inf-", "in-"], True, "Alpha/Beta sound & skin fix")
]
tools_list = []
for lbl, repo, ext, tag, mj, mcv, rec, dsc in specs:
    try:
        v, fn, dl = get_rel(repo, ext, tag)
        if dl:
            tools_list.append({"name": lbl, "version": v, "minJava": mj, "mcVersions": mcv, "recommended": rec, "description": dsc, "filename": fn, "url": dl})
    except Exception as e:
        print("Skip tool:", lbl, e)

if tools_list:
    t_sha = write_json("tools/index.json", {"formatVersion": 1, "tools": tools_list})
    add_package("tools", "Tools", t_sha)

# 2. Паркур-карты
d_path = "worlds/discord.json"
if os.path.exists(d_path):
    d_data = json.load(open(d_path, "r", encoding="utf-8"))
    srv = "Minecraft Parkour Central"
    b_raw = f"{H}https://githubusercontent.com{s}serafumsc{s}meta{s}main{s}worlds{s}files{s}"

    def verif(t):
        low = t.lower()
        if "pandora" in low:
            return "mundell1"
        if "unnerfed" in low and "gcxv" in low:
            return "Hulk1050"
        if "gallopcraft" in low or "evil" in low:
            return "Tyresekyle"
        if "arcade" in low:
            return "natepk"
        if "bonus 11" in low:
            return "Tyresekyle & greypk"
        return "LinkCraft Staff"

    for w in d_data.get("worlds", []):
        if w.get("category") in ("RankUP", "Linkcraft", srv) or w.get("author") == "Fuzzbearplush":
            ttl = w.get("title", "")
            cu = b_raw + urllib.parse.quote(ttl + ".zip")
            w.update({
                "category": srv,
                "author": "Fuzzbearplush",
                "verified_by": verif(ttl),
                "tags": ["Parkour", "RankUP", "Linkcraft"],
                "description": f"Origin server: Linkcraft. Ported to singleplayer by @Fuzzbearplush ({ttl}).",
                "url": cu,
                "versions": [{"label": "1.8.9", "url": cu}]
            })

    ex_urls = {w.get("url", "") for w in d_data.get("worlds", [])}
    if os.path.isdir("worlds/files"):
        for fn in sorted(os.listdir("worlds/files")):
            if not fn.endswith(".zip") or fn.startswith("discord_"):
                continue
            u = b_raw + urllib.parse.quote(fn)
            if u in ex_urls:
                continue
            ttl = fn[:-4]
            d_data["worlds"].append({
                "title": ttl,
                "author": "Fuzzbearplush",
                "verified_by": verif(ttl),
                "mc_version": "1.8.9",
                "category": srv,
                "tags": ["Parkour", "RankUP", "Linkcraft"],
                "description": f"Origin server: Linkcraft. Ported to singleplayer by @Fuzzbearplush ({ttl}).",
                "url": u,
                "versions": [{"label": "1.8.9", "url": u}]
            })
    write_json(d_path, d_data)

# 3. Базовые компоненты из meta.prismlauncher.org (LWJGL 2/3, Java и стандартные загрузчики)
for comp_uid, comp_name in [
    ("org.lwjgl3", "LWJGL 3"),
    ("org.lwjgl", "LWJGL 2"),
    ("net.minecraft.java", "Java Runtimes"),
    ("net.minecraftforge", "Forge"),
    ("net.neoforged", "NeoForge"),
    ("org.quiltmc.quilt-loader", "Quilt Loader"),
    ("com.mumfrey.liteloader", "LiteLoader"),
]:
    sync_prism_component(comp_uid, comp_name, full_sync=True)

# 4. Версии Minecraft (Prism + Mojang piston-meta для 26.4 / 26.4.1+ + BetaCraft)
mc_idx_path = "net.minecraft/index.json"
existing_mc = json.load(open(mc_idx_path, "r", encoding="utf-8")).get("versions", []) if os.path.exists(mc_idx_path) else []
mc_map = {v["version"]: v for v in existing_mc}

prism_mc = sync_prism_component("net.minecraft", "Minecraft", full_sync=True)
if prism_mc:
    for v in prism_mc.get("versions", []):
        mc_map[v["version"]] = v

try:
    manifest = fetch_json(f"{H}https://mojang.com{s}mc{s}game{s}version_manifest_v2.json")
    for v in manifest.get("versions", []):
        vid = v["id"]
        if vid not in mc_map or not os.path.exists(f"net.minecraft/{vid}.json"):
            v_detail = fetch_json(v["url"])
            v_obj = {
                "formatVersion": 1, "name": "Minecraft", "uid": "net.minecraft", "version": vid,
                "releaseTime": v["releaseTime"], "type": v["type"],
                "mainClass": v_detail.get("mainClass", "net.minecraft.client.main.Main"),
                "assetIndex": v_detail.get("assetIndex", {}),
                "mainJar": {"downloads": {"artifact": v_detail.get("downloads", {}).get("client", {})}, "name": f"com.mojang:minecraft:{vid}:client"},
                "libraries": v_detail.get("libraries", [])
            }
            sha = write_json(f"net.minecraft/{vid}.json", v_obj)
            mc_map[vid] = {"version": vid, "type": v["type"], "releaseTime": v["releaseTime"], "sha256": sha}
except Exception as e:
    print("Mojang manifest sync error:", e)

try:
    bc_repo = fetch_json(f"{H}betacraft.uk{s}versions{s}index.json")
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
            "mainJar": {"downloads": {"artifact": {"url": dl_url}}, "name": f"com.mojang:minecraft:{vid}:client"},
            "libraries": [{"name": "org.lwjgl:lwjgl:2.9.4-nightly-20150209"}]
        }
        sha = write_json(f"net.minecraft/{vid}.json", v_obj)
        mc_map[vid] = {"version": vid, "type": "betacraft", "releaseTime": r_time, "sha256": sha}
except Exception as e:
    print("BetaCraft archive sync note:", e)

all_mc = sorted(mc_map.values(), key=lambda x: x.get("releaseTime", ""), reverse=True)
if all_mc:
    mc_sha = write_json(mc_idx_path, {"formatVersion": 1, "name": "Minecraft", "uid": "net.minecraft", "versions": all_mc})
    add_package("net.minecraft", "Minecraft", mc_sha)

try:
    notes = fetch_json(f"{H}https://mojang.com{s}javaPatchNotes.json")
    upd_map = {}
    for entry in notes.get("entries", []):
        ver = entry.get("version", "").strip()
        title = entry.get("title", "").strip()
        if ver and title:
            upd_map[ver] = title
    write_json("net.minecraft/updates.json", {"formatVersion": 1, "updates": upd_map})
except Exception as e:
    print("Patch notes titles sync error:", e)

try:
    f_loaders = fetch_json(f"{H}meta.fabricmc.net{s}v2{s}versions{s}loader")
    fl_vers = []
    for i, item in enumerate(f_loaders):
        ver_str = item.get("version")
        if not ver_str:
            continue
        v_obj = {
            "formatVersion": 1,
            "name": "Fabric Loader",
            "uid": "net.fabricmc.fabric-loader",
            "version": ver_str,
            "releaseTime": "2025-01-01T00:00:00+00:00",
            "requires": [{"uid": "net.fabricmc.intermediary"}],
            "mainClass": "net.fabricmc.loader.impl.launch.knot.KnotClient",
            "libraries": [{"name": item.get("maven", f"net.fabricmc:fabric-loader:{ver_str}"), "url": f"{H}maven.fabricmc.net{s}"}]
        }
        sha = write_json(f"net.fabricmc.fabric-loader/{ver_str}.json", v_obj)
        fl_vers.append({"version": ver_str, "releaseTime": "2025-01-01T00:00:00+00:00", "requires": [{"uid": "net.fabricmc.intermediary"}], "sha256": sha, "recommended": i == 0})
    if fl_vers:
        idx_sha = write_json("net.fabricmc.fabric-loader/index.json", {"formatVersion": 1, "name": "Fabric Loader", "uid": "net.fabricmc.fabric-loader", "versions": fl_vers})
        add_package("net.fabricmc.fabric-loader", "Fabric Loader", idx_sha)

    inter_list = fetch_json(f"{H}meta.fabricmc.net{s}v2{s}versions{s}intermediary")
    i_vers = []
    for item in inter_list:
        ver_str = item.get("version")
        if not ver_str:
            continue
        v_obj = {
            "formatVersion": 1,
            "name": "Intermediary Mappings",
            "uid": "net.fabricmc.intermediary",
            "version": ver_str,
            "releaseTime": "2025-01-01T00:00:00+00:00",
            "requires": [{"equals": ver_str, "uid": "net.minecraft"}],
            "libraries": [{"name": item.get("maven", f"net.fabricmc:intermediary:{ver_str}"), "url": f"{H}maven.fabricmc.net{s}"}],
            "+tweakers": ["net.fabricmc.loader.launch.knot.KnotTweaker"]
        }
        sha = write_json(f"net.fabricmc.intermediary/{ver_str}.json", v_obj)
        i_vers.append({"version": ver_str, "releaseTime": "2025-01-01T00:00:00+00:00", "requires": [{"equals": ver_str, "uid": "net.minecraft"}], "sha256": sha, "recommended": True})
    if i_vers:
        idx_sha = write_json("net.fabricmc.intermediary/index.json", {"formatVersion": 1, "name": "Intermediary Mappings", "uid": "net.fabricmc.intermediary", "versions": i_vers})
        add_package("net.fabricmc.intermediary", "Intermediary Mappings", idx_sha)
except Exception as e:
    print("Fabric sync error:", e)

babric_maven = f"{H}maven.glass-launcher.net{s}babric{s}"
bi_sha = write_json("babric.intermediary/b1.7.3.json", {
    "formatVersion": 1,
    "name": "Babric Intermediary",
    "uid": "babric.intermediary",
    "version": "b1.7.3",
    "releaseTime": "2024-01-01T00:00:00+00:00",
    "requires": [{"equals": "b1.7.3", "uid": "net.minecraft"}],
    "libraries": [{"name": "babric:intermediary:b1.7.3", "url": babric_maven}],
    "+tweakers": ["net.fabricmc.loader.launch.knot.KnotTweaker"]
})
bi_idx_sha = write_json("babric.intermediary/index.json", {
    "formatVersion": 1,
    "name": "Babric Intermediary",
    "uid": "babric.intermediary",
    "versions": [{"version": "b1.7.3", "releaseTime": "2024-01-01T00:00:00+00:00", "requires": [{"equals": "b1.7.3", "uid": "net.minecraft"}], "sha256": bi_sha, "recommended": True}]
})
add_package("babric.intermediary", "Babric Intermediary", bi_idx_sha)

babric_versions = []
try:
    babric_meta = fetch_json(f"{H}meta.babric.glass{s}v2{s}versions{s}loader")
    babric_versions = [(v.get("version"), v.get("maven")) for v in babric_meta if v.get("version")]
except Exception as e:
    print("Babric API fallback:", e)

if not babric_versions:
    babric_versions = [
        ("0.16.10", "babric:fabric-loader:0.16.10"),
        ("0.15.11", "babric:fabric-loader:0.15.11"),
    ]

for uid, bname, reqs in [
    ("babric.fabric-loader", "Babric", [{"uid": "babric.intermediary"}]),
    ("babric.bta", "Babric (BTA)", [])
]:
    b_vers = []
    for i, (ver_str, mvn) in enumerate(babric_versions):
        v_obj = {
            "formatVersion": 1,
            "name": bname,
            "uid": uid,
            "version": ver_str,
            "releaseTime": "2024-01-01T00:00:00+00:00",
            "requires": reqs,
            "mainClass": "net.fabricmc.loader.impl.launch.knot.KnotClient",
            "libraries": [{"name": mvn or f"babric:fabric-loader:{ver_str}", "url": babric_maven}]
        }
        sha = write_json(f"{uid}/{ver_str}.json", v_obj)
        b_vers.append({"version": ver_str, "releaseTime": "2024-01-01T00:00:00+00:00", "requires": reqs, "sha256": sha, "recommended": i == 0})
    if b_vers:
        idx_sha = write_json(f"{uid}/index.json", {"formatVersion": 1, "name": bname, "uid": uid, "versions": b_vers})
        add_package(uid, bname, idx_sha)

extra_loaders = [
    ("net.modificationstation.stationapi", "StationAPI", "2.0-alpha.3", "b1.7.3"),
    ("com.risugami.modloader", "ModLoader", "b1.7.3", "b1.7.3"),
    ("org.dimdev.rift", "Rift", "1.0.4-77", "1.13.2"),
    ("com.unascribed.nilloader", "NilLoader", "1.3.6", None),
    ("com.cleanroommc.cleanroom", "Cleanroom", "0.2.4-alpha", "1.12.2"),
    ("net.legacyfabric.fabric-loader", "Legacy Fabric", "0.16.10", None),
    ("net.ornithemc.osl", "OrnitheMC", "0.16.10", None),
]
for uid, lname, lver, req_mc in extra_loaders:
    reqs = [{"equals": req_mc, "uid": "net.minecraft"}] if req_mc else []
    v_obj = {"formatVersion": 1, "name": lname, "uid": uid, "version": lver, "releaseTime": "2023-01-01T00:00:00+00:00", "requires": reqs}
    sha = write_json(f"{uid}/{lver}.json", v_obj)
    idx_sha = write_json(f"{uid}/index.json", {
        "formatVersion": 1,
        "name": lname,
        "uid": uid,
        "versions": [{"version": lver, "releaseTime": "2023-01-01T00:00:00+00:00", "requires": reqs, "sha256": sha, "recommended": True}]
    })
    add_package(uid, lname, idx_sha)

print("All done cleanly!")


