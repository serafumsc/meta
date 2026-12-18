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

added_packages = list()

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
    rels = json.loads(subprocess.check_output(
        ["gh", "release", "list", "-R", "Fox2Code/FoxLoader", "--limit", "4", "--json", "tagName,publishedAt"],
        text=True
    ))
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

# 7. Каталог утилит (Tools)
repos = [
    ("Ninjabrain Bot", "Калькулятор стронгхолдов (авто-чувствительность по пикселям)", "Ninjabrain1/Ninjabrain-Bot", [".jar", ".zip"]),
    ("Jingle", "Макросы, изменение размера окна (Eye Measuring) и утилиты для спидрана", "DuncanRuns/Jingle", [".jar", ".zip"]),
    ("Tool Screen", "Оверлей и измерение пикселей экрана для спидраннинга", "Ninjabrain1/ToolScreen", [".zip", ".exe", ".jar"]),
    ("Amulet Map Editor", "Современный 3D-редактор миров Minecraft", "Amulet-Team/Amulet-Map-Editor", [".zip"]),
    ("NBTExplorer", "Редактор NBT-тегов, level.dat и файлов игроков", "jaquadro/NBTExplorer", [".zip", ".msi"]),
    ("MCEdit Unified", "Классический 3D-редактор миров для старых версий Minecraft", "Podshot/MCEdit-Unified", [".zip", ".exe"]),
    ("RetroWrapper", "Обёртка для звука и скинов на старых версиях Alpha/Beta", "NeRd24/RetroWrapper", [".jar", ".zip"])
]

tools_list = list()
for name, desc, repo, exts in repos:
    try:
        rels = json.loads(subprocess.check_output(["gh", "release", "list", "-R", repo, "--limit", "1", "--json", "tagName"], text=True))

