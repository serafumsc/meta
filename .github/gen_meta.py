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
print("All done cleanly!")






