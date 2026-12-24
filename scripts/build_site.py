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
try:
    _dl = json.loads((ROOT / "data/direct-links.json").read_text()).get("links") or {}
    DIRECT = {}
    for _v in _dl.values():
        DIRECT[_v.get("package")] = _v; DIRECT[_v.get("name")] = _v
except Exception:
    DIRECT = {}
THEME_SCRIPT = '<script>/* 主题：默认跟随系统（白天洁白/夜里深色），手动选择才固定 */\ntry{var _m=localStorage.getItem("mlas-theme-mode");\nvar _t=(_m==="light"||_m==="dark")?_m:(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light");\ndocument.documentElement.dataset.theme=_t;}catch(e){}</script>'

SKIP_DIRS = {".git", "_site", "__pycache__", "scripts", "tests", "docs"}
SKIP_FILES = {"data/fdroid.json", "data/flathub.json", "data/homebrew.json",
              "data/scoop.json", "data/winget.json", "data/winget-index.json",
              "data/github.json", "data/discovery.json", "data/store-seeds.json",
              "data/blocklist.json", "data/catalog-full.json", "data/seeds.json",
              "data/apple.json", "feed.xml"}  # 中间数据不进 Pages 产物；feed 构建时重写


def btn_ico(grad, path):
    """按键图标：与 My Love 模块一致的饱和渐变圆角方块+白色线性图标。"""
    return (f'<span class="btn-ico" style="background:linear-gradient(145deg,{grad})" aria-hidden="true">'
            f'<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.9" '
            f'stroke-linecap="round" stroke-linejoin="round">{path}</svg></span>')
ICO_DL = btn_ico("#f9a8c9,#e75480 60%,#c2185b", '<path d="M12 4v11m0 0 4-4m-4 4-4-4"/><path d="M4 19h16"/>')
ICO_CODE = btn_ico("#a5b4fc,#6366f1 60%,#4338ca", '<path d="m8 7-5 5 5 5M16 7l5 5-5 5"/>')
ICO_DOC = btn_ico("#7dd3fc,#1e88e5 60%,#1565c0", '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/>')

DIRECT_ALIAS = {"优酷视频": "优酷", "滴滴": "滴滴出行"}
def direct_for(it):
    """APK 直链只给安卓条目；iOS 条目走 App Store。名称带后缀的按主段/别名匹配。"""
    plats = it.get("platforms") or []
    if plats == ["ios"]:
        return None
    d = DIRECT.get(it.get("fullName")) or DIRECT.get(it.get("name"))
    if d:
        return d
    base = re.split(r"[-–—·]", str(it.get("name") or ""))[0].strip()
    return DIRECT.get(base) or DIRECT.get(DIRECT_ALIAS.get(base))


def esc(s):
    return html.escape(str(s or ""), quote=True)


def clean(s):
    # 先反转义（修双重转义 What&#x27;s），再去标签；保留下划线与 URL 原文，不抹成空格
    s = html.unescape(html.unescape(str(s or "")))
    s = re.sub(r"<!--[\s\S]*?-->", " ", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", s)
    s = re.sub(r"\[([^\]]*)\]\((https?://[^)\s]+)\)", r"\1 \2", s)
    s = re.sub(r"(?m)^\s{0,3}#{1,6}\s*", "", s)
    s = re.sub(r"[*`~|]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def truncate(s, n=220):
    """按句/词边界截断，不切断单词与 URL。"""
    if len(s) <= n:
        return s
    cut = s[:n]
    for sep in ("。", "！", "？", ". ", "! ", "? ", "；", "; ", "，", ", ", " "):
        i = cut.rfind(sep)
        if i > n * 0.5:
            return cut[:i + len(sep)].strip() + "…"
    return cut.rstrip() + "…"


PLACEHOLDER_VERSIONS = {"持续更新", "以商店为准", "以官方为准", "以官网为准",
    "以官方仓库为准", "nightly", "continuous", "tip", "ota", "latest",
    "beta", "preview", "nightly-builds", "continuous-build",
    "prerelease-alpha", "dash-sample-apps"}


def normalize(it, build_day):
    """字段规范：占位文字不进 version；priceModel/versionNote/addedAt/verifiedAt 显式化。"""
    it = dict(it)
    v = (it.get("version") or "").strip()
    if v and (v in PLACEHOLDER_VERSIONS or v.lower() in PLACEHOLDER_VERSIONS
              or not re.search(r"\d", v)):
        it["versionNote"] = v
        it["version"] = ""
    elif v:
        it.setdefault("versionNote", "")
    price = it.get("price") or ""
    it["priceModel"] = ("free" if (it.get("openSource") or re.search(r"免费|Free", price))
                        else "paid" if price else "unknown")
    it.setdefault("addedAt", build_day)
    sc = it.get("securityCheck") or {}
    it["verifiedAt"] = sc.get("date") or ""
    for src in it.get("sources") or []:
        sv = (src.get("version") or "").strip()
        if sv and (sv in PLACEHOLDER_VERSIONS or not re.search(r"\d", sv)):
            src["version"] = ""
    return it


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


def feat_line(it):
    """功能特点：真实功能列表优先，其次从中文介绍后半句提炼，不编造。"""
    feats = list(it.get("features") or [])[:3]
    if not feats and it.get("zh"):
        parts = [x.strip() for x in re.split(r"[，,；;]", it["zh"].rstrip("。")) if x.strip()]
        if len(parts) > 1:
            feats = [x for x in parts[1:4] if len(x) <= 24]
    if not feats and it.get("audience"):
        feats = ["适合：" + it["audience"]]
    return feats


def usage_html(it):
    """使用方法：按类型/平台/来源的真实通用安装流程；专属操作只用已有
    功能/适合人群资料，没有如实标注并给官方说明入口，不编造。"""
    plats = it.get("platforms") or []
    d = direct_for(it)
    steps = []
    if it.get("discontinued"):
        steps.append("该商店已停运，本站仅作历史归档，不提供下载，也没有使用方法。")
    elif it.get("type") == "module":
        steps.append("点下载键下模块压缩包（不要解压）。")
        mgr = " / ".join(it.get("managers") or []) or "Magisk / KernelSU / APatch"
        steps.append(f"打开{mgr}管理器，进「模块」页选「从本地安装」选这个压缩包。")
        steps.append("刷入后重启手机，再按模块自己的说明开启功能；刷前先备份，确认与机型和系统版本兼容。")
    elif str(it.get("category") or "").startswith("kernel-"):
        steps.append("只适用于本板块标注的机型，型号不对千万别刷，会变砖。")
        steps.append("先备份原厂 boot 和 init_boot，再按仓库发布页的说明刷入；具体步骤以仓库说明为准。")
    elif it.get("type") == "jailbreak":
        steps.append("先核对支持的 iOS 版本和设备，不在范围内不要试。")
        steps.append("从官方来源下载工具，按官方说明操作；先完整备份，越狱有变砖、丢数据和失去保修的风险。")
    elif it.get("type") == "vscode-extension":
        steps.append("在 VS Code 左侧扩展市场搜索这个名字点安装；或下载 .vsix 文件后在扩展页选「从 VSIX 安装」。")
    elif it.get("type") == "obsidian-plugin":
        steps.append("在 Obsidian 设置的「第三方插件」里浏览社区插件，搜索这个名字安装并启用。")
    elif "ios" in plats and "android" not in plats:
        steps.append("点下载键跳到苹果官方商店获取（iOS 系统限制，不能直接下安装包）。")
        steps.append("装好打开，按应用内提示登录或开始使用。")
    elif it.get("storeEntry"):
        if d:
            steps.append(f"点「直接下载」下安装包（来源：{d.get('source') or '直接下载'}"
                         + ("，第三方直链，安装前核对签名" if d.get("sourceType") == "thirdparty" else "") + "）。")
        else:
            steps.append("去官方商店安装（该应用官网未公开直链，核实不到就不给假链接）。")
        steps.append("下载完点安装包安装；系统拦「未知来源」时，只给浏览器或文件管理器开这一次安装权限。")
        steps.append("装好打开，按应用内提示登录或开始使用。")
    elif "android" in plats:
        steps.append("下安卓安装包（.apk）安装，商店内详情「版本」页有全部文件可选。")
        steps.append("下载完点安装包安装；系统拦「未知来源」时，只给浏览器或文件管理器开这一次安装权限。")
        steps.append("装好打开，按应用内提示开始使用。")
    elif it.get("install"):
        steps.append("可以用安装命令一键安装（见商店内详情「安装方式」），也可以下对应系统的安装包手动装。")
        steps.append("装好后从开始菜单/启动台打开使用；命令行工具在终端里敲命令运行，命令见官方说明。")
    else:
        steps.append("按你的系统选对应安装包下载（商店内详情「版本」页有按平台分组的全部文件）。")
        steps.append("安装包双击安装，压缩包解压后运行里面的程序；装好打开即可使用。")
    feats = list(it.get("features") or [])
    use = ""
    if feats:
        use = "主要功能：" + "；".join(feats) + "。"
    if it.get("audience"):
        use += f"适合：{it['audience']}。"
    official = it.get("homepage") or it.get("repoUrl")
    if not feats and not it.get("audience"):
        note = ("该软件暂无详细操作说明（来源未提供，不编造），功能见上方介绍"
                + (f'，详细教程见<a href="{esc(official)}" target="_blank" rel="noopener">官方说明</a>' if official else "")
                + "。")
    else:
        note = (f'安装步骤为该平台通用流程，软件专属操作以<a href="{esc(official)}" target="_blank" rel="noopener">官方说明</a>为准。'
                if official else "")
    lis = "".join(f"<li>{esc(x)}</li>" for x in steps)
    return (f'<div class="usage"><h4>使用方法</h4><ol>{lis}</ol>'
            + (f"<p>{esc(use)}</p>" if use else "")
            + (f'<p class="usage-note">{note}</p>' if note else "") + "</div>")


def card_html(it, cats):
    cat = cats.get(it.get("category"), {})
    badges = []
    if cat:
        badges.append(f'<span class="tag">{esc(cat.get("zh"))}</span>')
    badges.append(f'<span class="tag plat">{esc(it.get("source"))}</span>')
    badges.append('<span class="tag plat">精选</span>')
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
    {("<p class=\"card-feat\"><b>功能特点：</b>" + esc(" · ".join(feat_line(it))) + "</p>") if feat_line(it) else ""}
    {rate}
    <div class="badges">{''.join(badges)}</div>
    <div class="meta">{meta}</div>
    <div class="card-actions"><a class="btn" href="{esc((direct_for(it) or {}).get("url") or it.get("downloadUrl") or it.get("repoUrl") or "#")}" target="_blank" rel="noopener">{ICO_DL}{"直接下载" if direct_for(it) else "去官方商店" if it.get("storeEntry") else "下载"}</a></div>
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
        note = truncate(clean(rel.get("notes")), 220)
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
    if sc.get("sha256"):
        sec.append(f'文件 SHA-256：<code class="cert">{esc(sc["sha256"])}</code>（核实于 {esc(sc.get("date"))}）')
    if sc.get("date") or sc.get("result"):
        sec.append(f'安全检测 {esc(sc.get("date"))} · {esc(sc.get("result"))}')
    if (it.get("downloadUrl") or "").startswith("http://"):
        sec.append('⚠ 下载页为明文 HTTP（无加密），传输途中可能被篡改；下载后务必核对 SHA-256 一致再安装。HTTPS 需域名与证书，已列路线图。')
    elif not asset and not sc.get("sha256"):
        sec.append('来源未提供校验值，本站未取得可核实的 SHA-256。')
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
{THEME_SCRIPT}
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc[:150])}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc[:150])}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="My Love 软件商店">
<meta property="og:locale" content="zh_CN">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#ffffff">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#17181c">
<meta name="twitter:card" content="summary_large_image">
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
{usage_html(it)}
{f'<p class="rate-line">{rating_line}</p>' if rating_line else '<p class="rate-line">☆ 暂无评价</p>'}
<p>版本 {esc(it.get("version") or it.get("versionNote") or "以来源为准")} · 更新 {esc(it.get("updatedAt") or "—")} · 来源 {esc(it.get("source"))}{" · 价格 " + esc(it["price"]) if it.get("price") else ""}{" · 开源" if it.get("openSource") else ""}</p>
{f'<div class="shots">{shots}</div>' if shots else ""}
<p><a class="btn" href="{esc((direct_for(it) or {}).get("url") or it.get("downloadUrl") or it.get("repoUrl") or "#")}" target="_blank" rel="noopener">{ICO_DL}{"直接下载" if direct_for(it) else "去官方商店下载（直链未核实到）" if it.get("storeEntry") else "官方下载"}</a>
{(lambda _d: f'<p>下载来源：{esc(_d.get("source") or "直接下载")}' + (f' · 版本 {esc(_d["versionName"])}' if _d.get('versionName') else '') + ('。第三方直链非开发者官网，包名已核对一致，安装前请核对签名。</p>' if _d.get('sourceType')=='thirdparty' else '。</p>'))(direct_for(it) or {}) if direct_for(it) else ''}
{f'<a class="btn ghost" href="{esc(it["repoUrl"])}" target="_blank" rel="noopener">{ICO_CODE}源码仓库</a>' if it.get("repoUrl") else ""}
<a class="btn ghost" href="../../#app/{quote(it["id"], safe="")}">{ICO_DOC}在商店打开（评价/版本历史）</a></p>
<h2>安全信息</h2>
<div class="pin-mini">{"<br>".join(sec)}</div>
{("<h2>最近版本</h2>" + "".join(vers)) if vers else ""}
{f"<h2>相似软件</h2><ul>{sim}</ul>" if sim else ""}
<p><a target="_blank" rel="noopener" href="https://github.com/758126826/mylove-app-store/issues/new?template=report.yml&title={quote("[报告] " + name)}">报告错误/举报</a> ·
<a target="_blank" rel="noopener" href="https://github.com/758126826/mylove-app-store/issues/new?template=claim.yml&title={quote("[认领] " + name)}">作者认领</a></p>
</main>
<footer><p>本站只做目录与说明，不托管安装包；下载优先开发者官网直链，官网未公开的用标注来源的第三方商店直链（包名已核对），核实不到的给官方商店链接。</p></footer>
</body>
</html>
'''



def sync_own(items):
    """自家条目版本构建时从 GitHub releases 同步（模块/内核），网络失败保留目录旧值。"""
    import urllib.request
    targets = {"758126826-mylove-adblock": "758126826/mylove-adblock",
               "758126826-sm918b-susfs-kernel": "758126826/SM918B-SUSFS-Kernel"}
    for it in items:
        repo = targets.get(it["id"])
        if not repo:
            continue
        try:
            req = urllib.request.Request(
                f"https://api.github.com/repos/{repo}/releases/latest",
                headers={"Accept": "application/vnd.github+json",
                         "User-Agent": "mylove-app-store-build"})
            tok = os.environ.get("GITHUB_TOKEN")
            if tok:
                req.add_header("Authorization", "Bearer " + tok)
            with urllib.request.urlopen(req, timeout=20) as r:
                rel = json.loads(r.read())
            tag = rel.get("tag_name") or ""
            if not tag:
                continue
            it["version"] = tag
            it["versionNote"] = ""
            it["updatedAt"] = (rel.get("published_at") or "")[:10] or it.get("updatedAt")
            it["downloadUrl"] = rel.get("html_url") or it.get("downloadUrl")
            for src in it.get("sources") or []:
                src["version"] = tag
                src["updatedAt"] = it["updatedAt"]
                src["url"] = it["downloadUrl"]
            assets = [{"name": a["name"], "size": a.get("size") or 0,
                       "sha256": (a.get("digest") or "").removeprefix("sha256:"),
                       "url": a.get("browser_download_url") or ""}
                      for a in rel.get("assets") or []]
            hist = [h for h in (it.get("history") or []) if h.get("version") != tag]
            it["history"] = [{"version": tag, "date": it["updatedAt"],
                              "notes": rel.get("body") or "", "assets": assets}] + hist
            print(f"sync_own: {repo} -> {tag}")
        except Exception as e:
            print(f"sync_own: {repo} 同步失败，保留旧值 {it.get('version')}（{e}）")


PLATS = ["android", "windows", "macos", "linux", "root", "extension",
         "ios", "jailbreak", "games", "kernel"]


def write_search_index(build_day):
    """全量精简索引（数组编码+字典）：搜索传输约 1MB gzip，详情再按分类取分片。"""
    full = json.loads((ROOT / "data/catalog-full.json").read_text())["items"]
    full = [normalize(i, build_day) for i in full]
    cats = sorted({i["category"] for i in full})
    srcs = sorted({s["source"] for i in full for s in (i.get("sources") or [{"source": i["source"]}])})
    rows = []
    for i in full:
        pm = 0
        for pl in i.get("platforms") or []:
            if pl in PLATS:
                pm |= 1 << PLATS.index(pl)
        sm = 0
        for s in i.get("sources") or [{"source": i["source"]}]:
            sm |= 1 << srcs.index(s["source"])
        rows.append([i["id"], i["name"], i.get("author") or "",
                     (i.get("zh") or i.get("en") or "")[:60],
                     cats.index(i["category"]), pm, srcs.index(i["source"]),
                     i.get("downloadUrl") or i.get("repoUrl") or "",
                     i.get("version") or "", i.get("versionNote") or "",
                     i.get("updatedAt") or "", i.get("stars") or 0,
                     1 if i.get("openSource") else 0, i.get("price") or "",
                     i.get("addedAt") or "", sm])
    out = {"generatedAt": build_day, "cats": cats, "srcs": srcs,
           "plats": PLATS, "rows": rows}
    (OUT / "data/search-index.json").write_text(json.dumps(
        out, ensure_ascii=False, separators=(",", ":")))
    # 分片同步规范化（详情 hydrate 用）
    import collections as _c
    shards = _c.defaultdict(list)
    for i in full:
        shards[i["category"]].append(i)
    sd = OUT / "data/shards"
    if sd.exists():
        shutil.rmtree(sd)
    sd.mkdir(parents=True)
    for cat, lst in shards.items():
        (sd / (cat + ".json")).write_text(json.dumps(
            {"count": len(lst), "items": lst}, ensure_ascii=False,
            separators=(",", ":")))
    print(f"search-index: {len(rows)} 条")


def write_feed(items, build_day):
    import xml.sax.saxutils as xu
    from email.utils import format_datetime
    from datetime import datetime, timezone
    recent = sorted([i for i in items if i.get("updatedAt")],
                    key=lambda i: i["updatedAt"], reverse=True)[:50]
    rss = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<rss version="2.0"><channel><title>My Love 软件商店更新</title>',
           f'<link>{BASE}</link>',
           '<description>精选软件最新版本更新</description>']
    for it in recent:
        ver = it.get("version") or ""
        title = it["name"] + (f" {ver}" if ver and ver.lower() not in it["name"].lower() else "")
        try:
            dt = datetime.fromisoformat(it["updatedAt"][:10]).replace(tzinfo=timezone.utc)
            pub = format_datetime(dt)
        except Exception:
            pub = format_datetime(datetime.now(timezone.utc))
        rss.append("<item><title>%s</title><link>%sapps/%s/</link>"
                   "<description>%s</description><pubDate>%s</pubDate></item>" % (
                       xu.escape(title), BASE, quote(it["id"], safe=""),
                       xu.escape(it.get("zh") or it.get("en") or ""), pub))
    rss.append("</channel></rss>")
    (OUT / "feed.xml").write_text("\n".join(rss))


def static_page(title, body, css_href, depth=1):
    pre = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
{THEME_SCRIPT}
<head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} - My Love 软件商店</title>
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{pre}assets/icons/favicon.ico">
<link rel="stylesheet" href="{pre}{css_href}"></head>
<body><nav aria-label="面包屑"><a href="{pre}">My Love 软件商店</a> / {esc(title)}</nav>
<main><h1>{esc(title)}</h1>{body}</main>
<footer><p>本站只做目录与说明，不托管安装包；下载优先开发者官网直链，官网未公开的用标注来源的第三方商店直链（包名已核对），核实不到的给官方商店链接。</p></footer>
</body></html>"""


def write_static_pages(items, build_day, css_href):
    (OUT / "404.html").write_text(static_page("页面不存在", """
<p>你要找的页面不存在，可能已下架或链接写错了。</p>
<form action="./" method="get" role="search"><label>搜索软件
<input type="search" name="q" placeholder="输入软件名"></label>
<button class="btn" type="submit" style="flex:none;padding:10px 26px">搜索</button></form>
<p><a href="./">回商店首页</a> · <a href="help/">帮助</a></p>""", css_href, depth=0))
    pages = {
      "help": ("帮助", """
<h2>怎么下载安装</h2><p>点软件卡片进详情，推荐下载按钮按你的设备选好安装包；有官网直链的点「直接下载」即下安装包，官网未公开直链的跳官方商店；iOS为苹果系统限制只能走App Store。安卓安装未知来源应用需在系统设置里允许该来源，装完可关回。</p>
<h2>Root 模块怎么刷</h2><p>先备份 boot 与数据，确认模块与机型、系统、管理器的兼容；在 Magisk/KernelSU/APatch 管理器里从存储选择模块 zip 刷入并重启。变砖救急：进 Recovery 或用原厂 boot 镜像恢复，模块目录删除对应模块文件夹。</p>
<h2>Shizuku 怎么初始化</h2><p>安装 Shizuku 后用无线调试或电脑 ADB 启动服务，重启手机后需重新启动；只给信任的应用授权。</p>
<h2>核对 SHA-256</h2><p>详情安全信息里有校验值时，下载后比对一致再安装。Windows 用 PowerShell 的 Get-FileHash，macOS/Linux 用 shasum -a 256，安卓可用文件管理器类工具计算。明文 HTTP 下载页务必核对。</p>
<h2>Windows winget</h2><p>详情页有安装命令的，复制到终端执行即可；装机清单可批量导出命令脚本。</p>
<h2>iOS 外区应用</h2><p>苹果条目跳官方 App Store，中国区没有的应用需外区账号，本站不提供 IPA。</p>"""),
      "privacy": ("隐私说明", """
<p>本站是静态目录，不设账号、不收集个人信息、无第三方统计与广告脚本。</p>
<p>收藏、关注、收集篮、搜索与下载记录只保存在你本机浏览器（localStorage），不上传。</p>
<p>评价、举报、上传软件、作者认领走 GitHub Issues：提交内容与 GitHub 账号公开可见，提交前请勿填写手机号、身份证等隐私。</p>
<p>软件图标部分热链 GitHub 头像与苹果官方图床，浏览器会向其请求图片；其余资源本站同源。</p>
<p>离线缓存（Service Worker）只缓存本站页面与数据，可在浏览器设置里清除。</p>"""),
      "sources": ("数据来源", """
<p>开放源全量同步：F-Droid、Flathub、Homebrew、Scoop、Winget 官方索引、GitHub 公开仓库与自动发现。</p>
<p>苹果应用用官方 iTunes Search API 与官方评论 RSS；华为、三星、小米、应用宝、Google Play、Steam 等闭源商店只做精选条目并跳官方链接，不抓直链、不托管安装包、不复制长说明与截图。</p>
<p>中文说明为本站自写或来源中文；外部评分与评论标注出处；拿不到的数据如实标“以来源为准/来源未提供”，不编造。</p>
<p>病毒/木马/窃取个人资料/盗号钓鱼/破解盗版/外挂作弊一律不收；含追踪广告的如实标注；静态检测不承诺绝对安全。权利人下架与纠错走仓库 Issue。</p>
<p>复检口径：精选条目每日轮换复检一批（远端包头核对大小与哈希），覆盖率随轮换推进，详情页标注最近复检时间。</p>"""),
      "faq": ("常见问题", """
<h2>精选和全部有什么区别？</h2><p>精选是人工核实、中文说明的条目，首页默认；全部是开放源全量目录，搜索默认搜全部。</p>
<h2>严选、官方仓库、已验签名是什么意思？</h2><p>严选=精选层+官方仓库+近2年更新+中文说明+检测通过或验证等级高。官方仓库=下载直达作者官方仓库。已验签名=检测时提取到安装包签名证书指纹，可与作者公布值核对。</p>
<h2>为什么有些软件没有版本号？</h2><p>闭源商店或持续发布项目不提供固定版本号，如实标“以商店为准/持续更新”，不编造。</p>
<h2>评价为什么要 GitHub 登录？</h2><p>评价与点赞全在 Git 里，好评差评各置顶点赞最高一条，超过自动替换；免登录评价需后端防刷与审核，已列路线图。</p>
<h2>对比、收集篮、关注怎么用？</h2><p>卡片上点对比选 2-3 款并排比；收集篮跨搜索暂存并导出清单；关注后出新版在商店内标记。</p>
<h2>上传的软件怎么审核？</h2><p>自动检测病毒、敏感权限与追踪；公开源码且检测通过自动同意，闭源或敏感权限多转人工，查出病毒窃取自动拒绝并反馈作者。</p>"""),
    }
    for slug, (title, body) in pages.items():
        d = OUT / slug; d.mkdir(exist_ok=True)
        (d / "index.html").write_text(static_page(title, body, css_href))
    recent = sorted([i for i in items if i.get("updatedAt")],
                    key=lambda i: i["updatedAt"], reverse=True)[:50]
    lis = "".join(f'<li>{esc(i["updatedAt"])} <a href="../apps/{quote(i["id"], safe="")}/">'
                  f'{esc(i["name"])}</a> {esc(i.get("version") or i.get("versionNote") or "")}</li>'
                  for i in recent)
    d = OUT / "changelog"; d.mkdir(exist_ok=True)
    (d / "index.html").write_text(static_page("更新日志",
        f"<p>精选软件最近更新（构建于 {build_day}，每日自动同步）。商店功能变更见 "
        f'<a href="https://github.com/758126826/mylove-app-store/commits/main" target="_blank" rel="noopener">仓库提交记录</a>。</p>'
        f"<ul>{lis}</ul>", css_href))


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
    for name in ["app.js", "reviews.js", "qrcode.min.js", "styles.css", "icon-styles.js"]:
        data = (ROOT / "assets" / name).read_bytes()
        h = hashlib.sha256(data).hexdigest()[:8]
        stem, ext = name.rsplit(".", 1)
        new = f"assets/{stem}.{h}.{ext}"
        (OUT / new).write_bytes(data)
        (OUT / "assets" / name).unlink(missing_ok=True)
        hashed[name] = new

    catalog = json.loads((ROOT / "data/catalog.json").read_text())
    build_day = date.today().isoformat()
    items = [normalize(i, build_day) for i in catalog["items"]]
    for i in items:  # 头像本地化优先，缺失保留远程（页面首字母 fallback）
        local = ROOT / "assets/appicons" / (i["id"] + ".webp")
        if local.exists():
            i["avatar"] = "assets/appicons/" + i["id"] + ".webp"
    sync_own(items)  # 自家模块版本从 GitHub releases 自动同步，失败保留旧值
    catalog["items"] = items
    (OUT / "data/catalog.json").write_text(json.dumps(
        catalog, ensure_ascii=False, separators=(",", ":")))
    write_search_index(build_day)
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
    urls = [(BASE, build_day)]
    for it in items:
        similar = [x for x in sorted(by_cat.get(it.get("category"), []),
                   key=lambda x: -score(x, date.today())) if x["id"] != it["id"]][:5]
        d = OUT / "apps" / it["id"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(
            detail_html(it, cats, reviews, recheck, hashed["styles.css"], similar))
        urls.append((BASE + "apps/" + quote(it["id"], safe="") + "/", build_day))
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, lm in urls:
        sm.append(f"<url><loc>{esc(u)}</loc>" +
                  (f"<lastmod>{esc(lm[:10])}</lastmod>" if lm else "") + "</url>")
    sm.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(sm))
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
    write_feed(items, build_day)
    write_static_pages(items, build_day, hashed["styles.css"])
    size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
    print(f"build_site: 精选详情页 {len(items)}，sitemap {len(urls)} 条，"
          f"_site {size/1048576:.1f}MB，用时 {time.time()-t0:.1f}s，哈希资源 {hashed}")


if __name__ == "__main__":
    main()
