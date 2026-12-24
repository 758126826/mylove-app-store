#!/usr/bin/env python3
"""苹果 App Store 采集器：使用官方 iTunes Search API 查询公开元数据。

合规边界：只取名称/开发者/版本/更新时间/图标/官方链接等公开元数据，
不下载、不托管 IPA；按钮跳转官方 App Store。图标紧邻 App Store 跳转展示。
限流约 20 次/分钟，这里种子量小并逐个间隔查询、结果缓存到 data/apple.json。
"""
import json, os, time, urllib.parse, urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDS = os.path.join(ROOT, "data", "store-seeds.json")
OUT = os.path.join(ROOT, "data", "apple.json")


def search(term):
    q = urllib.parse.urlencode({"term": term, "entity": "software", "country": "CN", "limit": 5})
    req = urllib.request.Request("https://itunes.apple.com/search?" + q,
                                 headers={"User-Agent": "mylove-app-store-apple"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r).get("results", [])


def main():
    seeds = json.load(open(SEEDS, encoding="utf-8"))["apple"]
    items = []
    for s in seeds:
        try:
            results = search(s["term"])
        except Exception as e:
            print(f"  apple {s['term']}: {e}")
            continue
        hit = next((r for r in results if s["expect"].lower() in (r.get("trackName") or "").lower()), None)
        if not hit:
            print(f"  apple {s['term']}: no exact match, skipped")
            continue
        items.append({
            "id": f"apple-{hit['trackId']}",
            "name": hit.get("trackName", s["term"]),
            "fullName": hit.get("bundleId", ""),
            "author": hit.get("artistName", ""),
            "avatar": hit.get("artworkUrl100", ""),
            "source": "苹果 App Store",
            "category": s["category"],
            "platforms": s.get("platforms", ["ios"]),
            "zh": s["zh"],
            "en": "",
            "stars": 0, "forks": 0, "license": "", "openSource": False,
            "version": hit.get("version", ""),
            "updatedAt": (hit.get("currentVersionReleaseDate") or "")[:10],
            "homepage": hit.get("sellerUrl") or "",
            "repoUrl": hit.get("trackViewUrl", ""),
            "downloadUrl": hit.get("trackViewUrl", ""),
            "install": {}, "topics": [hit.get("primaryGenreName", "")],
            "history": [], "storeEntry": True,
            "rating": hit.get("averageUserRating"),
            "ratingCount": hit.get("userRatingCount") or hit.get("userRatingCountForCurrentVersion"),
            "fileSize": int(hit.get("fileSizeBytes") or 0),
            "minOs": hit.get("minimumOsVersion") or "",
            "screenshots": (hit.get("screenshotUrls") or [])[:5],
            "price": hit.get("formattedPrice") or "",
            "ageRating": hit.get("contentAdvisoryRating") or "",
        })
        time.sleep(3.2)  # 约 20 次/分钟限流内
    json.dump({"generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "count": len(items), "items": items},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"apple: {len(items)} / seeds {len(seeds)} -> {OUT}")


if __name__ == "__main__":
    main()
