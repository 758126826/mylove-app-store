#!/usr/bin/env python3
"""苹果 App Store 采集器 v2：官方渠道最大化扩充真实应用。
渠道（苹果官方公开接口，不爬站、不存 IPA）：
1. iTunes RSS 榜单：中国区各分类 免费/付费/畅销 Top200 + 港台美日韩总榜
2. iTunes Search API：人工种子精确匹配 + 关键词每日轮换扩充（累积不回退）
3. iTunes Lookup API：批量补全版本/评分/大小/更新说明/截图
版本变化追加 history 快照（自收录日起积累，旧版下载以官方商店为准）。
"""
import json, os, time, urllib.parse, urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDS = os.path.join(ROOT, "data", "store-seeds.json")
OUT = os.path.join(ROOT, "data", "apple.json")
UA = {"User-Agent": "mylove-app-store-apple"}
GENRES = [6000,6001,6002,6003,6004,6005,6006,6007,6008,6009,6010,6011,6012,
          6013,6014,6015,6016,6017,6018,6020,6022,6023,6024,6025,6026,6027]
GENRE_CAT = {"Games":"games","游戏":"games","Social Networking":"chat","社交":"chat",
 "Entertainment":"video","娱乐":"video","Photo & Video":"photo","摄影与录像":"photo",
 "Music":"music","音乐":"music","Productivity":"office","效率":"office",
 "Utilities":"system","工具":"system","Education":"education","教育":"education",
 "Finance":"life","财务":"life","Shopping":"life","购物":"life","Travel":"life","旅游":"life",
 "Navigation":"life","导航":"life","Health & Fitness":"health","健康健美":"health",
 "News":"reading","新闻":"reading","Books":"reading","图书":"reading",
 "Lifestyle":"life","生活":"life","Business":"office","商务":"office",
 "Developer Tools":"dev","开发工具":"dev","Graphics & Design":"photo","图形与设计":"photo",
 "Food & Drink":"life","Sports":"health","体育":"health","Weather":"life","天气":"life",
 "Reference":"reading","参考":"reading","Medical":"health","医疗":"health"}
KEYWORDS = ["聊天","短视频","购物","外卖","地图导航","音乐","视频播放","修图","办公","笔记",
 "翻译","词典","银行","支付","股票","基金","记账","健身","跑步","睡眠","天气","新闻",
 "小说阅读","漫画","直播","游戏","棋牌","儿童教育","英语学习","编程","设计","剪辑","相机",
 "扫描","文件管理","浏览器","邮箱","日历","待办事项","密码管理","加速器","壁纸","输入法",
 "打车","订票","酒店","美食","菜谱","二手交易","招聘","租房","汽车","家居","母婴","宠物",
 "摄影","绘画","冥想","瑜伽","健康管理","chat","video editor","photo editor","music player",
 "note taking","pdf reader","file manager","browser","email","calendar","fitness",
 "meditation","drawing","scanner","translator","dictionary","finance","shopping","travel"]

def get_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def search(term, limit=5):
    q = urllib.parse.urlencode({"term": term, "entity": "software", "country": "CN", "limit": limit})
    return get_json("https://itunes.apple.com/search?" + q).get("results", [])

def lookup(ids):
    out = []
    for i in range(0, len(ids), 150):
        q = urllib.parse.urlencode({"id": ",".join(str(x) for x in ids[i:i+150]), "country": "CN"})
        try:
            out += get_json("https://itunes.apple.com/lookup?" + q).get("results", [])
        except Exception as e:
            print(f"  lookup {i}: {e}")
        time.sleep(1.2)
    return out

def rss_chart(country, chart, genre=None):
    g = f"/genre={genre}" if genre else ""
    try:
        feed = get_json(f"https://itunes.apple.com/{country}/rss/{chart}/limit=200{g}/json").get("feed", {})
    except Exception as e:
        print(f"  rss {country} {chart} {genre}: {e}"); return []
    entries = feed.get("entry") or []
    if isinstance(entries, dict): entries = [entries]
    rows = []
    for rank, e in enumerate(entries, 1):
        tid = ((e.get("id") or {}).get("attributes") or {}).get("im:id")
        if tid: rows.append((int(tid), rank))
    return rows

def to_item(hit, category=None, zh="", chart=None):
    genre = hit.get("primaryGenreName", "")
    it = {"id": f"apple-{hit['trackId']}", "name": hit.get("trackName", ""),
     "fullName": hit.get("bundleId", ""), "author": hit.get("artistName", ""),
     "avatar": hit.get("artworkUrl100", ""), "source": "苹果 App Store",
     "category": category or GENRE_CAT.get(genre, "other"), "platforms": ["ios"],
     "zh": zh or (f"苹果 App Store 应用（{genre}），官方链接下载。" if genre else "苹果 App Store 应用，官方链接下载。"),
     "en": (hit.get("description") or "")[:240], "stars": 0, "forks": 0, "license": "",
     "openSource": False, "version": hit.get("version", ""),
     "updatedAt": (hit.get("currentVersionReleaseDate") or "")[:10],
     "homepage": hit.get("sellerUrl") or "", "repoUrl": hit.get("trackViewUrl", ""),
     "downloadUrl": hit.get("trackViewUrl", ""), "install": {},
     "topics": [genre] if genre else [], "history": [], "storeEntry": True, "realApp": True,
     "rating": hit.get("averageUserRating"),
     "ratingCount": hit.get("userRatingCount") or hit.get("userRatingCountForCurrentVersion"),
     "fileSize": int(hit.get("fileSizeBytes") or 0), "minOs": hit.get("minimumOsVersion") or "",
     "screenshots": (hit.get("screenshotUrls") or [])[:5],
     "price": hit.get("formattedPrice") or "", "ageRating": hit.get("contentAdvisoryRating") or "",
     "releaseNotes": (hit.get("releaseNotes") or "")[:600]}
    if chart: it["chartRank"] = chart
    return it

def snapshot(it):
    return {"version": it.get("version", ""), "date": it.get("updatedAt", ""),
            "notes": (it.get("releaseNotes") or "")[:600], "size": it.get("fileSize") or 0,
            "assets": [], "snapshotAt": datetime.now(timezone.utc).strftime("%Y-%m-%d")}

def merge_into(store, item):
    old = store.get(item["id"])
    if not old:
        if item.get("version"): item["history"] = [snapshot(item)]
        store[item["id"]] = item; return
    hist = old.get("history") or []
    if item.get("version") and (not hist or hist[0].get("version") != item["version"]):
        hist = [snapshot(item)] + hist
    keep = old.get("zh") if old.get("seedZh") else None
    curated = old.get("curatedStore")
    old.update({k: v for k, v in item.items() if v not in ("", None, [], 0)})
    if keep: old["zh"] = keep
    if curated: old["curatedStore"] = True
    old["history"] = hist[:60]

def main():
    seeds = json.load(open(SEEDS, encoding="utf-8"))["apple"]
    store = {}
    if os.path.exists(OUT):
        for it in json.load(open(OUT, encoding="utf-8")).get("items", []):
            store[it["id"]] = it
    before = len(store); print(f"apple existing {before}")
    for s in seeds:
        try: results = search(s["term"])
        except Exception as e: print(f"  seed {s['term']}: {e}"); continue
        hit = next((r for r in results if s["expect"].lower() in (r.get("trackName") or "").lower()), None)
        if hit:
            it = to_item(hit, s["category"], s["zh"]); it["seedZh"] = True; it["curatedStore"] = True
            merge_into(store, it)
        time.sleep(3.2)
    chart_rank = {}
    jobs = [("cn", c, g) for g in GENRES for c in
            ("topfreeapplications", "toppaidapplications", "topgrossingapplications")]
    jobs += [(ct, c, None) for ct in ("cn", "hk", "tw", "us", "jp", "kr") for c in
             ("topfreeapplications", "toppaidapplications", "topgrossingapplications")]
    for country, chart, genre in jobs:
        for tid, rank in rss_chart(country, chart, genre):
            k = f"apple-{tid}"
            if k not in chart_rank or rank < chart_rank[k]: chart_rank[k] = rank
        time.sleep(0.35)
    print(f"apple chart ids {len(chart_rank)}")
    new_ids = [int(k.split("-")[1]) for k in chart_rank if k not in store]
    for hit in lookup(new_ids):
        merge_into(store, to_item(hit, chart=chart_rank.get(f"apple-{hit['trackId']}")))
    for k, rank in chart_rank.items():
        if k in store: store[k]["chartRank"] = min(rank, store[k].get("chartRank") or 999)
    day = datetime.now(timezone.utc).timetuple().tm_yday
    for i in range(12):
        kw = KEYWORDS[(day * 12 + i) % len(KEYWORDS)]
        try:
            for hit in search(kw, limit=50): merge_into(store, to_item(hit))
        except Exception as e: print(f"  kw {kw}: {e}")
        time.sleep(3.2)
    items = sorted(store.values(), key=lambda i: (0 if i.get("curatedStore") else 1,
                   i.get("chartRank") or 999, -(i.get("ratingCount") or 0)))
    json.dump({"generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "count": len(items), "items": items},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"apple: {before} -> {len(items)} -> {OUT}")

if __name__ == "__main__":
    main()
