#!/usr/bin/env python3
"""F-Droid 采集器：官方仓库索引 index-v2.json（分类/本地化说明/版本/APK 哈希）。
选品：近 3 年有更新、有说明；中文说明优先，其次最近更新，限量收录。
历史版本取主索引最近 3 版（archive 索引体积过大，未并入每日任务）。
用法: python3 scripts/collect_fdroid.py [最多条数，默认700]
"""
import os, sys
from datetime import datetime, timezone, timedelta
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import fetch_json, write_items, base_item, keyword_category

INDEX = "https://f-droid.org/repo/index-v2.json"
CAT_MAP = {"Internet":"browser","Multimedia":"video","Graphics":"photo","Office":"office",
 "Writing":"notes","Development":"dev","Games":"games","Money":"life","Navigation":"life",
 "Phone & SMS":"chat","Reading":"reading","Science & Education":"education","Security":"security",
 "Sports & Health":"health","System":"system","Theming":"theme","Time":"life",
 "Connectivity":"network","Weather":"life"}

def loc(d, key, langs, strict=False):
    v = (d or {}).get(key) or {}
    if isinstance(v, dict):
        for lang in langs:
            if v.get(lang):
                return v[lang]
        return "" if strict else next((x for x in v.values() if x), "")
    return v or ""

def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    index = fetch_json(INDEX, timeout=180)
    cutoff = datetime.now(timezone.utc) - timedelta(days=3*365)
    cand = []
    for pkg, app in (index.get("packages") or {}).items():
        meta = app.get("metadata") or {}
        versions = sorted((app.get("versions") or {}).values(),
                            key=lambda v: v.get("added") or 0, reverse=True)
        if not versions:
            continue
        added = datetime.fromtimestamp((versions[0].get("added") or 0)/1000, timezone.utc)
        if added < cutoff:
            continue
        szh = loc(meta, "summary", ["zh-CN", "zh"], strict=True)
        sen = loc(meta, "summary", ["en-US", "en"], strict=True) or loc(meta, "summary", ["en-US"])
        if not (szh or sen):
            continue
        history = []
        for v in versions[:2]:
            f = v.get("file") or {}
            if not f.get("name"):
                continue
            history.append({
                "version": v.get("versionName", ""),
                "date": datetime.fromtimestamp((v.get("added") or 0)/1000, timezone.utc).strftime("%Y-%m-%d"),
                "prerelease": False,
                "notes": (loc(v, "whatsNew", ["zh-CN", "en-US"])[:160]
                          if isinstance(v.get("whatsNew"), dict) else ""),
                "url": f"https://f-droid.org/packages/{pkg}/",
                "assets": [{"name": f["name"].lstrip("/"), "size": f.get("size", 0), "arch": "",
                            "url": "https://f-droid.org/repo" + f["name"],
                            "downloads": 0, "sha256": f.get("sha256", "")}],
            })
        if not history:
            continue
        cats = meta.get("categories") or []
        shots = []
        for lang in ("zh-CN", "en-US"):
            for shot in ((meta.get("screenshots") or {}).get("phone") or {}).get(lang) or []:
                if isinstance(shot, dict) and shot.get("name"):
                    shots.append("https://f-droid.org/repo/" + pkg + "/" + lang + "/" + shot["name"].lstrip("/"))
            if shots: break
        icon_v = (meta.get("icon") or {}).get("en-US") or {}
        icon = icon_v.get("name", "") if isinstance(icon_v, dict) else str(icon_v)
        cand.append((1 if szh else 0, added, base_item(
            id="fdroid-" + pkg, name=loc(meta, "name", ["zh-CN", "en-US"]) or pkg,
            fullName=pkg, author=meta.get("authorName") or "",
            avatar=("https://f-droid.org/repo/" + pkg + "/en-US/" + icon) if icon else "",
            source="F-Droid",
            category=(next((CAT_MAP[c] for c in cats if c in CAT_MAP), None)
                      or keyword_category(" ".join(cats) + " " + sen)),
            platforms=["android"], zh=szh, en=sen,
            license=meta.get("license") or "", openSource=True,
            version=history[0]["version"], updatedAt=history[0]["date"],
            homepage=meta.get("webSite") or "",
            repoUrl=meta.get("sourceCode") or f"https://f-droid.org/packages/{pkg}/",
            downloadUrl=f"https://f-droid.org/packages/{pkg}/",
            install={"fdroid": pkg}, topics=cats[:8], history=history,
            screenshots=shots[:5], antiFeatures=list((versions[0].get("antiFeatures") or {}).keys()))))
    cand.sort(key=lambda x: (x[0], x[1]), reverse=True)
    items = [c[2] for c in cand[:limit]]
    print(f"fdroid candidates={len(cand)} zh_included={sum(c[0] for c in cand[:limit])}")
    write_items("fdroid.json", items)

if __name__ == "__main__":
    main()
