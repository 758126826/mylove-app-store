#!/usr/bin/env python3
"""合并目录：GitHub 条目（data/catalog.json 中 source=GitHub 的部分）
+ 苹果 API 条目（data/apple.json）+ 闭源商店精选条目（data/store-seeds.json entries）
-> data/catalog.json。幂等：重复运行不会叠加条目。
每条必须有 platform + category + source，缺失的条目丢弃并报告。
"""
import json, os
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")


def load(name, default):
    p = os.path.join(DATA, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default


def main():
    catalog = load("catalog.json", {"items": []})
    github = [i for i in catalog.get("items", []) if i.get("source") == "GitHub"]
    apple = load("apple.json", {"items": []}).get("items", [])
    store = load("store-seeds.json", {"entries": []}).get("entries", [])
    valid_cats = {c["id"] for c in load("categories.json", [])}
    merged, seen, dropped = [], set(), 0
    for it in github + apple + store:
        if not it.get("platforms") or not it.get("source"):
            dropped += 1
            continue
        if it.get("category") not in valid_cats:
            it["category"] = "other"
        if it["id"] in seen:
            continue
        seen.add(it["id"])
        merged.append(it)
    from collections import Counter
    out = {
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(merged),
        "sources": dict(Counter(i["source"] for i in merged)),
        "items": merged,
    }
    json.dump(out, open(os.path.join(DATA, "catalog.json"), "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))
    print(f"merged {len(merged)} (github={len(github)} apple={len(apple)} store={len(store)} dropped={dropped})")
    print("sources:", out["sources"])


if __name__ == "__main__":
    main()
