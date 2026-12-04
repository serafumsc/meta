import json, os

# Берем проверенный рабочий шаблон из Babric
base = json.load(open("babric.loader/0.15.6-babric.2.json"))
# Оставляем только 9 общих проверенных библиотек (ASM, Mixin и т.д.)
common_libs = [lib for lib in base["libraries"] if not lib["name"].startswith("babric:")]

targets = [
    ("net.ornithemc.osl", "Ornithe"),
    ("net.legacyfabric.fabric-loader", "Legacy Fabric")
]

versions = ["0.16.10", "0.16.5", "0.16.0", "0.15.11", "0.15.10"]

for uid, title in targets:
    os.makedirs(uid, exist_ok=True)
    ver_list = []
    for v in versions:
        pkg = {
            "formatVersion": 1,
            "name": title,
            "uid": uid,
            "version": v,
            "releaseTime": "2024-06-01T00:00:00+00:00",
            "mainClass": base["mainClass"],
            "libraries": [
                {"name": f"net.fabricmc:fabric-loader:{v}", "url": "https://" + "maven.fabricmc.net/"}
            ] + common_libs
        }
        json.dump(pkg, open(f"{uid}/{v}.json", "w"), indent=2)
        ver_list.append({
            "version": v,
            "type": "release",
            "recommended": (v == "0.15.11"),
            "releaseTime": "2024-06-01T00:00:00+00:00"
        })
    json.dump({"formatVersion": 1, "name": title, "uid": uid, "versions": ver_list}, open(f"{uid}/index.json", "w"), indent=2)
    print("Synced from Babric:", uid)
