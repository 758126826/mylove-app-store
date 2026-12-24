#!/usr/bin/env python3
"""构建期预渲染：把站点输出到 _site/（不进仓库，避免每日大提交）。

- 首屏精选卡片真实 HTML 注入 index（JS 加载后接管交互，内容一致不闪烁）
- 精选条目静态详情页 apps/<id>/（唯一 title/meta/JSON-LD/面包屑）
  全量 28k 不全生成（体积与构建时间），精选全生成；全量条目仍可站内搜索打开
- sitemap.xml + robots.txt
- 静态资源内容哈希文件名 + 关键 CSS 内联 + JS defer（index 已写 defer）
评分口径（Young 定）：本站与外部并列标注来源，不合并总分；
JSON-LD aggregateRating 只用页面同口径真实数据（外部评分+人数，或本站评价），不虚增。
"""
import hashlib, html, json, math, os, re, shutil, sys, time
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
BASE = "https://758126826.github.io/mylove-app-store/"
SKIP_DIRS = {".git", "_site", "__pycache__", "scripts", "tests", "docs"}
SKIP_FILES = {"data/fdroid.json", "data/flathub.json", "data/homebrew.json",
              "data/scoop.json", "data/winget.json", "data/winget-index.json",
              "data/github.json"}


def esc(s):
    return html.escape(str(s or ""), quote=True)


def clean(s):
    s = re.sub(r"<!--[\s\S]*?-->", " ", str(s or ""))
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", s)
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    return re.sub(r"\s+", " ", re.sub(r"[#>*`_~|]+", " ", s)).strip()


def score(it, now):
    s = math.log10((it.get("stars") or 0) + 10) * 10
    try:
        from datetime import date
        upd = date.fromisoformat((it.get("updatedAt") or "")[:10])
        if (now - upd).days < 180:
            s += 5
    except Exception:
        pass
    return s + 3  # 精选层


def card_html(it, cats):
    cat = cats.get(it.get("category"), {})
    badges = []
    if cat:
        badges.append(f'<span class="tag">{esc(cat.get("zh"))}</span>')
    badges.append(f'<span class="tag plat">{esc(it.get("source"))}</span>')
    if it.get("officialMaintained"):
        badges.append('<span class="tag trust">✓ 官方维护</span>')
    elif it.get("verify") == "official" or it.get("pinned"):
        badges.append('<span class="tag trust">✓ 官方仓库</span>')
    elif it.get("verify") == "author":
        badges.append('<span class="tag trust">✓ 已验证作者</span>')
    avatar = (f'<img class="avatar" src="{esc(it["avatar"])}" alt="" loading="lazy">'
              if it.get("avatar") else '<span class="avatar initial"></span>')
    rate = (f'<div class="rate-line"><span class="st">★ {float(it["rating"]):.1f}</span>'
            f'<span>{esc(it.get("source"))}评分</span></div>') if it.get("rating") else \
        '<div class="rate-line"><span class="no-rate">☆ 暂无评价</span></div>'
    meta = " ".join(f"<span>{esc(x)}</span>" for x in
                    [f'★ {it["stars"]}' if it.get("stars") else "",
                     it.get("version"), it.get("updatedAt"), it.get("price")] if x)
    return f'''<article class="card" data-id="{esc(it["id"])}">
    <div class="card-head">{avatar}
      <div class="tt"><h3><a href="apps/{quote(it["id"], safe="")}/">{esc(it["name"])}</a></h3>
      <p class="author">{esc(it.get("author"))}</p></div>
    </div>
    <p class="desc">{esc(it.get("zh") or it.get("en"))}</p>
    {rate}
    <div class="badges">{''.join(badges)}</div>
    <div class="meta">{meta}</div>
    <div class="card-actions"><a class="btn" href="{esc(it.get("downloadUrl") or it.get("repoUrl") or "#")}" target="_blank" rel="noopener">{"去官方商店" if it.get("storeEntry") else "下载"}</a></div>
  </article>'''


def detail_html(it, cats, reviews, recheck, css_href, similar):
    cat = cats.get(it.get("category"), {})
    name, desc = it["name"], (it.get("zh") or it.get("en") or "")
    title = f"{name} - My Love 软件商店"
    url = BASE + "apps/" + quote(it["id"], safe="") + "/"
    # JSON-LD 评分：与页面同口径。外部评分须有真实人数；否则用本站评价真实条数；都没有则省略
    ld = {
        "@context": "https://schema.org", "@type": "SoftwareApplication",
        "name": name, "description": desc[:300], "url": url,
        "applicationCategory": cat.get("zh") or it.get("category"),
        "operatingSystem": ", ".join(it.get("platforms") or []),
    }
    if it.get("version"):
        ld["softwareVersion"] = it["version"]
    if it.get("updatedAt"):
        ld["dateModified"] = it["updatedAt"]
    if it.get("author"):
        ld["author"] = {"@type": "Person", "name": it["author"]}
    if it.get("openSource") or re.search(r"免费|Free", it.get("price") or ""):
        ld["offers"] = {"@type": "Offer", "price": "0", "priceCurrency": "CNY"}
    site = [r for r in (reviews.get(it["id"], {}).get("reviews") or []) if r.get("stars")]
    if it.get("rating") and it.get("ratingCount"):
        ld["aggregateRating"] = {"@type": "AggregateRating",
            "ratingValue": round(float(it["rating"]), 1),
            "ratingCount": int(it["ratingCount"])}
    elif site:
        ld["aggregateRating"] = {"@type": "AggregateRating",
            "ratingValue": round(sum(r["stars"] for r in site) / len(site), 1),
            "ratingCount": len(site)}
    # 最近 3 版摘要
    vers = []
    for rel in (it.get("history") or [])[:3]:
        note = clean(rel.get("notes"))[:220]
        vers.append(f'<div class="rel"><div class="rel-head"><b>{esc(rel.get("version"))}</b>'
                    f'<time>{esc(rel.get("date"))}</time></div>'
                    + (f'<p class="change"><b>本版变化：</b>{esc(note)}</p>' if note else "")
                    + "</div>")
    # 安全信息汇总
    sec = [f'来源：{esc(" / ".join(s.get("source","") for s in (it.get("sources") or [{"source": it.get("source")}])))}（官方来源下载，本站不托管安装包）']
    if it.get("verify") == "official" or it.get("pinned"):
        sec.append("✓ 官方仓库")
    elif it.get("verify") == "author":
        sec.append("✓ 已验证作者")
    if it.get("officialMaintained"):
        sec.append("✓ 官方维护（作者已认领）")
    asset = next((a for a in ((it.get("history") or [{}])[0].get("assets") or [])
                  if a.get("sha256")), None)
    if asset:
        sec.append(f'安装包 SHA-256（{esc(asset.get("name"))}）：<code class="cert">{esc(asset["sha256"])}</code>')
    sc = it.get("securityCheck") or {}
    apk = sc.get("apk") or {}
    if apk.get("certSha256"):
        sec.append(f'签名证书 SHA256：<code class="cert">{esc(apk["certSha256"][0])}</code>')
    if sc.get("date") or sc.get("result"):
        sec.append(f'安全检测 {esc(sc.get("date"))} · {esc(sc.get("result"))}')
    rc = recheck.get(it["id"])
    if rc:
        sec.append(f'最近复检：{esc(rc.get("checkedAt"))} · '
                   + ("远端包核对一致" if rc.get("status") == "ok" else esc(rc.get("status"))))
    sec.append("静态检测与来源核验不承诺绝对安全。")
    rating_line = ""
    if site:
        rating_line += f'本站 ★ {sum(r["stars"] for r in site)/len(site):.1f} · {len(site)}条评价　'
    if it.get("rating"):
        rating_line += (f'{esc(it.get("source"))} ★ {float(it["rating"]):.1f}'
                        + (f' · {int(it["ratingCount"])} 人评分' if it.get("ratingCount") else "")
                        + "（外部商店评分）")
    sim = "".join(f'<li><a href="../{quote(x["id"], safe="")}/">{esc(x["name"])}</a>'
                  f' — {esc(x.get("zh") or x.get("en"))}</li>' for x in similar)
    shots = "".join(f'<img src="{esc(u)}" alt="" loading="lazy">'
                    for u in (it.get("screenshots") or []))
    return f'''<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc[:150])}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc[:150])}">
<meta property="og:type" content="website">
<link rel="icon" href="../../assets/icons/favicon.ico" sizes="16x16 32x32 48x48">
<link rel="apple-touch-icon" sizes="180x180" href="../../assets/icons/icon-180.png">
<meta property="og:image" content="{BASE}assets/icons/og-image.png">
<link rel="stylesheet" href="../../{css_href}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<nav aria-label="面包屑"><a href="../../">My Love 软件商店</a> / {esc(cat.get("zh") or "")} / {esc(name)}</nav>
<main>
<h1>{esc(name)}</h1>
<p class="author">{esc(it.get("author"))} · {esc(" / ".join(it.get("platforms") or []))}</p>
<p class="d-purpose">{esc(desc)}</p>
{f'<p class="rate-line">{rating_line}</p>' if rating_line else '<p class="rate-line">☆ 暂无评价</p>'}
<p>版本 {esc(it.get("version") or "以来源为准")} · 更新 {esc(it.get("updatedAt") or "—")} · 来源 {esc(it.get("source"))}{" · 价格 " + esc(it["price"]) if it.get("price") else ""}{" · 开源" if it.get("openSource") else ""}</p>
{f'<div class="shots">{shots}</div>' if shots else ""}
<p><a class="btn" href="{esc(it.get("downloadUrl") or it.get("repoUrl") or "#")}" target="_blank" rel="noopener">{"去官方商店下载" if it.get("storeEntry") else "官方下载"}</a>
{f'<a class="btn ghost" href="{esc(it["repoUrl"])}" target="_blank" rel="noopener">源码仓库</a>' if it.get("repoUrl") else ""}
<a class="btn ghost" href="../../#app/{quote(it["id"], safe="")}">在商店打开（评价/版本历史）</a></p>
<h2>安全信息</h2>
<div class="pin-mini">{"<br>".join(sec)}</div>
{("<h2>最近版本</h2>" + "".join(vers)) if vers else ""}
{f"<h2>相似软件</h2><ul>{sim}</ul>" if sim else ""}
<p><a target="_blank" rel="noopener" href="https://github.com/758126826/mylove-app-store/issues/new?template=report.yml&title={quote("[报告] " + name)}">报告错误/举报</a> ·
<a target="_blank" rel="noopener" href="https://github.com/758126826/mylove-app-store/issues/new?template=claim.yml&title={quote("[认领] " + name)}">作者认领</a></p>
</main>
<footer><p>本站只做目录与说明，安装包来自原作者或官方商店；闭源商店只给官方链接，不抓直链不托管。</p></footer>
</body>
</html>
'''


def main():
    from datetime import date
    t0 = time.time()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for src in ROOT.rglob("*"):
        rel = src.relative_to(ROOT).as_posix()
        if any(part in SKIP_DIRS for part in src.relative_to(ROOT).parts):
            continue
        if src.is_dir() or rel in SKIP_FILES:
            continue
        dst = OUT / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

    # 哈希资源
    hashed = {}
    for name in ["app.js", "reviews.js", "qrcode.min.js", "styles.css"]:
        data = (ROOT / "assets" / name).read_bytes()
        h = hashlib.sha256(data).hexdigest()[:8]
        stem, ext = name.rsplit(".", 1)
        new = f"assets/{stem}.{h}.{ext}"
        (OUT / new).write_bytes(data)
        (OUT / "assets" / name).unlink(missing_ok=True)
        hashed[name] = new

    catalog = json.loads((ROOT / "data/catalog.json").read_text())
    items = catalog["items"]
    cats = {c["id"]: c for c in json.loads((ROOT / "data/categories.json").read_text())}
    reviews = (json.loads((ROOT / "data/reviews.json").read_text()).get("apps") or {})
    recheck = {}
    try:
        rc = json.loads((ROOT / "data/recheck.json").read_text())
        for x in rc.get("results") or []:
            recheck[x["id"]] = {**x, "checkedAt": (rc.get("checkedAt") or "")[:10]}
    except Exception:
        pass

    # index 预渲染：首屏 48 张精选卡（综合排序，自家不置顶——与 JS 默认列表同序）
    index = (OUT / "index.html").read_text()
    top = sorted(items, key=lambda i: -score(i, date.today()))[:48]
    cards = "\n".join(card_html(i, cats) for i in top)
    index = re.sub(r"<!--PRERENDER_CARDS-->.*?<!--/PRERENDER_CARDS-->",
                   lambda m: cards, index, flags=re.S)
    gen = (catalog.get("generatedAt") or "")[:10]
    index = index.replace("正在加载目录…",
        f'精选 {catalog.get("curatedCount")} · 全部 {catalog.get("totalCount")} 个软件 · 更新于 {gen}')
    index = index.replace('<span class="result-count" id="resultCount"></span>',
        f'<span class="result-count" id="resultCount">共 {catalog.get("curatedCount")} 个</span>')
    # 关键 CSS 内联（首屏：变量/顶栏/搜索/平台/分类/卡片，styles.css 前 118 行）
    css_lines = (ROOT / "assets/styles.css").read_text().splitlines()
    critical = "\n".join(css_lines[:118])
    index = index.replace("<!--CRITICAL_CSS-->",
                          f"<style>/* critical css */\n{critical}\n</style>")
    for name, new in hashed.items():
        index = index.replace(f"assets/{name}", new)
    (OUT / "index.html").write_text(index)

    # sw.js 缓存清单同步哈希 + 版本号
    sw = (OUT / "sw.js").read_text()
    for name, new in hashed.items():
        sw = sw.replace(f"assets/{name}", new)
    sw = re.sub(r"mylove-store-v\d+", "mylove-store-" +
                hashlib.sha256(index.encode()).hexdigest()[:8], sw)
    (OUT / "sw.js").write_text(sw)

    # 精选静态详情页 + sitemap + robots
    by_cat = {}
    for i in items:
        by_cat.setdefault(i.get("category"), []).append(i)
    urls = [(BASE, gen)]
    for it in items:
        similar = [x for x in sorted(by_cat.get(it.get("category"), []),
                   key=lambda x: -score(x, date.today())) if x["id"] != it["id"]][:5]
        d = OUT / "apps" / it["id"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(
            detail_html(it, cats, reviews, recheck, hashed["styles.css"], similar))
        urls.append((BASE + "apps/" + quote(it["id"], safe="") + "/",
                     it.get("updatedAt") or gen))
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, lm in urls:
        sm.append(f"<url><loc>{esc(u)}</loc>" +
                  (f"<lastmod>{esc(lm[:10])}</lastmod>" if lm else "") + "</url>")
    sm.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(sm))
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
    size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
    print(f"build_site: 精选详情页 {len(items)}，sitemap {len(urls)} 条，"
          f"_site {size/1048576:.1f}MB，用时 {time.time()-t0:.1f}s，哈希资源 {hashed}")


if __name__ == "__main__":
    main()
