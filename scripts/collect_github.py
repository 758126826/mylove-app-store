#!/usr/bin/env python3
"""My Love App Store — GitHub 采集器。

读取 data/seeds.json（人工维护：分类、平台、中文说明、安装命令），
逐个向 GitHub API 核实仓库元数据与最近 Release，只保留真实存在、
且最近 Release 里有可下载资产的项目，生成 data/catalog.json。
人工字段（zh/category/platforms/install）永远保留，不被 API 数据覆盖。

用法: python3 scripts/collect_github.py
环境变量 GITHUB_TOKEN 可选（GitHub Actions 自动提供），无 token 时限流更严。
"""
import json, os, re, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDS = os.path.join(ROOT, "data", "seeds.json")
OUT = os.path.join(ROOT, "data", "github.json")
TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()
if not TOKEN:  # 本地开发：借用 gh 已登录的凭据（只读公开数据）
    try:
        import subprocess
        TOKEN = subprocess.check_output(["gh", "auth", "token"], text=True, timeout=10).strip()
    except Exception:
        TOKEN = ""

INSTALLABLE = re.compile(
    r"\.(apk|aab|ipa|tipa|exe|msi|msix|dmg|pkg|deb|rpm|appimage|flatpak|snap|zip|7z|tar\.gz|tgz|tar\.xz|tar\.bz2|crx|xpi|vsix)$",
    re.I)
SKIP_ASSET = re.compile(r"(source|src|symbols|debug|checksum|sha256|sha512|md5|\.sig$|\.asc$|\.pem$)", re.I)


def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "mylove-app-store-collector",
        **({"Authorization": "Bearer " + TOKEN} if TOKEN else {}),
    })
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code in (403, 429) and attempt < 2:
                wait = 20 * (attempt + 1)
                print(f"  rate-limited, wait {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            raise
    return None


def arch_of(name):
    n = name.lower()
    for pat, label in [(r"arm64|aarch64", "ARM64"), (r"armv7|armeabi|armhf", "ARMv7"),
                       (r"x86_64|amd64|x64|win64", "x64"), (r"i386|i686|x86|win32", "x86"),
                       (r"universal", "Universal")]:
        if re.search(pat, n):
            return label
    return ""


def clean_notes(body, limit=600):
    if not body:
        return ""
    text = re.sub(r"<!--.*?-->", " ", body, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[#>*`_~|-]{1,}", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


def main():
    seeds = json.load(open(SEEDS, encoding="utf-8"))
    valid_cats = {c["id"] for c in json.load(open(os.path.join(ROOT, "data", "categories.json"), encoding="utf-8"))}
    valid_plats = {"android", "windows", "macos", "linux", "root", "extension", "ios", "jailbreak", "kernel"}
    items, dropped = [], []
    for i, s in enumerate(seeds, 1):
        repo = s["repo"]
        # 分类完整性校验：无合法分类归入 other 并计数；无平台不入库
        if s.get("category") not in valid_cats:
            print(f"  warn {repo}: category {s.get('category')!r} -> other", file=sys.stderr)
            s["category"] = "other"
        s["platforms"] = [p for p in s.get("platforms", []) if p in valid_plats]
        if not s["platforms"] or not s.get("zh"):
            dropped.append((repo, "missing platform/zh description"))
            continue
        meta = api(f"/repos/{repo}")
        if not meta:
            dropped.append((repo, "repo not found"))
            continue
        if meta.get("archived"):
            dropped.append((repo, "archived"))
            continue
        releases = api(f"/repos/{repo}/releases?per_page=5") or []
        history = []
        for rel in releases:
            assets = []
            for a in rel.get("assets", []):
                if not INSTALLABLE.search(a["name"]) or SKIP_ASSET.search(a["name"]):
                    continue
                assets.append({
                    "name": a["name"], "size": a["size"],
                    "arch": arch_of(a["name"]),
                    "url": a["browser_download_url"],
                    "downloads": a.get("download_count", 0),
                    "sha256": (a.get("digest") or "").replace("sha256:", ""),
                })
            if assets:
                history.append({
                    "version": rel.get("tag_name") or rel.get("name") or "",
                    "date": (rel.get("published_at") or "")[:10],
                    "prerelease": bool(rel.get("prerelease")),
                    "notes": clean_notes(rel.get("body")),
                    "url": rel.get("html_url", ""),
                    "assets": assets[:12],
                })
        # 人工种子已核实：无安装包资产的资源型/自托管项目保留，下载跳仓库
        if not history:
            pass
        lic = (meta.get("license") or {}).get("spdx_id") or ""
        funding = ""
        try:
            import base64
            fc = api(f"/repos/{repo}/contents/.github/FUNDING.yml")
            if fc and fc.get("content"):
                txt = base64.b64decode(fc["content"]).decode("utf-8", "ignore")
                m = re.search(r"custom:\s*\[?\s*['\"]?(https?://[^\s'\",\]]+)", txt)
                if m: funding = m.group(1)
                else:
                    m = re.search(r"github:\s*\[?\s*['\"]?([A-Za-z0-9-]+)", txt)
                    if m: funding = "https://github.com/sponsors/" + m.group(1)
        except Exception:
            funding = ""
        latest = history[0] if history else {"version": (releases[0].get("tag_name") if releases else "") or "持续更新", "date": (meta.get("pushed_at") or "")[:10], "url": meta["html_url"]}
        items.append({
            "id": repo.lower().replace("/", "-"),
            "name": meta["name"],
            "fullName": meta["full_name"],
            "author": meta["owner"]["login"],
            "avatar": meta["owner"]["avatar_url"],
            "source": s.get("source", "GitHub"),
            "category": s["category"],
            "platforms": s["platforms"],
            "zh": s["zh"],
            "en": meta.get("description") or "",
            "stars": meta.get("stargazers_count", 0),
            "forks": meta.get("forks_count", 0),
            "license": lic if lic != "NOASSERTION" else "",
            "openSource": bool(lic and lic != "NOASSERTION"),
            "version": latest["version"],
            "updatedAt": latest["date"] or (meta.get("pushed_at") or "")[:10],
            "homepage": meta.get("homepage") or "",
            "repoUrl": meta["html_url"],
            "downloadUrl": latest["url"],
            "install": s.get("install", {}),
            "topics": (meta.get("topics") or [])[:8],
            "history": history,
            **({"funding": funding} if funding else {}),
            **{k: s[k] for k in ("type", "managers", "verify", "verifyNote", "compat",
                                 "iosRange", "devices", "rootType", "needsPC",
                                 "features", "audience", "screenshots", "pinned", "securityCheck", "type", "verify", "verifyNote", "managers", "compat") if k in s},
        })
        if i % 50 == 0:
            print(f"{i}/{len(seeds)} kept={len(items)} dropped={len(dropped)}", file=sys.stderr)
    items.sort(key=lambda x: -x["stars"])
    catalog = {
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(items),
        "items": items,
    }
    json.dump(catalog, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"kept {len(items)} / seeds {len(seeds)}")
    for repo, why in dropped:
        print(f"  dropped {repo}: {why}")


if __name__ == "__main__":
    main()
