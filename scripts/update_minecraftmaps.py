import json
import re
import time
import urllib.request
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

BASE = "https://www." + "minecraftmaps.com"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Referer": BASE + "/",
}

SECTIONS = [
    ("Adventure", "/adventure", None),
    ("Adventure", "/fnaf", "FNAF"),
    ("Adventure", "/pve", "PVE"),
    ("Adventure", "/rpg", "RPG"),
    ("Adventure", "/story-driven", "Story Driven"),
    ("Adventure", "/educational", "Educational"),
    ("Adventure", "/episodic", "Episodic"),
    ("Parkour", "/parkour", None),
    ("Survival", "/survival", None),
    ("Puzzle", "/puzzle", None),
    ("Puzzle", "/trivia", "Trivia"),
    ("Puzzle", "/escape", "Escape"),
    ("Puzzle", "/finding", "Finding"),
    ("Puzzle", "/maze", "Maze"),
    ("Puzzle", "/variety", "Variety"),
    ("Puzzle", "/unfair", "Unfair"),
    ("Horror", "/horror", None),
    ("Mini-Games", "/mini-games", None),
    ("Mini-Games", "/pvp", "PvP"),
    ("Mini-Games", "/dropper", "Dropper"),
    ("Mini-Games", "/video-game", "Video Game"),
    ("Mini-Games", "/elytra", "Elytra"),
    ("Mini-Games", "/hide-and-seek", "Hide and Seek"),
    ("Builds", "/builds", None),
    ("Builds", "/city", "City"),
    ("Builds", "/house", "House"),
    ("Builds", "/castle", "Castle"),
    ("Builds", "/medieval", "Medieval"),
    ("Builds", "/amusement-park", "Amusement Park"),
]

LANGUAGES = ["English", "Russian", "Spanish", "German", "French", "Portuguese", "Chinese", "Japanese", "Korean", "Italian", "Polish"]


def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", errors="ignore")


def parse_count(txt):
    txt = txt.strip().upper().replace(",", "")
    try:
        if txt.endswith("M"):
            return int(float(txt[:-1]) * 1_000_000)
        if txt.endswith("K"):
            return int(float(txt[:-1]) * 1_000)
        return int(re.sub(r"[^\d]", "", txt) or 0)
    except Exception:
        return 0


def parse_cards(html, main_cat, sub_cat, forced_lang=None):
    results = []
    # Извлекаем Next.js / HTML карточки карт
    for m in re.finditer(r'href="(/(?:adventure|parkour|survival|puzzle|horror|mini-games|builds|maps)/(\d+)-[^"]+)"', html, re.I):
        rel = m.group(1)
        map_id = m.group(2)
        start = max(0, m.start() - 1200)
        end = min(len(html), m.end() + 2500)
        chunk = html[start:end]

        title_m = re.search(r'<h[23][^>]*>(.*?)</h[23]>', chunk, re.S | re.I)
        title = re.sub(r'<[^>]+>', '', title_m.group(1)).strip() if title_m else ""
        if not title:
            continue

        img_m = re.search(r'(?:data-src|src)="((?:https?://|/)[^"]+\.(?:webp|jpg|jpeg|png))"', chunk, re.I)
        img = img_m.group(1) if img_m else ""
        if img.startswith("/"):
            img = BASE + img

        ver_m = re.search(r'>((?:26\.\d+(?:\.\d+)?|1\.\d+(?:\.\d+)?\+?|Latest))<', chunk)
        mc_ver = ver_m.group(1).strip() if ver_m else "1.21.4"

        author_m = re.search(r'by\s+<[^>]*>([^<]+)<', chunk, re.I)
        author = author_m.group(1).strip() if author_m else ""

        rating_m = re.search(r'★\s*(\d+(?:\.\d+)?)', chunk)
        rating = float(rating_m.group(1)) if rating_m else 0.0

        dl_m = re.search(r'▼\s*([\d.,]+[KM]?)', chunk, re.I)
        downloads = parse_count(dl_m.group(1)) if dl_m else 0

        tags = [re.sub(r'<[^>]+>', '', t).strip() for t in re.findall(r'<span[^>]*class="[^"]*tag[^"]*"[^>]*>(.*?)</span>', chunk, re.S | re.I)]
        tags = [t for t in tags if t and len(t) < 30]

        low = (chunk + " " + " ".join(tags)).lower()
        if any(k in low for k in ["co-op", "coop", "2 players", "3 players", "4 players", "multiplayer", "pvp"]):
            play_mode = "Multiplayer"
        elif "singleplayer" in low or "1 player" in low:
            play_mode = "Singleplayer"
        else:
            play_mode = "Singleplayer"

        cats = [main_cat]
        if sub_cat:
            cats.append(sub_cat)

        results.append({
            "id": map_id,
            "title": title,
            "author": author,
            "category": main_cat,
            "categories": cats,
            "mc_version": mc_ver,
            "language": forced_lang or "English",
            "play_mode": play_mode,
            "tags": tags,
            "downloads": downloads,
            "rating": rating,
            "image_url": img,
            "page_url": BASE + rel,
            "url": "",
        })
    return results


def main():
    worlds = {}

    for main_cat, path, sub_cat in SECTIONS:
        for page in range(1, 6):
            url = f"{BASE}{path}?page={page}"
            try:
                html = fetch(url)
                items = parse_cards(html, main_cat, sub_cat)
                if not items:
                    break
                for it in items:
                    mid = it["id"]
                    if mid not in worlds:
                        worlds[mid] = it
                    else:
                        for c in it["categories"]:
                            if c not in worlds[mid]["categories"]:
                                worlds[mid]["categories"].append(c)
                        if it["downloads"] > worlds[mid]["downloads"]:
                            worlds[mid]["downloads"] = it["downloads"]
                        if it["rating"] > worlds[mid]["rating"]:
                            worlds[mid]["rating"] = it["rating"]
                time.sleep(0.3)
            except Exception as ex:
                print("Skip", url, ex)
                break

    # Проходим по языковым фильтрам сайта, чтобы проставить настоящие языки
    for lang in LANGUAGES:
        if lang == "English":
            continue
        for page in range(1, 4):
            url = f"{BASE}/maps?language={urllib.parse.quote(lang)}&page={page}"
            try:
                html = fetch(url)
                items = parse_cards(html, "Adventure", None, forced_lang=lang)
                if not items:
                    break
                for it in items:
                    mid = it["id"]
                    if mid in worlds:
                        worlds[mid]["language"] = lang
                    else:
                        worlds[mid] = it
                time.sleep(0.3)
            except Exception:
                break

    out_list = list(worlds.values())
    for w in out_list:
        w.pop("id", None)

    out_list.sort(key=lambda x: x.get("downloads", 0), reverse=True)
    with open("worlds/minecraftmaps.json", "w", encoding="utf-8") as f:
        json.dump({"worlds": out_list}, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(out_list)} maps")


if __name__ == "__main__":
    main()

