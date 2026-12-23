#!/usr/bin/env python3
"""Scoop 采集器：浅克隆官方 ScoopInstaller/Main 与 Extras 两个 bucket，
解析 bucket/*.json 清单。Extras 图形应用优先（带快捷方式者），Main 工具补充。
用法: python3 scripts/collect_scoop.py [最多条数，默认420]
"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import write_items, base_item, keyword_category

BUCKETS = [("extras", "https://github.com/ScoopInstaller/Extras.git"),
           ("main", "https://github.com/ScoopInstaller/Main.git")]

def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    cand = []
    with tempfile.TemporaryDirectory() as tmp:
        for bucket, url in BUCKETS:
            dest = os.path.join(tmp, bucket)
            subprocess.run(["git", "clone", "-q", "--depth", "1", url, dest],
                           check=True, timeout=300)
            bdir = os.path.join(dest, "bucket")
            for fn in sorted(os.listdir(bdir)):
                if not fn.endswith(".json"):
                    continue
                try:
                    m = json.load(open(os.path.join(bdir, fn), encoding="utf-8"))
                except Exception:
                    continue
                desc = m.get("description") or ""
                if not desc:
                    continue
                name = fn[:-5]
                gui = 1 if m.get("shortcuts") else 0
                cand.append((0 if bucket == "extras" else 1, -gui, name, bucket, m))
    cand.sort(key=lambda x: (x[0], x[1], x[2]))
    items = []
    for _, _, name, bucket, m in cand[:limit]:
        lic = m.get("license") or ""
        if isinstance(lic, dict):
            lic = lic.get("identifier") or ""
        items.append(base_item(
            id=f"scoop-{bucket}-{name}", name=name, fullName=name, author="",
            avatar="", source="Scoop",
            category=keyword_category(name + " " + m["description"]),
            platforms=["windows"], zh="", en=m["description"],
            license=lic, openSource=bool(lic),
            version=str(m.get("version") or ""), updatedAt="",
            homepage=m.get("homepage") or "",
            repoUrl=f"https://scoop.sh/#/apps?q={name}",
            downloadUrl=m.get("homepage") or f"https://scoop.sh/#/apps?q={name}",
            install={"scoop": name if bucket == "main" else f"extras/{name}"},
            topics=[bucket], history=[]))
    print(f"scoop candidates={len(cand)}")
    write_items("scoop.json", items)

if __name__ == "__main__":
    main()
