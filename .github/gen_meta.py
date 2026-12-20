import hashlib, json, os, urllib.parse, urllib.request

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    open(path, "wb").write(raw)
    return sha256_bytes(raw)

def get_latest_asset(owner_repo, ext, tag=None):
    s = chr(47)
    api = f"https:{s}{s}https://github.com{s}repos{s}{owner_repo}{s}releases{s}" + (f"tags{s}{tag}" if tag else "latest")
    headers = {"User-Agent": "Mozilla/5.0"}
    tok = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    req = urllib.request.Request(api, headers=headers)
    rel = json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8"))
    for a in rel.get("assets", []):
        n = a["name"].lower()
        if n.endswith(ext) and "source" not in n and "linux" not in n and "mac" not in n:
            return rel.get("tag_name", "latest"), a["name"], a["browser_download_url"]
    return None, None, None

specs = [
    ("Tool Screen (1.20 - 1.21+ / Java 21)", "jojoe77777/Toolscreen", ".jar", None, 17, ["1.20", "1.21"], True, "Screen mirroring & EyeZoom for modern Minecraft (Java 17/21)"),
    ("Ninjabrain Bot (1.16 - 1.21+ / Java 17+)", "Ninjabrain1/Ninjabrain-Bot", ".jar", None, 17, ["1.16", "1.17", "1.18", "1.19", "1.20", "1.21"], True, "Stronghold calculator with auto-sensitivity (Java 17/21)"),
    ("Ninjabrain Bot Legacy (1.16 - 1.20 / Java 8+)", "Ninjabrain1/Ninjabrain-Bot", ".jar", "1.4.2", 8, ["1.16", "1.17", "1.18", "1.19", "1.20"], False, "Lightweight version compatible with Java 8"),
    ("Jingle (1.16.1 - 1.21+ / Java 17+)", "DuncanRuns/Jingle", ".jar", None, 17, ["1.16", "1.17", "1.18", "1.19", "1.20", "1.21"], False, "Speedrun macros & window resizer (Java 17/21)"),
    ("NBTExplorer (All Versions / Windows)", "jaquadro/NBTExplorer", ".zip", None, 0, [], False, "NBT tag & level.dat editor for any Minecraft version"),
    ("RetroWrapper (Alpha / Beta 1.7.3 / Java 8)", "NeRd24/RetroWrapper", ".jar", None, 8, ["a1.", "b1.", "c0.", "inf-", "in-"], True, "Fixes skins & sounds for old Alpha/Beta versions (Java 8)")
]

tools_list = []
for label, repo, ext, tag, mjava, mc_vers, rec, desc in specs:
    try:
        ver, fname, dl_url = get_latest_asset(repo, ext, tag)
        if dl_url:
            tools_list.append({
                "name": label, "version": ver, "minJava": mjava,
                "mcVersions": mc_vers, "recommended": rec,
                "description": desc, "filename": fname, "url": dl_url
            })
    except Exception as e:
        print("Skip:", label, e)

if tools_list:
    t_sha = write_json("tools/index.json", {"formatVersion": 1, "tools": tools_list})
    r_idx = json.load(open("index.json", "r", encoding="utf-8"))
    pkgs = [p for p in r_idx.get("packages", []) if p["uid"] != "tools"]
    pkgs.append({"name": "Tools", "uid": "tools", "sha256": t_sha})
    r_idx["packages"] = pkgs
    write_json("index.json", r_idx)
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
print("All done cleanly!")


