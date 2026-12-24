#!/usr/bin/env python3
"""GitHub 自动发现管线（全量层）：按 topic/平台关键词轮换搜索，
只收非 fork、非归档、星标>=80、近 2 年有更新、有说明、
且最近 Release 有可安装资产的项目。结果与已查缓存存
data/discovery.json（提交回仓库），每日 Actions 轮换一批持续扩充。
搜索单次上限 1000 条、限流 30 次/分钟（带 token），这里每批只查
2 个查询、最多核实 140 个候选的 Release，远低于限流。
用法: python3 scripts/discover_github.py [每批核实数，默认140]
"""
BAD_WORDS = ("stealer","keylogger","spyware","stalkerware","ransomware","trojan","phishing","keygen","aimbot","wallhack","cheat")
import json, os, re, sys, time, urllib.parse, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, base_item, keyword_category

OUT = os.path.join(DATA, "discovery.json")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
if not TOKEN:
    try:
        import subprocess
        TOKEN = subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    except Exception:
        TOKEN = ""

QUERIES = [
    "topic:android-app", "topic:desktop-app", "topic:electron-app", "topic:tauri",
    "topic:flutter-app", "topic:magisk-module", "topic:kernelsu", "topic:lsposed",
    "topic:ios-jailbreak", "topic:windows-app", "topic:macos-app", "topic:linux-app",
    "topic:ai-tools", "topic:video-editor", "topic:music-player", "topic:file-manager",
    "topic:password-manager", "topic:note-taking", "topic:browser-extension",
    "topic:proxy", "topic:downloader", "topic:backup", "topic:remote-desktop",
    "topic:game-engine", "topic:emulator", "topic:pdf", "topic:markdown-editor",
    "topic:terminal", "topic:system-monitor", "topic:photo-editor", "topic:game", "topic:open-source-game", "topic:emulator",
    "topic:cli", "topic:self-hosted", "topic:docker", "topic:fonts", "topic:icon-pack",
    "topic:userscript", "topic:telegram-bot", "topic:dotfiles", "topic:awesome-list",
    "topic:custom-rom", "topic:home-assistant", "topic:dataset", "topic:prompt-engineering",
    "topic:smart-home", "topic:vscode-extension", "topic:obsidian-plugin", "topic:shizuku",
]
INSTALLABLE = re.compile(
    r"\.(apk|aab|ipa|tipa|exe|msi|msix|dmg|pkg|deb|rpm|appimage|flatpak|zip|7z|tar\.gz|tgz|tar\.xz|crx|xpi|vsix)$", re.I)
SKIP_ASSET = re.compile(r"(source|src|symbols|debug|checksum|sha256|sha512|md5|\.sig$|\.asc$)", re.I)
EXT_PLATFORM = {".apk": "android", ".aab": "android", ".exe": "windows", ".msi": "windows",
                ".msix": "windows", ".dmg": "macos", ".pkg": "macos", ".deb": "linux",
                ".rpm": "linux", ".appimage": "linux", ".flatpak": "linux",
                ".ipa": "ios", ".tipa": "jailbreak", ".crx": "extension", ".xpi": "extension"}


def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={
        "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "mylove-app-store-discovery",
        **({"Authorization": "Bearer " + TOKEN} if TOKEN else {})})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code in (403, 429):
            print(f"  rate limited on {path}, stop batch", file=sys.stderr)
            raise SystemExit(0) if False else RuntimeError("rate-limit")
        return None


def main():
    batch = int(sys.argv[1]) if len(sys.argv) > 1 else 140
    state = {"queryIndex": 0, "checked": [], "items": []}
    if os.path.exists(OUT):
        state = json.load(open(OUT, encoding="utf-8"))
    checked = set(state.get("checked", []))
    items = {i["fullName"].lower(): i for i in state.get("items", [])}
    seeds = set()
    seed_file = os.path.join(DATA, "seeds.json")
    if os.path.exists(seed_file):
        seeds = {s["repo"].lower() for s in json.load(open(seed_file, encoding="utf-8"))}
    cutoff = (datetime.now(timezone.utc) - timedelta(days=2 * 365)).strftime("%Y-%m-%d")
    qi = state.get("queryIndex", 0)
    verified = 0
    try:
        for _ in range(2):
            query = QUERIES[qi % len(QUERIES)]
            qi += 1
            q = urllib.parse.quote(f"{query} stars:>=80 fork:false archived:false pushed:>{cutoff}")
            res = api(f"/search/repositories?q={q}&sort=stars&order=desc&per_page=100")
            cands = (res or {}).get("items", [])
            print(f"query {query}: {len(cands)} candidates")
            for repo in cands:
                full = repo["full_name"]
                if full.lower() in checked or full.lower() in seeds:
                    continue
                if verified >= batch:
                    break
                checked.add(full.lower())
                verified += 1
                _text=(repo.get("name","")+" "+(repo.get("description") or "")).lower()
                if any(w in _text for w in BAD_WORDS):
                    continue
                if not repo.get("description"):
                    continue
                releases = api(f"/repos/{full}/releases?per_page=3") or []
                history, platforms = [], set()
                for rel in releases:
                    assets = []
                    for a in rel.get("assets", []):
                        if not INSTALLABLE.search(a["name"]) or SKIP_ASSET.search(a["name"]):
                            continue
                        ext = "." + a["name"].rsplit(".", 1)[-1].lower()
                        if ext in EXT_PLATFORM:
                            platforms.add(EXT_PLATFORM[ext])
                        assets.append({"name": a["name"], "size": a["size"], "arch": "",
                                       "url": a["browser_download_url"],
                                       "downloads": a.get("download_count", 0),
                                       "sha256": (a.get("digest") or "").replace("sha256:", "")})
                    if assets:
                        history.append({"version": rel.get("tag_name") or "",
                                        "date": (rel.get("published_at") or "")[:10],
                                        "prerelease": bool(rel.get("prerelease")),
                                        "notes": "", "url": rel.get("html_url", ""),
                                        "assets": assets[:8]})
                if not history or not platforms:
                    continue
                topics = repo.get("topics") or []
                if any(t in topics for t in ("magisk-module", "kernelsu", "lsposed")):
                    platforms.add("root")
                lic = (repo.get("license") or {}).get("spdx_id") or ""
                items[full.lower()] = base_item(
                    id=full.lower().replace("/", "-"), name=repo["name"], fullName=full,
                    author=repo["owner"]["login"], avatar=repo["owner"]["avatar_url"],
                    source="GitHub", category=keyword_category(
                        repo["name"] + " " + (repo.get("description") or "") + " " + " ".join(topics)),
                    platforms=sorted(platforms), zh="", en=repo.get("description") or "",
                    stars=repo.get("stargazers_count", 0), forks=repo.get("forks_count", 0),
                    license=lic if lic != "NOASSERTION" else "",
                    openSource=bool(lic and lic != "NOASSERTION"),
                    version=history[0]["version"], updatedAt=history[0]["date"],
                    homepage=repo.get("homepage") or "", repoUrl=repo["html_url"],
                    downloadUrl=history[0]["url"], install={}, topics=topics[:8],
                    history=history)
                time.sleep(0.05)
    except RuntimeError:
        pass
    out = {"generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "queryIndex": qi, "checked": sorted(checked),
           "count": len(items), "items": sorted(items.values(), key=lambda i: -i["stars"])}
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"discovery: checked+{verified} total_items={len(items)} next_query={qi % len(QUERIES)}")


if __name__ == "__main__":
    main()
