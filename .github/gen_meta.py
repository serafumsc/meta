import json, os, shutil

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
        print("Removed folder:", uid)

root_idx = json.load(open("index.json", "r", encoding="utf-8"))
root_idx["packages"] = [p for p in root_idx.get("packages", list()) if p["uid"] not in extra_uids]
open("index.json", "wb").write((json.dumps(root_idx, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
print("Clean root index.json saved!")
