#!/usr/bin/env python3
"""真实商店应用版本快照：每日同步时记录当前版本，积累历史版本时间线。
Apple 有真实版本号/日期/更新说明/大小；闭源安卓商店官方不提供版本接口，
只记录收录快照日期与来源，版本以商店为准。如实标注，不造假、不存安装包。
输出 data/store-history.json，merge_catalog 合并进条目 history。"""
import json, os
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(DATA, "store-history.json")

def load(name, default):
    p = os.path.join(DATA, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default

def main():
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    hist = load("store-history.json", {})
    changed = 0
    # Apple：真实版本快照
    for it in load("apple.json", {"items": []}).get("items", []):
        rows = hist.get(it["id"], [])
        ver = it.get("version", "")
        if ver and (not rows or rows[0].get("version") != ver):
            rows = [{"version": ver, "date": it.get("updatedAt", ""),
                     "notes": (it.get("releaseNotes") or "")[:600],
                     "size": it.get("fileSize") or 0, "assets": [],
                     "snapshotAt": today, "source": "苹果 App Store"}] + rows
            hist[it["id"]] = rows[:60]; changed += 1
    # 闭源商店精选：首次收录快照（版本以商店为准）
    for e in load("store-seeds.json", {"entries": []}).get("entries", []):
        if e.get("discontinued"):
            continue
        if e["id"] not in hist:
            hist[e["id"]] = [{"version": e.get("version") or "以商店为准", "date": today,
                              "notes": "历史记录自收录日起积累，旧版下载以官方商店为准。",
                              "size": 0, "assets": [], "snapshotAt": today,
                              "source": e.get("source", "")}]
            changed += 1
    json.dump(hist, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"store-history: {len(hist)} 条目，本次新增/更新 {changed}")

if __name__ == "__main__":
    main()
