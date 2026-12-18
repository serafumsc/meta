import json, os, shutil, subprocess

# 1. Удаляем 6 лишних папок загрузчиков
extra_uids = [
    "com.cleanroommc.cleanroom",
    "com.unascribed.nilloader",
    "com.fox2code.foxloader",
    "org.dimdev.rift",
    "net.fyberoptic.meddle",
    "babric.bta"
]
for uid in extra_uids:
    if os.path.exists(uid):
        shutil.rmtree(uid)

# 2. Находим последний рабочий коммит ДО добавления Omniarchive/BetaCraft и восстанавливаем из него net.minecraft и index.json
log_lines = subprocess.check_output(["git", "log", "--oneline", "-n", "15"], text=True).splitlines()
target_commit = None
for line in log_lines:
    sha, msg = line.split(" ", 1)
    if not any(k in msg.lower() for k in ["unreleased", "omniarchive", "betacraft", "cleanroom", "extra loaders"]):
        target_commit = sha
        print("Found clean commit:", sha, msg)
        break

if target_commit:
    subprocess.run(["git", "checkout", target_commit, "--", "net.minecraft", "index.json"], check=True)
    # Удаляем лишние новые файлы из net.minecraft, которых не было в том коммите
    subprocess.run(["git", "clean", "-fd", "net.minecraft/"], check=True)

# 3. На всякий случай чистим index.json от лишних UID
root_idx = json.load(open("index.json", "r", encoding="utf-8"))
root_idx["packages"] = [p for p in root_idx.get("packages", list()) if p["uid"] not in extra_uids]
open("index.json", "wb").write((json.dumps(root_idx, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
print("Full restore completed!")

