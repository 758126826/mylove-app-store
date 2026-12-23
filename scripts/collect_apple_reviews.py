#!/usr/bin/env python3
"""苹果 App Store 高赞评论：官方 customer reviews RSS（mosthelpful）。
每款最多 2 条高分 + 1 条低分代表性评论，短摘录并标注来源/作者/日期/星级。
同步失败保留旧数据。低频每日一次，逐个间隔 1 秒。"""
import json, os, time, urllib.request
from datetime import datetime, timezone
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "apple.json")

def fetch(app_id):
    url = f"https://itunes.apple.com/cn/rss/customerreviews/page=1/id={app_id}/sortby=mosthelpful/json"
    req = urllib.request.Request(url, headers={"User-Agent": "mylove-app-store-apple-reviews"})
    with urllib.request.urlopen(req, timeout=30) as r:
        feed = json.load(r).get("feed", {})
    entries = feed.get("entry") or []
    if isinstance(entries, dict): entries = [entries]
    out = []
    for e in entries:
        if "im:rating" not in e: continue
        out.append({
            "author": (e.get("author", {}).get("name", {}) or {}).get("label", ""),
            "date": ((e.get("updated", {}) or {}).get("label", ""))[:10],
            "stars": int((e.get("im:rating", {}) or {}).get("label", 0) or 0),
            "title": (e.get("title", {}) or {}).get("label", ""),
            "text": ((e.get("content", {}) or {}).get("label", ""))[:160],
            "source": "苹果 App Store",
        })
    good = [x for x in out if x["stars"] >= 4][:2]
    bad = [x for x in out if x["stars"] <= 2][:1]
    return good + bad

def main():
    data = json.load(open(OUT, encoding="utf-8"))
    ok = 0
    for it in data.get("items", []):
        app_id = it["id"].replace("apple-", "")
        try:
            revs = fetch(app_id)
            if revs:
                it["extReviews"] = revs
                it["extReviewsAt"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
                ok += 1
        except Exception as e:
            print(f"  apple reviews {it['name']}: {e} (keep old)")
        time.sleep(1)
    json.dump(data, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"apple reviews: {ok}/{len(data.get('items', []))} apps with reviews")

if __name__ == "__main__":
    main()
