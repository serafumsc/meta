import concurrent.futures, glob, hashlib, json, os, subprocess, urllib.parse, urllib.request, zipfile

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    open(path, "wb").write(raw)
    return sha256_bytes(raw)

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

added_loaders = list()

# 1. Cleanroom Loader (1.12.2)
try:
    rels = json.loads(subprocess.check_output(
        ["gh", "release", "list", "-R", "CleanroomMC/Cleanroom", "--limit", "5", "--json", "tagName,publishedAt"],
        text=True
    ))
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
        added_loaders.append({"name": "Cleanroom Loader", "uid": "com.cleanroommc.cleanroom", "sha256": sha})
        print("Cleanroom saved:", len(cleanroom_vers))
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
added_loaders.append({"name": "NilLoader", "uid": "com.unascribed.nilloader", "sha256": sha})
print("NilLoader saved: 3")

# 3. Все версии BetaCraft и Omniarchive
nm_idx_path = "net.minecraft/index.json"
nm_idx = json.load(open(nm_idx_path, "r", encoding="utf-8"))
existing_versions = {v["version"]: v for v in nm_idx.get("versions", list())}

base_site = "https://" + "mcphackers" + ".org" + "/BetterJSONs"
req = urllib.request.Request(base_site + "/version_manifest_v2.json", headers={"User-Agent": "Mozilla/5.0"})
manifest = json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))

missing = [v for v in manifest.get("versions", list()) if v["id"] not in existing_versions]
print("Missing BetaCraft/Omniarchive versions:", len(missing))

def map_type(t):
    t = (t or "").lower()
    if t in ("release", "snapshot", "old_alpha", "old_beta", "experiment"):
        return t
    if "beta" in t:
        return "old_beta"
    return "old_alpha"

def process_version(entry):
    vid = entry["id"]
    safe_id = vid.replace("/", "_").replace("\\", "_")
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
        game_args = [a for a in raw_v["arguments"].get("game", list()) if isinstance(a, str)]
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

print("Generated BetaCraft/Omniarchive versions:", len(added_mc))

all_versions = nm_idx.get("versions", list()) + added_mc
all_versions.sort(key=lambda x: x.get("releaseTime", ""), reverse=True)
nm_idx["versions"] = all_versions
nm_sha = write_json(nm_idx_path, nm_idx)

root_idx = json.load(open("index.json", "r", encoding="utf-8"))
used_uids = {x["uid"] for x in added_loaders} | {"net.minecraft"}
pkgs = [p for p in root_idx.get("packages", list()) if p["uid"] not in used_uids]
pkgs.append({"name": "Minecraft", "uid": "net.minecraft", "sha256": nm_sha})
pkgs.extend(added_loaders)
root_idx["packages"] = pkgs
open("index.json", "wb").write((json.dumps(root_idx, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
print("All done!")

