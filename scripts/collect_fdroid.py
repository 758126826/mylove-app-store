#!/usr/bin/env python3
"""F-Droid 接入（可选，未并入每日任务）：拉取官方签名仓库索引 index-v2.json，
把应用映射为与 catalog 相同的字段结构，输出 data/fdroid.json 供合并审查。
F-Droid 索引含分类、本地化说明、每个版本 APK 的大小与 SHA-256。
用法: python3 scripts/collect_fdroid.py [最多条数]
"""
import json, os, sys, urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "fdroid.json")
INDEX = "https://f-droid.org/repo/index-v2.json"
CAT_MAP = {  # F-Droid 分类 -> 本站分类
    "Internet": "browser", "Multimedia": "video", "Graphics": "photo",
    "Office": "office", "Writing": "notes", "Development": "dev",
    "Games": "games", "Money": "life", "Navigation": "life",
    "Phone & SMS": "chat", "Reading": "reading", "Science & Education": "education",
    "Security": "security", "Sports & Health": "health", "System": "system",
    "Theming": "theme", "Time": "notes", "Connectivity": "network",
    "Weather": "life", "Writing": "notes",
}


def loc(d, key):
    v = (d or {}).get(key) or {}
    if isinstance(v, dict):
        return v.get("zh-CN") or v.get("en-US") or next(iter(v.values()), "")
    return v or ""


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    req = urllib.request.Request(INDEX, headers={"User-Agent": "mylove-app-store-fdroid"})
    with urllib.request.urlopen(req, timeout=120) as r:
        index = json.load(r)
    items = []
    for pkg, app in (index.get("packages") or {}).items():
        meta = app.get("metadata") or {}
        versions = app.get("versions") or {}
        history = []
        for v in list(versions.values())[:5]:
            f = (v.get("file") or {})
            history.append({
                "version": v.get("versionName", ""),
                "date": datetime.fromtimestamp((v.get("added") or 0) / 1000, timezone.utc).strftime("%Y-%m-%d"),
                "prerelease": False, "notes": loc(v.get("whatsNew"), "en-US") if isinstance(v.get("whatsNew"), dict) else "",
                "url": f"https://f-droid.org/packages/{pkg}/",
                "assets": [{"name": f.get("name", "").lstrip("/"), "size": f.get("size", 0),
                            "arch": "", "url": "https://f-droid.org/repo" + f.get("name", ""),
                            "downloads": 0, "sha256": f.get("sha256", "")}] if f.get("name") else [],
            })
        if not history or not history[0]["assets"]:
            continue
        cats = meta.get("categories") or []
        items.append({
            "id": "fdroid-" + pkg, "name": loc(meta, "name") or pkg,
            "fullName": pkg, "author": (meta.get("authorName") or ""),
            "avatar": "", "source": "F-Droid",
            "category": next((CAT_MAP[c] for c in cats if c in CAT_MAP), "other"),
            "platforms": ["android"],
            "zh": loc(meta, "summary"), "en": loc(meta, "summary"),
            "stars": 0, "forks": 0, "license": meta.get("license") or "",
            "openSource": True, "version": history[0]["version"],
            "updatedAt": history[0]["date"], "homepage": meta.get("webSite") or "",
            "repoUrl": meta.get("sourceCode") or f"https://f-droid.org/packages/{pkg}/",
            "downloadUrl": history[0]["url"], "install": {}, "topics": cats[:8],
            "history": history,
        })
        if limit and len(items) >= limit:
            break
    json.dump({"generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "count": len(items), "items": items},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"fdroid: {len(items)} apps -> {OUT}")


if __name__ == "__main__":
    main()
