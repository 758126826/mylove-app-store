#!/usr/bin/env python3
"""开放源采集器共用工具：HTTP、分类映射、条目写出。"""
import json, os, re, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
UA = {"User-Agent": "mylove-app-store-collector (daily catalog sync)"}


def fetch_json(url, timeout=120):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def write_items(name, items):
    from datetime import datetime, timezone
    os.makedirs(DATA, exist_ok=True)
    out = os.path.join(DATA, name)
    json.dump({"generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "count": len(items), "items": items},
              open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"{name}: {len(items)} items")
    return out


# 关键词 -> 本站分类（按顺序匹配，先具体后宽泛）
KEYWORD_RULES = [
    ("shizuku", r"shizuku"),
    ("userscript", r"userscript|tampermonkey|violentmonkey|油猴|用户脚本"),
    ("font", r"\bfont\b|typeface|字体|nerd font"),
    ("iconpack", r"icon pack|icon theme|icons library|图标包|图标库"),
    ("selfhost", r"self-hosted|selfhosted|自托管|家庭服务器"),
    ("smarthome", r"home assistant|smart home|智能家居|zigbee|zwave"),
    ("rom", r"custom rom|lineageos|第三方rom|刷机包"),
    ("recovery", r"twrp|custom recovery|orangefox"),
    ("awesome", r"awesome list|awesome-|教程合集|学习资源"),
    ("dataset", r"dataset|数据集|corpus|语料"),
    ("bot", r"telegram bot|discord bot|chatbot framework|机器人框架"),
    ("cli", r"command.?line|cli tool|命令行"),
    ("config", r"dotfiles|boilerplate|starter template|项目模板"),
    ("adblock", r"ad.?block|adblocker|去广告"),
    ("ai", r"\b(ai|llm|gpt|chatbot|machine learning|neural|ollama|stable diffusion|image generation)\b|人工智能|大模型"),
    ("chat", r"messaging|chat|messenger|messaging|telegram|whatsapp|signal|discord|matrix|irc|email|mail client|社交|聊天"),
    ("editing", r"video editor|video editing|剪辑|screen recorder|录屏|obs studio|kdenlive|shotcut"),
    ("video", r"local media player|video player|media player|movie|streaming|youtube|播放器|影音|kodi|mpv|vlc"),
    ("music", r"music|audio player|podcast|spotify|音乐|音频|daw|synthesizer"),
    ("photo", r"photo|image editor|paint|drawing|graphics|摄影|图片|gimp|krita|inkscape|blender|3d model"),
    ("office", r"office|word processor|spreadsheet|presentation|pdf|办公|libreoffice|onlyoffice"),
    ("notes", r"note|markdown|knowledge|wiki|笔记|obsidian|joplin|logseq"),
    ("browser", r"browser|浏览器|firefox|chromium|brave"),
    ("download", r"download|cast|torrent|下载|yt-dlp|aria2|transmission|qbittorrent"),
    ("backup", r"backup|sync|备份|同步|restic|syncthing|rclone"),
    ("remote", r"remote controller|remote desktop|远程|vnc|rdp|rustdesk|anydesk|teamviewer"),
    ("vm", r"virtual machine|虚拟机|docker|container|kubernetes|podman|qemu|virtualbox"),
    ("security", r"text encryption|password|encrypt|vpn|privacy|security|密码|加密|安全|keepass|bitwarden|authenticator|2fa|totp"),
    ("network", r"proxy|network|代理|clash|shadowsocks|wireguard|dns|ftp|sftp|ssh client"),
    ("database", r"database|数据库|sqlite|postgres|mysql|redis|mongodb"),
    ("dev", r"code editor|ide|developer|programming|git|开发|编程|vscode|terminal|compiler|debugger|api client"),
    ("games", r"board game|puzzle game|game helper|game|游戏|emulator|模拟器|steam|minecraft"),
    ("reading", r"ebook|reader|rss|news|阅读|电子书|calibre|新闻"),
    ("education", r"education|learn|学习|教育|anki|flashcard|dictionary|词典|翻译|translate"),
    ("health", r"health manager|health|fitness|健康|运动|workout|meditation"),
    ("theme", r"launcher|wallpaper|keyboard & ime|theme|launcher|wallpaper|美化|主题|壁纸|icon pack"),
    ("files", r"file manager|file explorer|文件管理|archive|zip|压缩|7-zip|peazip"),
    ("automation", r"automation|自动化|macro|workflow|脚本"),
    ("system", r"system|系统|monitor|cleaner|清理|driver|驱动|disk|磁盘|hardware|硬件"),
    ("life", r"finance manager|wallet|timer|schedule|task|calendar & agenda|weather|天气|map|地图|finance|理财|calendar|日历|clock|时钟|calculator|计算器|todo|待办"),
    ("life", r"religion|prayer|battery|stock|market|currency|recipe|habit|inventory|dice|forum|clipboard|push|location|gps|converter|unit|finance|shopping|travel|food|股票|汇率|食谱|习惯|库存|骰子|剪贴板|定位|转换"),
    ("music", r"text to speech|tts|ambient sound|audiobook|lyrics|噪音|有声书|歌词|朗读"),
    ("system", r"app manager|device|utility|utilities|tool|工具|管理器|优化|uninstaller|installer|registry|boot|usb|bluetooth|wifi|screen|display|font|字体"),
    ("dev", r"programming|library|sdk|framework|cli|command|python|java|rust|golang|node|php|ruby|perl|lua|shell|powershell|vim|emacs|editor|编辑器|代码"),
    ("office", r"document|text editor|writer|spreadsheet|presentation|calendar|mail|email|文档|表格|演示"),
    ("photo", r"image|photo|picture|icon|screenshot|截图|壁纸|绘图|paint|draw|design|设计"),
    ("video", r"video|media|player|stream|tv|movie|视频|播放|直播"),
    ("chat", r"social|community|forum|message|chat|社交|社区|论坛"),
    ("security", r"antivirus|firewall|auth|login|privacy|加密|杀毒|防火墙"),
    ("network", r"internet|web|server|client|network|网络|服务器|客户端"),
    ("education", r"science|math|language|study|book|科学|数学|语言|学习"),
    ("health", r"medical|medication|fitness|sport|health|医疗|药物|健身"),
    ("files", r"file|folder|storage|cloud|drive|文件|存储|云盘"),
    ("games", r"game|play|chess|card|puzzle|游戏|棋|牌"),
    ("life", r"home|house|family|life|生活|家庭|家居"),
]


def keyword_category(text, default="other"):
    t = (text or "").lower()
    for cat, pat in KEYWORD_RULES:
        if re.search(pat, t):
            return cat
    return default


def norm_name(name):
    n = re.sub(r"[^a-z0-9\u4e00-\u9fff]", "", (name or "").lower())
    for suf in ("app", "desktop", "client", "forwindows", "formac", "forlinux", "android"):
        if n.endswith(suf) and len(n) > len(suf) + 2:
            n = n[: -len(suf)]
    return n


def base_item(**kw):
    item = {
        "id": "", "name": "", "fullName": "", "author": "", "avatar": "",
        "source": "", "category": "other", "platforms": [], "zh": "", "en": "",
        "stars": 0, "forks": 0, "license": "", "openSource": True,
        "version": "", "updatedAt": "", "homepage": "", "repoUrl": "",
        "downloadUrl": "", "install": {}, "topics": [], "history": [],
    }
    item.update(kw)
    return item
