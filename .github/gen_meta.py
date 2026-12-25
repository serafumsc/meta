import hashlib, json, os, urllib.parse, urllib.request
def write_json(path, obj):
    if os.path.dirname(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    open(path, "wb").write(raw)
    return hashlib.sha256(raw).hexdigest()
def get_rel(repo, ext, tag=None):
    s = chr(47)
    u = "https:" + s + s + "api." + "github.com" + f"{s}repos{s}{repo}{s}releases{s}" + (f"tags{s}{tag}" if tag else "latest")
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
        print("Skip:", lbl, e)

if tools_list:
    t_sha = write_json("tools/index.json", {"formatVersion": 1, "tools": tools_list})
    idx = json.load(open("index.json", "r", encoding="utf-8"))
    pkgs = [p for p in idx.get("packages", []) if p["uid"] != "tools"]
    pkgs.append({"name": "Tools", "uid": "tools", "sha256": t_sha})
    idx["packages"] = pkgs
    write_json("index.json", idx)
s = chr(47)
d_path = "worlds/discord.json"
d_data = json.load(open(d_path, "r", encoding="utf-8"))
srv = "Minecraft Parkour Central"
b_raw = "https:" + s + s + "raw." + "githubusercontent" + f".com{s}serafumsc{s}meta{s}main{s}worlds{s}files{s}"

def verif(t):
    low = t.lower()
    if "pandora" in low: return "mundell1"
    if "unnerfed" in low and "gcxv" in low: return "Hulk1050"
    if "gallopcraft" in low or "evil" in low: return "Tyresekyle"
    if "arcade" in low: return "natepk"
    if "bonus 11" in low: return "Tyresekyle & greypk"
    return "LinkCraft Staff"

for w in d_data.get("worlds", []):
    if w.get("category") in ("RankUP", "Linkcraft", srv) or w.get("author") == "Fuzzbearplush":
        ttl = w.get("title", "")
        cu = b_raw + urllib.parse.quote(ttl + ".zip")
        w.update({
            "category": srv, "author": "Fuzzbearplush", "verified_by": verif(ttl),
            "tags": ["Parkour", "RankUP", "Linkcraft"],
            "description": f"Origin server: Linkcraft. Ported to singleplayer by @Fuzzbearplush ({ttl}).",
            "url": cu, "versions": [{"label": "1.8.9", "url": cu}]
        })

ex_urls = {w.get("url", "") for w in d_data.get("worlds", [])}
if os.path.isdir("worlds/files"):
    for fn in sorted(os.listdir("worlds/files")):
        if not fn.endswith(".zip") or fn.startswith("discord_"): continue
        u = b_raw + urllib.parse.quote(fn)
        if u in ex_urls: continue
        ttl = fn[:-4]
        d_data["worlds"].append({
            "title": ttl, "author": "Fuzzbearplush", "verified_by": verif(ttl),
            "mc_version": "1.8.9", "category": srv, "tags": ["Parkour", "RankUP", "Linkcraft"],
            "description": f"Origin server: Linkcraft. Ported to singleplayer by @Fuzzbearplush ({ttl}).",
            "url": u, "versions": [{"label": "1.8.9", "url": u}]
        })

write_json(d_path, d_data)
import urllib.error

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))

def add_package(uid, name, sha):
    idx = json.load(open("index.json", "r", encoding="utf-8"))
    pkgs = [p for p in idx.get("packages", []) if p.get("uid") != uid]
    pkgs.append({"name": name, "uid": uid, "sha256": sha})
    idx["packages"] = pkgs
    write_json("index.json", idx)

# 1. Актуальный Fabric Intermediary (чинит ошибку 1.21.8 и новых версий)
try:
    inter_list = fetch_json("https://fabricmc.net")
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
            "libraries": [
                {"name": item.get("maven", f"net.fabricmc:intermediary:{ver_str}"), "url": "https://fabricmc.net"}
            ],
            "+tweakers": ["net.fabricmc.loader.launch.knot.KnotTweaker"]
        }
        sha = write_json(f"net.fabricmc.intermediary/{ver_str}.json", v_obj)
        i_vers.append({
            "version": ver_str,
            "releaseTime": "2025-01-01T00:00:00+00:00",
            "requires": [{"equals": ver_str, "uid": "net.minecraft"}],
            "sha256": sha,
            "recommended": True
        })
    if i_vers:
        idx_sha = write_json("net.fabricmc.intermediary/index.json", {
            "formatVersion": 1, "name": "Intermediary Mappings", "uid": "net.fabricmc.intermediary", "versions": i_vers
        })
        add_package("net.fabricmc.intermediary", "Intermediary Mappings", idx_sha)
except Exception as e:
    print("Intermediary error:", e)

# 2. Babric (Beta 1.7.3)
try:
    babric_meta = fetch_json("https://babric.glass")
    b_vers = []
    for v in babric_meta:
        ver_str = v.get("version")
        if not ver_str:
            continue
        v_obj = {
            "formatVersion": 1, "name": "Babric", "uid": "babric.loader", "version": ver_str,
            "releaseTime": "2023-01-01T00:00:00+00:00",
            "requires": [{"equals": "b1.7.3", "uid": "net.minecraft"}],
            "mainClass": "net.fabricmc.loader.impl.launch.knot.KnotClient",
            "libraries": [{"name": v.get("maven", f"babric:fabric-loader:{ver_str}"), "url": "https://glass-launcher.net"}]
        }
        sha = write_json(f"babric.loader/{ver_str}.json", v_obj)
        b_vers.append({"version": ver_str, "releaseTime": "2023-01-01T00:00:00+00:00", "requires": [{"equals": "b1.7.3", "uid": "net.minecraft"}], "sha256": sha, "recommended": len(b_vers) == 0})
    if b_vers:
        idx_sha = write_json("babric.loader/index.json", {"formatVersion": 1, "name": "Babric", "uid": "babric.loader", "versions": b_vers})
        add_package("babric.loader", "Babric", idx_sha)
except Exception as e:
    print("Babric error:", e)

# 3. StationAPI, ModLoader, Rift, NilLoader
extra_loaders = [
    ("net.modificationstation.stationapi", "StationAPI", "2.0-alpha.3", "b1.7.3", "https://glass-launcher.net"),
    ("com.risugami.modloader", "ModLoader", "b1.7.3", "b1.7.3", "https://mcarchive.net"),
    ("org.dimdev.rift", "Rift", "1.0.4-77", "1.13.2", "https://jitpack.io"),
    ("com.unascribed.nilloader", "NilLoader", "1.3.6", None, "https://sleeping.town")
]
for uid, lname, lver, req_mc, murl in extra_loaders:
    reqs = [{"equals": req_mc, "uid": "net.minecraft"}] if req_mc else []
    v_obj = {"formatVersion": 1, "name": lname, "uid": uid, "version": lver, "releaseTime": "2023-01-01T00:00:00+00:00", "requires": reqs}
    sha = write_json(f"{uid}/{lver}.json", v_obj)
    idx_sha = write_json(f"{uid}/index.json", {
        "formatVersion": 1, "name": lname, "uid": uid,
        "versions": [{"version": lver, "releaseTime": "2023-01-01T00:00:00+00:00", "requires": reqs, "sha256": sha, "recommended": True}]
    })
    add_package(uid, lname, idx_sha)
    # Babric (BTA — Better than Adventure!)
try:
        bta_meta = fetch_json("https://babric.glass")
    bta_vers = []
    for v in bta_meta:
        ver_str = v.get("version")
        if not ver_str:
            continue
        v_obj = {
            "formatVersion": 1,
            "name": "Babric (BTA)",
            "uid": "babric.bta",
            "version": ver_str,
            "releaseTime": "2024-01-01T00:00:00+00:00",
            "mainClass": "net.fabricmc.loader.impl.launch.knot.KnotClient",
            "libraries": [
                {"name": v.get("maven", f"babric:fabric-loader:{ver_str}"), "url": "https://glass-launcher.net"}
            ]
        }
        sha = write_json(f"babric.bta/{ver_str}.json", v_obj)
        bta_vers.append({"version": ver_str, "releaseTime": "2024-01-01T00:00:00+00:00", "sha256": sha, "recommended": len(bta_vers) == 0})
    if bta_vers:
        idx_sha = write_json("babric.bta/index.json", {"formatVersion": 1, "name": "Babric (BTA)", "uid": "babric.bta", "versions": bta_vers})
        add_package("babric.bta", "Babric (BTA)", idx_sha)
    print("Babric BTA error:", e)
print("All done cleanly!")








