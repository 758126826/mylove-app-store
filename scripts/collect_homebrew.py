#!/usr/bin/env python3
"""Homebrew 采集器：官方 formulae.brew.sh API + 官方安装量统计。
Casks（图形应用）按近一年安装量取前列，Formulae（命令行工具）同样。
用法: python3 scripts/collect_homebrew.py [cask数] [formula数]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import fetch_json, write_items, base_item, keyword_category

def top_names(url, key, limit):
    d = fetch_json(url)
    rows = []
    for name, entries in (d.get("formulae") or {}).items():
        total = sum(int(str(e.get("count", "0")).replace(",", "")) for e in entries)
        rows.append((total, name))
    rows.sort(reverse=True)
    return [n for _, n in rows[:limit * 2]]

def main():
    cask_limit = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    formula_limit = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    items = []
    casks = {c["token"]: c for c in fetch_json("https://formulae.brew.sh/api/cask.json")}
    for token in top_names("https://formulae.brew.sh/api/analytics/cask-install/homebrew-cask/365d.json",
                           "cask", cask_limit):
        c = casks.get(token)
        if not c or token.startswith("font-") or not c.get("desc"):
            continue
        name = (c.get("name") or [token])[0]
        items.append(base_item(
            id="brew-cask-" + token, name=name, fullName=token,
            author="", avatar="", source="Homebrew",
            category=keyword_category(name + " " + c["desc"]),
            platforms=["macos"], zh="", en=c["desc"],
            license="", openSource=False,
            version=str(c.get("version") or ""), updatedAt="",
            homepage=c.get("homepage") or "",
            repoUrl=f"https://formulae.brew.sh/cask/{token}",
            downloadUrl=c.get("url") or f"https://formulae.brew.sh/cask/{token}",
            install={"brew": token}, topics=[], history=[]))
        if len(items) >= cask_limit:
            break
    formulae = {f["name"]: f for f in fetch_json("https://formulae.brew.sh/api/formula.json")}
    added = 0
    for name in top_names("https://formulae.brew.sh/api/analytics/install-on-request/homebrew-core/365d.json",
                          "formula", formula_limit):
        f = formulae.get(name)
        if not f or not f.get("desc"):
            continue
        items.append(base_item(
            id="brew-" + name, name=name, fullName=name, author="", avatar="",
            source="Homebrew", category=keyword_category(name + " " + f["desc"], "dev"),
            platforms=["macos", "linux"], zh="", en=f["desc"],
            license=f.get("license") or "", openSource=True,
            version=((f.get("versions") or {}).get("stable") or ""), updatedAt="",
            homepage=f.get("homepage") or "",
            repoUrl=f"https://formulae.brew.sh/formula/{name}",
            downloadUrl=f"https://formulae.brew.sh/formula/{name}",
            install={"brewFormula": name}, topics=[], history=[]))
        added += 1
        if added >= formula_limit:
            break
    write_items("homebrew.json", items)

if __name__ == "__main__":
    main()
