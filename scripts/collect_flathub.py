#!/usr/bin/env python3
"""Flathub 采集器：官方 API v2 热门集合（按上月安装量），限量收录 Linux 应用。
用法: python3 scripts/collect_flathub.py [最多条数，默认450]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import fetch_json, write_items, base_item, keyword_category

def epoch_date(v):
    if isinstance(v, (int, float)) and v > 0:
        from datetime import datetime, timezone
        return datetime.fromtimestamp(v, timezone.utc).strftime("%Y-%m-%d")
    return str(v or "")[:10]

CAT_MAP = {"audiovideo":"video","development":"dev","education":"education","game":"games",
 "graphics":"photo","network":"network","office":"office","science":"education",
 "settings":"system","system":"system","utility":"system"}

def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 2500
    # 热门集合只有第一页（250 条）；再按官方分类集合扩充，去重后按安装量排序
    urls = ["https://flathub.org/api/v2/collection/popular"] + [
        f"https://flathub.org/api/v2/collection/category/{c}" for c in
        ("AudioVideo", "Development", "Education", "Game", "Graphics",
         "Network", "Office", "Science", "System", "Utility")]
    by_id = {}
    for url in urls:
        try:
            d = fetch_json(url)
        except Exception as e:
            print(f"  flathub {url}: {e}")
            continue
        for h in d.get("hits") or []:
            if h.get("app_id"):
                by_id[h["app_id"]] = h
    hits = sorted(by_id.values(),
                  key=lambda h: h.get("installs_last_month") or 0, reverse=True)
    print(f"flathub unique candidates={len(hits)}")
    items = []
    for h in hits:
        app_id = h.get("app_id") or ""
        if not app_id or h.get("type") not in ("desktop-application", None):
            continue
        cats = [str(c).lower() for c in (h.get("main_categories") or [])]
        cat = next((CAT_MAP[c] for c in cats if c in CAT_MAP), None)
        if not cat:
            cat = keyword_category((h.get("name") or "") + " " + (h.get("summary") or ""))
        items.append(base_item(
            id="flathub-" + app_id, name=h.get("name") or app_id, fullName=app_id,
            author=h.get("developer_name") or "", avatar=h.get("icon") or "",
            source="Flathub", category=cat, platforms=["linux"],
            zh="", en=h.get("summary") or "",
            license=h.get("project_license") or "",
            openSource=bool(h.get("is_free_license")),
            version="", updatedAt=epoch_date(h.get("updated_at")),
            homepage="", repoUrl=f"https://flathub.org/apps/{app_id}",
            downloadUrl=f"https://flathub.org/apps/{app_id}",
            install={"flatpak": app_id},
            topics=(h.get("keywords") or [])[:8], history=[],
            downloads=h.get("installs_last_month") or 0))
        if len(items) >= limit:
            break
    write_items("flathub.json", items)

if __name__ == "__main__":
    main()
