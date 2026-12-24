#!/usr/bin/env python3
"""双层目录合并：
精选层 = 人工种子 GitHub + 苹果官方 API + 闭源商店精选（中文说明，首页默认展示）
全量层 = F-Droid/Flathub/Homebrew/Scoop/Winget/GitHub 自动发现（尽量全量）
同软件多来源去重合并为一条，sources 数组列全部来源与安装方式；
与精选层同名的全量条目并入精选条目，不重复出现。
输出 data/catalog.json（精选）+ data/catalog-full.json（全量，懒加载）。
"""
import json, os, re, sys
from collections import Counter
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, norm_name, keyword_category

GENERIC = {"files", "notes", "music", "photos", "calendar", "clock", "weather",
           "terminal", "settings", "gallery", "camera", "contacts", "messages",
           "browser", "editor", "player", "recorder", "calculator", "mail",
           "maps", "map", "news", "store", "home", "search", "tools", "utils",
           "manager", "viewer", "reader", "chat", "video", "audio", "image"}


# 安全排除：病毒/木马/勒索/挖矿/间谍窃取/盗号钓鱼/破解盗版/作弊外挂（名称或说明命中即排除，人工种子白名单优先）
BAD_WORDS = ("stealer", "keylogger", "spyware", "stalkerware", "ransomware", "trojan",
             "ratware", "phishing kit", "credential stealer", "password stealer",
             "cracked version", "keygen", "aimbot", "wallhack", "game cheat",
             "盗号", "窃取密码", "木马病毒", "勒索病毒", "挖矿木马", "破解版下载", "游戏外挂")
def is_unsafe(it):
    if it.get("pinned"):
        return False
    text = (it.get("name","")+" "+it.get("fullName","")+" "+it.get("zh","")+" "+it.get("en","")).lower()
    return any(w in text for w in BAD_WORDS)

def load(name, default):
    p = os.path.join(DATA, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default


def merge_key(it):
    if it.get("discontinued"):
        return "id:" + it["id"]
    full = (it.get("fullName") or "").lower()
    if full.count(".") >= 2 and "/" not in full:  # 包名 com.example.app
        return "pkg:" + full
    if "/" in full:  # GitHub 仓库以 owner/repo 为准，避免同名 android/dotfiles 误合并
        return "repo:" + full
    n = norm_name(it.get("name"))
    if len(n) >= 4 and n not in GENERIC:
        return "name:" + n
    return "id:" + it["id"]


def source_entry(it):
    return {"source": it["source"], "url": it.get("downloadUrl") or it.get("repoUrl") or "",
            "packageId": it.get("fullName") or "", "install": it.get("install") or {},
            "version": it.get("version") or "", "updatedAt": it.get("updatedAt") or ""}


def absorb(dst, src):
    """把 src 合并进 dst（dst 优先保留人工字段）。"""
    seen = {(s["source"], s["packageId"]) for s in dst["sources"]}
    for s in src.get("sources") or [source_entry(src)]:
        if (s["source"], s["packageId"]) not in seen:
            dst["sources"].append(s)
            seen.add((s["source"], s["packageId"]))
    for p in src.get("platforms") or []:
        if p not in dst["platforms"]:
            dst["platforms"].append(p)
    for k, v in (src.get("install") or {}).items():
        dst["install"].setdefault(k, v)
    if not dst.get("zh") and src.get("zh"):
        dst["zh"] = src["zh"]
    if len(src.get("en") or "") > len(dst.get("en") or ""):
        dst["en"] = src["en"]
    if not dst.get("avatar") and src.get("avatar"):
        dst["avatar"] = src["avatar"]
    if not dst.get("license") and src.get("license"):
        dst["license"] = src["license"]
    if not dst.get("history") and src.get("history"):
        dst["history"] = src["history"]
    if not dst.get("version") and src.get("version"):
        dst["version"] = src["version"]
    if (src.get("updatedAt") or "") > (dst.get("updatedAt") or ""):
        dst["updatedAt"] = src["updatedAt"]
    dst["stars"] = max(dst.get("stars") or 0, src.get("stars") or 0)
    dst["openSource"] = bool(dst.get("openSource") or src.get("openSource"))
    for k in ("screenshots","antiFeatures","price","ageRating","pinned","features","audience","funding","rating","ratingCount","extReviews","extReviewsAt","fileSize","minOs","securityCheck","realApp","chartRank","discontinued"):
        if not dst.get(k) and src.get(k):
            dst[k]=src[k]
    for t in src.get("topics") or []:
        if t not in dst["topics"] and len(dst["topics"]) < 8:
            dst["topics"].append(t)
    return dst


def trim(it):
    """全量层瘦身：去掉空字段，说明截断，控制文件体积。"""
    if it.get("en"):
        it["en"] = it["en"][:240]
    for k in ("avatar", "zh", "en", "homepage", "repoUrl", "downloadUrl",
              "license", "topics", "history", "forks", "downloads"):
        if not it.get(k):
            it.pop(k, None)
    return it


def main():
    valid_cats = {c["id"] for c in load("categories.json", [])}
    github = load("github.json", None)
    if github is None:  # 兼容旧 catalog 中的 GitHub 子集
        old = load("catalog.json", {"items": []})
        github_items = [i for i in old.get("items", []) if i.get("source") == "GitHub"
                        and not i.get("storeEntry")]
    else:
        github_items = github.get("items", [])
    blocklist = set(load("blocklist.json", []))
    apple_items = load("apple.json", {"items": []}).get("items", [])
    apple_curated = [i for i in apple_items if i.get("curatedStore")]
    apple_full = [i for i in apple_items if i not in apple_curated]
    curated_raw = (github_items + apple_curated
                   + load("store-seeds.json", {"entries": []}).get("entries", []))
    full_raw = list(apple_full)
    for name in ("fdroid.json", "flathub.json", "homebrew.json", "scoop.json",
                 "winget.json", "winget-index.json", "discovery.json"):
        full_raw += load(name, {"items": []}).get("items", [])

    def prepare(it, tier):
        it = dict(it)
        it["tier"] = tier
        it.setdefault("topics", [])
        it.setdefault("install", {})
        it.setdefault("stars", 0)
        it.setdefault("forks", 0)
        if it.get("category") not in valid_cats:
            it["category"] = "other"
        if it["category"] == "other":
            it["category"] = keyword_category(
                it.get("name","")+" "+it.get("zh","")+" "+it.get("en","")+" "+" ".join(it.get("topics") or []))
        it["sources"] = [source_entry(it)]
        if it.get("category") == "games":
            text = (it.get("name","")+" "+it.get("zh","")+" "+it.get("en","")+" "+" ".join(it.get("topics") or [])).lower()
            rules = [("game-board",("chess","card game","board game","棋","牌","sudoku","数独","solitaire")),
             ("game-shooter",("shooter","fps","racing","race","射击","竞速","赛车","battle royale","大逃杀")),
             ("game-rpg",("rpg","role-playing","roguelike","dungeon","角色扮演","地牢")),
             ("game-strategy",("strategy","tower defense","simulation","tycoon","策略","塔防","模拟","经营")),
             ("game-casual",("puzzle","casual","match","益智","休闲","消除","music game","rhythm")),
             ("game-action",("action","adventure","platformer","动作","冒险","跳跃"))]
            for sub, keys in rules:
                if any(k in text for k in keys):
                    it["category"]=sub; break
            else:
                it["category"]="game-indie" if tier=="curated" else "game-classic"
        return it

    curated, by_key, by_id, dropped, merged_count = [], {}, {}, 0, 0
    for raw in curated_raw:
        if raw.get("id") in blocklist:
            dropped += 1; continue
        if not raw.get("platforms") or not raw.get("source") or not raw.get("id"):
            dropped += 1
            continue
        it = prepare(raw, "curated")
        key = merge_key(it)
        if key in by_key:
            absorb(by_key[key], it)
            merged_count += 1
        elif it["id"] in by_id:
            absorb(by_id[it["id"]], it)
            merged_count += 1
        else:
            curated.append(it)
            by_key[key] = it
            by_id[it["id"]] = it

    full = []
    excluded_unsafe = 0
    for raw in full_raw:
        if is_unsafe(raw):
            excluded_unsafe += 1
            continue
        if not raw.get("platforms") or not raw.get("source") or not raw.get("id"):
            dropped += 1
            continue
        it = prepare(raw, "full")
        key = merge_key(it)
        target = by_key.get(key) or by_id.get(it["id"])
        if target is not None:
            absorb(target, it)
            merged_count += 1
        else:
            full.append(it)
            by_key[key] = it
            by_id[it["id"]] = it

    store_hist = load("store-history.json", {})
    for it in curated + full:
        rows = store_hist.get(it["id"])
        if rows and not it.get("history"):
            it["history"] = rows
        elif rows and it.get("history"):
            seen = {r.get("version") for r in it["history"]}
            it["history"] = it["history"] + [r for r in rows if r.get("version") not in seen]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    old_added = {}
    for fn in ("catalog.json", "catalog-full.json"):
        for oi in load(fn, {"items": []}).get("items", []):
            if oi.get("addedAt"):
                old_added[oi["id"]] = oi["addedAt"]
            elif fn == "catalog.json":
                old_added.setdefault(oi["id"], "2026-12-23")
    for it in curated + full:
        it["addedAt"] = old_added.get(it["id"], now[:10])
    all_items = curated + full
    src_counts = Counter()
    for it in all_items:
        for s in {x["source"] for x in it["sources"]}:
            src_counts[s] += 1
    meta = {"generatedAt": now, "curatedCount": len(curated), "fullCount": len(full),
            "totalCount": len(all_items), "mergedCount": merged_count,
            "sources": dict(src_counts),
            "categories": dict(Counter(i["category"] for i in all_items)),
            "otherCount": sum(1 for i in all_items if i["category"] == "other"),
            "excludedUnsafe": excluded_unsafe,
            "gameCount": sum(1 for i in all_items if i["category"].startswith("game"))}
    json.dump({**meta, "count": len(curated), "items": curated},
              open(os.path.join(DATA, "catalog.json"), "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))
    json.dump({**meta, "count": len(full), "items": [trim(i) for i in full]},
              open(os.path.join(DATA, "catalog-full.json"), "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))
    # 全量按分类分片（懒加载）
    import collections as _c
    shards = _c.defaultdict(list)
    for it in full: shards[it["category"]].append(trim(dict(it)))
    os.makedirs(os.path.join(DATA, "shards"), exist_ok=True)
    for cat_id, lst in shards.items():
        json.dump({"count": len(lst), "items": lst},
                  open(os.path.join(DATA, "shards", cat_id + ".json"), "w", encoding="utf-8"),
                  ensure_ascii=False, separators=(",", ":"))
    # RSS 更新订阅（精选层最近更新 50 条）
    import xml.sax.saxutils as xu
    from email.utils import format_datetime
    recent = sorted([i for i in curated if i.get("updatedAt")],
                    key=lambda i: i["updatedAt"], reverse=True)[:50]
    rss = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<rss version="2.0"><channel><title>My Love 软件商店更新</title>',
           '<link>https://758126826.github.io/mylove-app-store/</link>',
           '<description>精选软件最新版本更新</description>']
    for it in recent:
        ver = it.get("version") or ""
        if ver and not any(ch.isdigit() for ch in ver):
            ver = ""
        title = it["name"] + (f" {ver}" if ver and ver.lower() not in it["name"].lower() else "")
        try:
            pub = format_datetime(datetime.fromisoformat(it["updatedAt"][:10]).replace(tzinfo=timezone.utc))
        except Exception:
            pub = format_datetime(datetime.now(timezone.utc))
        rss.append("<item><title>%s</title><link>https://758126826.github.io/mylove-app-store/apps/%s/</link>"
                   "<description>%s</description><pubDate>%s</pubDate></item>" % (
                       xu.escape(title), xu.escape(it["id"]),
                       xu.escape(it.get("zh") or it.get("en") or ""), pub))
    rss.append("</channel></rss>")
    open(os.path.join(os.path.dirname(DATA), "feed.xml"), "w", encoding="utf-8").write("\n".join(rss))
    # 来源健康状态：各数据源文件条数与生成时间（每日同步日志口径）
    health = []
    for fn, label in (("github.json","GitHub 精选种子"),("apple.json","苹果 App Store"),
            ("fdroid.json","F-Droid"),("flathub.json","Flathub"),("homebrew.json","Homebrew"),
            ("scoop.json","Scoop"),("winget.json","Winget 精选"),("winget-index.json","Winget 全量索引"),
            ("discovery.json","GitHub 自动发现")):
        d = load(fn, None)
        if d is None:
            health.append({"source": label, "ok": False, "count": 0, "generatedAt": "", "note": "本次同步无数据文件"})
        else:
            health.append({"source": label, "ok": bool(d.get("items")),
                           "count": len(d.get("items", [])),
                           "generatedAt": d.get("generatedAt", ""), "note": ""})
    json.dump({"generatedAt": now, "sources": health,
               "catalogSources": dict(src_counts)},
              open(os.path.join(DATA, "source-health.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"curated={len(curated)} full={len(full)} total={len(all_items)} "
          f"merged={merged_count} dropped={dropped} other={meta['otherCount']}")
    print("sources:", dict(src_counts))
    print("categories:", meta["categories"])


if __name__ == "__main__":
    main()
