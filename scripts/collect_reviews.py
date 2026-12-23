#!/usr/bin/env python3
"""把 GitHub Issues 里的软件评价同步为 data/reviews.json（评价数据进 git 备份）。

规则：每款软件一个 Issue，标题 `[评价] <app-id> <name>`，label=review；
评价 = Issue 下的评论，正文含【好评】或【差评】标记；
点赞 = 评论的 👍 reaction 数（GitHub 一人一赞，天然防刷）。
置顶不在这里写死：前端每次读取时按点赞数重新计算好/差各一条置顶。
"""
import json, os, re, subprocess, urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "reviews.json")
REPO = os.environ.get("GITHUB_REPOSITORY", "758126826/mylove-app-store")
TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()
if not TOKEN:
    try:
        TOKEN = subprocess.check_output(["gh", "auth", "token"], text=True, timeout=10).strip()
    except Exception:
        TOKEN = ""


def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "mylove-app-store-reviews",
        **({"Authorization": "Bearer " + TOKEN} if TOKEN else {}),
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def field(body, name):
    m = re.search(rf"{name}[：:]\s*(.+)", body)
    return m.group(1).strip()[:120] if m else ""


def parse_review(comment):
    body = comment.get("body") or ""
    if "【好评】" in body:
        kind = "good"
    elif "【差评】" in body:
        kind = "bad"
    else:
        return None
    stars = field(body, "星级")
    text = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    text = re.sub(r"【(好评|差评)】", "", text)
    for name in ("星级", "所用版本", "设备/系统", "优点/问题"):
        text = re.sub(rf"{name}[：:].*", "", text)
    text = re.sub(r"\n{2,}", "\n", text).strip()
    detail = field(body, "优点/问题")
    if detail:
        text = (detail + ("\n" + text if text else "")).strip()
    return {
        "id": comment["id"],
        "author": comment["user"]["login"],
        "avatar": comment["user"]["avatar_url"],
        "kind": kind,
        "stars": int(stars) if stars.isdigit() and 1 <= int(stars) <= 5 else None,
        "version": field(body, "所用版本"),
        "device": field(body, "设备/系统"),
        "text": text[:1000],
        "likes": (comment.get("reactions") or {}).get("+1", 0),
        "createdAt": comment.get("created_at", ""),
        "url": comment.get("html_url", ""),
    }


def main():
    apps = {}
    page = 1
    while True:
        issues = api(f"/repos/{REPO}/issues?labels=review&state=all&per_page=100&page={page}")
        if not issues:
            break
        for issue in issues:
            if "pull_request" in issue:
                continue
            m = re.match(r"\[评价\]\s+(\S+)\s+", issue.get("title", ""))
            if not m:
                continue
            app_id = m.group(1)
            reviews = []
            cpage = 1
            while True:
                comments = api(f"/repos/{REPO}/issues/{issue['number']}/comments?per_page=100&page={cpage}")
                if not comments:
                    break
                for c in comments:
                    r = parse_review(c)
                    if r:
                        reviews.append(r)
                cpage += 1
            apps[app_id] = {
                "issueNumber": issue["number"],
                "issueUrl": issue["html_url"],
                "reviews": reviews,
            }
        page += 1
    out = {
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "github-issues",
        "apps": apps,
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    total = sum(len(v["reviews"]) for v in apps.values())
    print(f"reviews: {total} across {len(apps)} apps -> {OUT}")


if __name__ == "__main__":
    main()
