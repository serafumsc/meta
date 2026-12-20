import concurrent.futures, hashlib, json, os, urllib.parse, urllib.request

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    open(path, "wb").write(raw)
    return sha256_bytes(raw)

def fetch_json(url):
    headers = {"User-Agent": "Mozilla/5.0"}
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token and "https://github.com" in url:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    return json.loads(urllib.request.urlopen(req, timeout=25).read().decode("utf-8"))

def save_package(uid, name, versions_data):
    pkg_versions = list()
    for ver, rtime, rec, patch in versions_data:
        patch["formatVersion"] = 1
        patch["name"] = name
        patch["uid"] = uid
        patch["version"] = ver
        if "releaseTime" not in patch:
            patch["releaseTime"] = rtime
        v_sha = write_json(f"{uid}/{ver}.json", patch)
        pkg_versions.append({
            "version": ver,
            "type": "release",
            "recommended": rec,
            "releaseTime": rtime,
            "sha256": v_sha
        })
    return write_json(f"{uid}/index.json", {
        "formatVersion": 1,
        "name": name,
        "uid": uid,
        "versions": pkg_versions
    })

added_packages = list()

# 1. Каталог утилит (Tools) с кэшированием на GitHub Pages (< 50 МБ)
repos = [
    ("Ninjabrain Bot", "Калькулятор стронгхолдов (авто-чувствительность по пикселям)", "Ninjabrain1/Ninjabrain-Bot", [".jar", ".zip"], False),
    ("Jingle", "Макросы, изменение размера окна (Eye Measuring) и утилиты для спидрана", "DuncanRuns/Jingle", [".jar", ".zip"], False),
    ("Tool Screen (Recommended .exe)", "Screen mirroring и EyeZoom — рекомендуется для автозапуска с игрой", "jojoe77777/Toolscreen", [".exe"], True),
    ("Tool Screen (.jar)", "Java-версия Toolscreen для ручного или консольного запуска", "jojoe77777/Toolscreen", [".jar"], False),
    ("Amulet Map Editor", "Современный 3D-редактор миров Minecraft", "Amulet-Team/Amulet-Map-Editor", [".zip"], False),
    ("NBTExplorer", "Редактор NBT-тегов, level.dat и файлов игроков", "jaquadro/NBTExplorer", [".zip", ".msi"], False),
    ("MCEdit Unified", "Классический 3D-редактор миров для старых версий Minecraft", "Podshot/MCEdit-Unified", [".zip", ".exe"], False),
    ("RetroWrapper", "Обёртка для звука и скинов на старых версиях Alpha/Beta", "NeRd24/RetroWrapper", [".jar", ".zip"], False)
]

sep = chr(92)
os.makedirs("tools/files", exist_ok=True)
meta_pages = "https://github.io"
tools_list = list()

for name, desc, repo, exts, is_rec in repos:
    try:
        rel = fetch_json(f"https://github.com{repo}/releases/latest")
        tag = rel.get("tag_name", "latest")
        assets = rel.get("assets", list())
        chosen = None
        for ext in exts:
            for a in assets:
                aname = a["name"].lower()
                if aname.endswith(ext) and ("source" not in aname) and ("linux" not in aname) and ("mac" not in aname):
                    chosen = a
                    break
            if chosen:
                break
        if chosen:
            fname = chosen["name"]
            dl_url = chosen["browser_download_url"]
            size = chosen.get("size", 0)
            local_file = os.path.join("tools/files", fname)
            
            if size < 50 * 1024 * 1024:
                try:
                    req = urllib.request.Request(dl_url, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(req, timeout=40) as resp:
                        open(local_file, "wb").write(resp.read())
                    if os.path.exists(local_file) and os.path.getsize(local_file) > 1024:
                        dl_url = meta_pages + urllib.parse.quote(fname)
                except Exception as dl_err:
                    print(f"Cache failed for {fname}:", dl_err)

            pre_cmd = ""
            if fname.lower().endswith(".exe"):
                pre_cmd = "cmd /c start " + chr(34) + chr(34) + " " + chr(34) + "tools" + sep + fname + chr(34)
            elif fname.lower().endswith(".jar"):
                pre_cmd = "javaw -jar " + chr(34) + "tools" + sep + fname + chr(34)

            tools_list.append({
                "name": name,
                "version": tag,
                "recommended": is_rec,
                "description": desc,
                "filename": fname,
                "url": dl_url,
                "preLaunchCommand": pre_cmd
            })
            print(f"OK tool: {name} -> {dl_url}")
    except Exception as e:
        print(f"Skip tool {name}:", e)

tools_sha = write_json("tools/index.json", {"formatVersion": 1, "tools": tools_list})
added_packages.append({"name": "Tools", "uid": "tools", "sha256": tools_sha})

# 2. Обновляем корневой index.json (сохраняя все существующие пакеты)
root_idx = json.load(open("index.json", "r", encoding="utf-8"))
pkgs = [p for p in root_idx.get("packages", list()) if p["uid"] != "tools"]
pkgs.append({"name": "Tools", "uid": "tools", "sha256": tools_sha})
root_idx["packages"] = pkgs
open("index.json", "wb").write((json.dumps(root_idx, ensure_ascii=False, indent=2) + "\n").encode("utf-8")),
discord_path = "worlds/discord.json"
d_data = json.load(open(discord_path, "r", encoding="utf-8"))
discord_server = "Minecraft Parkour Central"
s = chr(47)
base_raw = "https:" + s + s + "raw." + "githubusercontent" + f".com{s}serafumsc{s}meta{s}main{s}worlds{s}files{s}"

def get_verifier(t):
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
    if w.get("category") in ("RankUP", "Linkcraft", "Minecraft Parkour Central") or w.get("author") == "Fuzzbearplush":
        title = w.get("title", "")
        clean_u = base_raw + urllib.parse.quote(title + ".zip")
        w["category"] = discord_server
        w["author"] = "Fuzzbearplush"
        w["verified_by"] = get_verifier(title)
        w["tags"] = ["Parkour", "RankUP", "Linkcraft"]
        w["description"] = f"Origin server: Linkcraft. Ported to singleplayer by @Fuzzbearplush ({title})."
        w["url"] = clean_u
        w["versions"] = [{"label": "1.8.9", "url": clean_u}]

existing_urls = {w.get("url", "") for w in d_data.get("worlds", [])}

for fname in sorted(os.listdir("worlds/files")):
    if not fname.endswith(".zip") or fname.startswith("discord_"):
        continue
    url = base_raw + urllib.parse.quote(fname)
    if url in existing_urls:
        continue
    title = fname[:-4]
    d_data["worlds"].append({
        "title": title,
        "author": "Fuzzbearplush",
        "verified_by": get_verifier(title),
        "mc_version": "1.8.9",
        "category": discord_server,
        "tags": ["Parkour", "RankUP", "Linkcraft"],
        "description": f"Origin server: Linkcraft. Ported to singleplayer by @Fuzzbearplush ({title}).",
        "url": url,
        "versions": [{"label": "1.8.9", "url": url}]
    })

write_json(discord_path, d_data)
print("All done cleanly!")

