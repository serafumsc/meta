import json, urllib.request

base = json.load(open("babric.loader/0.15.6-babric.2.json"))
common_libs = [lib for lib in base["libraries"] if not lib["name"].startswith("babric:")]
MY_MAVEN = "https://" + "serafumsc.github.io/meta/maven/"
SRC_MAVEN = "https://" + "maven.glass-launcher.net/babric/babric/fabric-loader"

# Проверяем, какие еще версии Babric существуют на сервере, и скачиваем их в maven/
versions = ["0.16.5-babric.1", "0.16.0-babric.1", "0.15.11-babric.1", "0.15.7-babric.1", "0.15.6-babric.2"]
valid = []

for v in versions:
    jar_path = f"maven/babric/fabric-loader/{v}/fabric-loader-{v}.jar"
    import os
    os.makedirs(os.path.dirname(jar_path), exist_ok=True)
    if not os.path.exists(jar_path) or os.path.getsize(jar_path) < 1000:
        try:
            urllib.request.urlretrieve(f"{SRC_MAVEN}/{v}/fabric-loader-{v}.jar", jar_path)
        except Exception:
            continue
    if os.path.exists(jar_path) and os.path.getsize(jar_path) > 1000:
        pkg = {
            "formatVersion": 1, "name": "Babric Loader", "uid": "babric.loader", "version": v,
            "releaseTime": "2024-06-01T00:00:00+00:00", "mainClass": base["mainClass"],
            "libraries": [
                {"name": f"babric:fabric-loader:{v}", "url": MY_MAVEN},
                {"name": "babric:intermediary-master:b1.7.3+build.2", "url": MY_MAVEN}
            ] + common_libs
        }
        json.dump(pkg, open(f"babric.loader/{v}.json", "w"), indent=2)
        valid.append({"version": v, "type": "release", "recommended": (v == "0.15.6-babric.2"), "releaseTime": "2024-06-01T00:00:00+00:00"})
        print("Added Babric:", v)

json.dump({"formatVersion": 1, "name": "Babric", "uid": "babric.loader", "versions": valid}, open("babric.loader/index.json", "w"), indent=2)
