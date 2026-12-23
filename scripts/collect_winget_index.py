#!/usr/bin/env python3
"""Winget 全量采集器：下载微软官方 CDN 的 winget 源索引包（source.msix，
内含 SQLite index.db），取全部 PackageIdentifier 的最新版本、名称与标签。
索引不含软件说明，说明由精选 manifests 采集器与其它来源合并补齐。
"""
import os, sqlite3, sys, tempfile, urllib.request, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import write_items, base_item, keyword_category, UA

URL = "https://cdn.winget.microsoft.com/cache/source.msix"


def version_key(v):
    import re
    return [(0, int(x)) if x.isdigit() else (1, x) for x in re.split(r"[.\-+_]", str(v))]


def main():
    with tempfile.TemporaryDirectory() as tmp:
        msix = os.path.join(tmp, "source.msix")
        req = urllib.request.Request(URL, headers=UA)
        with urllib.request.urlopen(req, timeout=300) as r, open(msix, "wb") as f:
            while True:
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
        with zipfile.ZipFile(msix) as z:
            z.extract("Public/index.db", tmp)
        con = sqlite3.connect(os.path.join(tmp, "Public", "index.db"))
        cur = con.cursor()
        tags = {}
        for mid, tag in cur.execute(
                "SELECT tm.manifest, t.tag FROM tags_map tm JOIN tags t ON t.rowid=tm.tag"):
            tags.setdefault(mid, []).append(tag)
        best = {}
        for rowid, pkg_id, name, version in cur.execute(
                """SELECT m.rowid, i.id, n.name, v.version FROM manifest m
                   JOIN ids i ON i.rowid=m.id JOIN names n ON n.rowid=m.name
                   JOIN versions v ON v.rowid=m.version"""):
            cur_best = best.get(pkg_id)
            if not cur_best or version_key(version) > version_key(cur_best[2]):
                best[pkg_id] = (rowid, name, version)
        items = []
        for pkg_id, (rowid, name, version) in best.items():
            t = tags.get(rowid, [])[:8]
            publisher = pkg_id.split(".")[0]
            items.append(base_item(
                id="winget-" + pkg_id.lower(), name=name or pkg_id,
                fullName=pkg_id, author=publisher, avatar="", source="Winget",
                category=keyword_category(name + " " + " ".join(t)),
                platforms=["windows"], zh="", en="",
                license="", openSource=False, version=str(version), updatedAt="",
                homepage="", repoUrl="https://github.com/microsoft/winget-pkgs",
                downloadUrl="", install={"winget": pkg_id}, topics=t, history=[]))
        print(f"winget index packages={len(items)} with_tags={sum(1 for i in items if i['topics'])}")
        write_items("winget-index.json", items)


if __name__ == "__main__":
    main()
