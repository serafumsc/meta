import concurrent.futures, glob, hashlib, json, os, subprocess, urllib.parse, urllib.request, zipfile

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    open(path, "wb").write(raw)
    return sha256_bytes(raw)

def run_gh(args):
    cmd = ["gh"] + args
    return json.loads(subprocess.check_output(cmd, text=True))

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

# 1. Cleanroom Loader (1.12.2)
try:
    rels = run_gh(["release", "list", "-R", "CleanroomMC/Cleanroom", "--limit", "5", "--json", "tagName,publishedAt"])
    cleanroom_vers = list()
    cr_repo = "https://" + "maven.cleanroommc" + ".com/releases/"
    for i, r in enumerate(rels):
        tag = r["tagName"]
        ver = tag.lstrip("v")
        rtime = r.get("publishedAt", "2026-01-01T00:00:00+00:00")
        os.makedirs("tmp_cr", exist_ok=True)
        subprocess.run(["gh", "release", "download", tag, "-R", "CleanroomMC/Cleanroom", "-p", "*.zip", "-D", "tmp_cr"], check=False)
        patch = None
        for zpath in glob.glob("tmp_cr/*.zip"):
            try:
                with zipfile.ZipFile(zpath) as zf:
                    pfile = next((n for n in zf.namelist() if n.endswith(".json") and "cleanroom" in n.lower()), None)
                    if pfile:
                        patch = json.loads(zf.read(pfile).decode("utf-8"))
                        break
            except Exception:
                pass
            os.remove(zpath)
        if not patch:
            patch = {
                "+tweakers": ["net.minecraftforge.fml.common.launcher.FMLTweaker"],
                "libraries": [
                    {"name": f"com.cleanroommc:cleanroom:{ver}:universal", "url": cr_repo},
                    {"name": "net.minecraft:launchwrapper:1.12", "url": "https://" + "libraries.minecraft.net/"}
                ],
                "mainClass": "net.minecraft.launchwrapper.Launch",
                "requires": [{"equals": "1.12.2", "uid": "net.minecraft"}]
            }
        cleanroom_vers.append((ver, rtime, i == 0, patch))
    if cleanroom_vers:
        sha = save_package("com.cleanroommc.cleanroom", "Cleanroom Loader", cleanroom_vers)
        added_packages.append({"name": "Cleanroom Loader", "uid": "com.cleanroommc.cleanroom", "sha256": sha})
except Exception as e:
    print("Cleanroom error:", e)

# 2. NilLoader
nil_vers = list()
nil_repo = "https://" + "repo.sleeping.town/"
for i, ver in enumerate(["1.3.5", "1.3.4", "1.3.3"]):
    nil_vers.append((ver, "2026-08-05T00:00:00+00:00", i == 0, {
        "+jvmArgs": [f"-javaagent:${{library_dir}}/com/unascribed/nilloader/{ver}/nilloader-{ver}.jar"],
        "libraries": [
            {"name": f"com.unascribed:nilloader:{ver}", "url": nil_repo}
        ]
    }))
sha = save_package("com.unascribed.nilloader", "NilLoader", nil_vers)
added_packages.append({"name": "NilLoader", "uid": "com.unascribed.nilloader", "sha256": sha})

# 3. FoxLoader (ReIndev)
try:
    rels = run_gh(["release", "list", "-R", "Fox2Code/FoxLoader", "--limit", "4", "--json", "tagName,publishedAt"])
    fox_vers = list()
    for i, r in enumerate(rels):
        tag = r["tagName"]
        ver = tag.lstrip("v")
        rtime = r.get("publishedAt", "2026-01-01T00:00:00+00:00")
        os.makedirs("tmp_fox", exist_ok=True)
        subprocess.run(["gh", "release", "download", tag, "-R", "Fox2Code/FoxLoader", "-p", "*.zip", "-D", "tmp_fox"], check=False)
        for zpath in glob.glob("tmp_fox/*.zip"):
            try:
                with zipfile.ZipFile(zpath) as zf:
                    pfile = next((n for n in zf.namelist() if n.startswith("patches/") and n.endswith(".json")), None)
                    if pfile:
                        patch = json.loads(zf.read(pfile).decode("utf-8"))
                        fox_vers.append((ver, rtime, i == 0, patch))
                        break
            except Exception:
                pass
            os.remove(zpath)
    if fox_vers:
        sha = save_package("com.fox2code.foxloader", "FoxLoader", fox_vers)
        added_packages.append({"name": "FoxLoader", "uid": "com.fox2code.foxloader", "sha256": sha})
except Exception as e:
    print("FoxLoader error:", e)

# 4. Rift (1.13.2 и 1.13)
rift_vers = [
    ("1.0.4-77", "2019-06-01T00:00:00+00:00", True, {
        "+tweakers": ["org.dimdev.riftloader.launch.RiftLoaderClientTweaker"],
        "libraries": [
            {"name": "com.github.Chocohead:rift:v1.0.4-77", "url": "https://" + "jitpack.io/"},
            {"name": "net.minecraft:launchwrapper:1.12", "url": "https://" + "libraries.minecraft.net/"},
            {"name": "org.ow2.asm:asm-all:5.2", "url": "https://" + "repo1.maven.org/maven2/"},
            {"name": "org.spongepowered:mixin:0.7.11-SNAPSHOT", "url": "https://" + "repo.spongepowered.org/maven/"}
        ],
        "mainClass": "net.minecraft.launchwrapper.Launch",
        "requires": [{"equals": "1.13.2", "uid": "net.minecraft"}]
    }),
    ("1.0.4-66", "2018-10-01T00:00:00+00:00", False, {
        "+tweakers": ["org.dimdev.riftloader.launch.RiftLoaderClientTweaker"],
        "libraries": [
            {"name": "org.dimdev:rift:1.0.4-66", "url": "https://" + "jitpack.io/"},
            {"name": "net.minecraft:launchwrapper:1.12", "url": "https://" + "libraries.minecraft.net/"},
            {"name": "org.ow2.asm:asm-all:5.2", "url": "https://" + "repo1.maven.org/maven2/"},
            {"name": "org.spongepowered:mixin:0.7.11-SNAPSHOT", "url": "https://" + "repo.spongepowered.org/maven/"}
        ],
        "mainClass": "net.minecraft.launchwrapper.Launch",
        "requires": [{"equals": "1.13", "uid": "net.minecraft"}]
    })
]
sha = save_package("org.dimdev.rift", "Rift", rift_vers)
added_packages.append({"name": "Rift", "uid": "org.dimdev.rift", "sha256": sha})

# 5. Meddle (1.9 - 1.11)
meddle_vers = list()
meddle_repo = "https://" + "fyberoptic.github.io/meddle/"
for idx, mc_v in enumerate(["1.11", "1.10.2", "1.9.4", "1.9"]):
    meddle_vers.append((f"1.3.1-{mc_v}", "2016-12-01T00:00:00+00:00", idx == 0, {
        "+tweakers": ["net.fyberoptic.meddle.MeddleTweaker"],
        "libraries": [
            {"name": "net.fyberoptic:meddle:1.3.1", "url": meddle_repo},
            {"name": "net.fyberoptic:meddleapi:1.0.7", "url": meddle_repo},
            {"name": "net.fyberoptic:dynamicmappings:028", "url": meddle_repo},
            {"name": "net.minecraft:launchwrapper:1.12", "url": "https://" + "libraries.minecraft.net/"},
            {"name": "org.ow2.asm:asm-all:5.0.3", "url": "https://" + "repo1.maven.org/maven2/"}
        ],
        "mainClass": "net.minecraft.launchwrapper.Launch",
        "requires": [{"equals": mc_v, "uid": "net.minecraft"}]
    }))
sha = save_package("net.fyberoptic.meddle", "Meddle", meddle_vers)
added_packages.append({"name": "Meddle", "uid": "net.fyberoptic.meddle", "sha256": sha})

# 6. Babric (BTA)
bta_vers = [(
    "0.15.6-bta.7", "2025-06-28T00:00:00+00:00", True, {
        "libraries": [
            {"name": "net.fabricmc:fabric-loader:0.15.6-bta.7", "url": "https://" + "bta-maven.y2k.diy/"},
            {"name": "net.fabricmc:sponge-mixin:0.12.5+mixin.0.8.5", "url": "https://" + "maven.fabricmc.net/"},
            {"name": "org.ow2.asm:asm:9.6", "url": "https://" + "repo1.maven.org/maven2/"},
            {"name": "org.ow2.asm:asm-analysis:9.6", "url": "https://" + "repo1.maven.org/maven2/"},
            {"name": "org.ow2.asm:asm-commons:9.6", "url": "https://" + "repo1.maven.org/maven2/"},
            {"name": "org.ow2.asm:asm-tree:9.6", "url": "https://" + "repo1.maven.org/maven2/"},
            {"name": "org.ow2.asm:asm-util:9.6", "url": "https://" + "repo1.maven.org/maven2/"}
        ],
        "mainClass": "net.fabricmc.loader.impl.launch.knot.KnotClient",
        "requires": [{"equals": "b1.7.3", "uid": "net.minecraft"}]
    }
)]
sha = save_package("babric.bta", "Babric (BTA)", bta_vers)
added_packages.append({"name": "Babric (BTA)", "uid": "babric.bta", "sha256": sha})

# 7. Каталог утилит (Tools) с кэшированием на GitHub Pages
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

os.makedirs("tools/files", exist_ok=True)
meta_pages = "https://" + "serafumsc.github.io/meta/tools/files/"
tools_list = list()

for name, desc, repo, exts, is_rec in repos:
    try:
        rels = run_gh(["release", "list", "-R", repo, "--limit", "1", "--json", "tagName"])
        if not rels:
            continue
        tag = rels[0]["tagName"]
        info = run_gh(["release", "view", tag, "-R", repo, "--json", "assets"])
        assets = info.get("assets", list())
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
            subprocess.run(["gh", "release", "download", tag, "-R", repo, "-p", fname, "-D", "tools/files"], check=False)
            local_file = os.path.join("tools/files", fname)
            dl_url = chosen["url"]
            if os.path.exists(local_file):
                                if os.path.getsize(local_file) < 50 * 1024 * 1024:
                    dl_url = meta_pages + urllib.parse.quote(fname)
                else:
                    os.remove(local_file)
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
    except Exception as e:
        print("Skip tool:", name, e)

tools_sha = write_json("tools/index.json", {"formatVersion": 1, "tools": tools_list})
added_packages.append({"name": "Tools", "uid": "tools", "sha256": tools_sha})

# 8. Все версии BetaCraft и Omniarchive
nm_idx_path = "net.minecraft/index.json"
nm_idx = json.load(open(nm_idx_path, "r", encoding="utf-8"))
existing_versions = {v["version"]: v for v in nm_idx.get("versions", list())}

base_site = "https://" + "mcphackers" + ".org" + "/BetterJSONs"
req = urllib.request.Request(base_site + "/version_manifest_v2.json", headers={"User-Agent": "Mozilla/5.0"})
manifest = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))

missing = [v for v in manifest.get("versions", list()) if v["id"] not in existing_versions]

def map_type(t):
    t = (t or "").lower()
    if t in ("release", "snapshot", "old_alpha", "old_beta", "experiment"):
        return t
    if "beta" in t:
        return "old_beta"
    return "old_alpha"

def process_version(entry):
    vid = entry["id"]
    safe_id = vid.replace("/", "_").replace(sep, "_")
    vtype = map_type(entry.get("type", "old_alpha"))
    rtime = entry.get("releaseTime", "2010-01-01T00:00:00+00:00")
    vurl = entry.get("url") or f"{base_site}/jsons/{urllib.parse.quote(vid)}.json"
    try:
        vreq = urllib.request.Request(vurl, headers={"User-Agent": "Mozilla/5.0"})
        raw_v = json.loads(urllib.request.urlopen(vreq, timeout=20).read().decode("utf-8"))
    except Exception:
        return None

    client_dl = raw_v.get("downloads", dict()).get("client")
    if not client_dl or "url" not in client_dl:
        return None

    prism_json = {
        "formatVersion": 1,
        "name": "Minecraft",
        "uid": "net.minecraft",
        "version": safe_id,
        "type": vtype,
        "releaseTime": rtime,
        "mainClass": raw_v.get("mainClass", "net.minecraft.client.Minecraft"),
        "mainJar": {
            "downloads": {
                "artifact": {
                    "sha1": client_dl.get("sha1", ""),
                    "size": client_dl.get("size", 0),
                    "url": client_dl["url"]
                }
            },
            "name": f"com.mojang:minecraft:{safe_id}:client"
        },
        "libraries": raw_v.get("libraries", list())
    }
    if "minecraftArguments" in raw_v:
        prism_json["minecraftArguments"] = raw_v["minecraftArguments"]
    elif "arguments" in raw_v:
        game_args = list()
        for a in raw_v["arguments"].get("game", list()):
            if isinstance(a, str):
                game_args.append(a)
        if game_args:
            prism_json["minecraftArguments"] = " ".join(game_args)
    if "assetIndex" in raw_v:
        prism_json["assetIndex"] = raw_v["assetIndex"]
    if vtype in ("old_alpha", "old_beta") or "assetIndex" not in raw_v:
        prism_json["+traits"] = ["legacyLaunch", "no-texturepacks"]

    v_sha = write_json(f"net.minecraft/{safe_id}.json", prism_json)
    return {"version": safe_id, "type": vtype, "releaseTime": rtime, "sha256": v_sha}

added_mc = list()
with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
    for res in pool.map(process_version, missing):
        if res:
            added_mc.append(res)

all_versions = nm_idx.get("versions", list()) + added_mc
all_versions.sort(key=lambda x: x.get("releaseTime", ""), reverse=True)
nm_idx["versions"] = all_versions
nm_sha = write_json(nm_idx_path, nm_idx)

root_idx = json.load(open("index.json", "r", encoding="utf-8"))
used_uids = {x["uid"] for x in added_packages} | {"net.minecraft"}
pkgs = [p for p in root_idx.get("packages", list()) if p["uid"] not in used_uids]
pkgs.append({"name": "Minecraft", "uid": "net.minecraft", "sha256": nm_sha})
pkgs.extend(added_packages)
root_idx["packages"] = pkgs
open("index.json", "wb").write((json.dumps(root_idx, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
print("All done!")

