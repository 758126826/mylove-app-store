#!/usr/bin/env python3
"""Winget 精选采集器：按官方索引的最新版本号，从 microsoft/winget-pkgs
官方仓库 raw 地址取精选热门包的 locale 清单说明（含 zh-CN 优先）。
全量包目录见 collect_winget_index.py。用法: python3 scripts/collect_winget.py
（先跑 collect_winget_index.py 生成版本对照）"""
import concurrent.futures, json, os, re, sys, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import write_items, base_item, keyword_category

# 精选热门 Windows 软件 PackageIdentifier（逐个核实存在性，不存在的跳过并报告）
PACKAGE_IDS = """7zip.7zip Adobe.Acrobat.Reader.64-bit Adobe.CreativeCloud Anki.Anki
AnyDeskSoftwareGmbH.AnyDesk Audacity.Audacity Brave.Brave Calibre.calibre
Canonical.Ubuntu Discord.Discord Docker.DockerDesktop Duplicati.Duplicati
EpicGames.EpicGamesLauncher File-New-Project.EarTrumpet GIMP.GIMP Git.Git
GitHub.GitHubDesktop Google.Chrome Google.GoogleDrive HandBrake.HandBrake
Inkscape.Inkscape JetBrains.IntelliJIDEA.Community KeePassXCTeam.KeePassXC
KDE.Kdenlive Krita.Krita LibreOffice.LibreOffice Logseq.Logseq Mozilla.Firefox
Mozilla.Thunderbird Nextcloud.NextcloudDesktop Notepad++.Notepad++ Obsidian.Obsidian
OBSProject.OBSStudio Ollama.Ollama OpenVPNTechnologies.OpenVPN Opera.Opera
PDFgear.PDFgear PeaZip.PeaZip Piriform.CCleaner PuTTY.PuTTY Python.Python.3.12
qBittorrent.qBittorrent RARLab.WinRAR Rufus.Rufus RustDesk.RustDesk ShareX.ShareX
Signal.Signal Spotify.Spotify Steam.Steam SublimeHQ.SublimeText Telegram.TelegramDesktop
Tencent.WeChat Tencent.QQ Tencent.TencentMeeting TheDocumentFoundation.LibreOffice
TortoiseGit.TortoiseGit Transmission.Transmission Valve.Steam VideoLAN.VLC
Vivaldi.Vivaldi voidtools.Everything WhatsApp.WhatsApp WinMerge.WinMerge
WinSCP.WinSCP WiresharkFoundation.Wireshark Zoom.Zoom Microsoft.VisualStudioCode
Microsoft.PowerToys Microsoft.WindowsTerminal Microsoft.Office Microsoft.OneDrive
Microsoft.Teams Microsoft.Edge Microsoft.DotNet.SDK.8 Microsoft.AzureCLI
Microsoft.SQLServerManagementStudio Microsoft.PowerShell Notion.Notion
Bitwarden.Bitwarden 1Password.1Password Proton.ProtonVPN MullvadVPN.MullvadVPN
WireGuard.WireGuard Tailscale.Tailscale Syncthing.Syncthing Joplin.Joplin
Zotero.Zotero BlenderFoundation.Blender Autodesk.Fusion360 SketchUp.SketchUp2024
Audacity.Audacity Shotcut.Shotcut LosslessCut.LosslessCut yt-dlp.yt-dlp
aria2.aria2 FFmpeg.FFmpeg ImageMagick.ImageMagick Pandoc.Pandoc NodeJS.NodeJS
GoLang.Go Rustlang.Rustup Oracle.JavaRuntimeEnvironment EclipseAdoptium.Temurin.21.JDK
JetBrains.PyCharm.Community JetBrains.WebStorm JetBrains.GoLand Postman.Postman
Insomnia.Insomnia DBeaver.DBeaver.Community HeidiSQL.HeidiSQL DBBrowserForSQLite.DBBrowserForSQLite
MongoDB.Compass.Full RedisInsight.RedisInsight Bruno.Bruno Hoppscotch.Hoppscotch
Typora.Typora MarkText.MarkText Zettlr.Zettlr ONLYOFFICE.DesktopEditors
Foxit.FoxitReader SumatraPDF.SumatraPDF PDFsam.PDFsam BasicMiKTeX.MiKTeX
Anaconda.Anaconda3 Miniconda.Miniconda3 RProject.R RStudio.RStudio.OpenSource
QGIS.QGIS OSGeo.QGIS FreeCAD.FreeCAD KiCad.KiCad ArduinoSA.IDE.stable
Prusa3D.PrusaSlicer UltiMaker.Cura OBSProject.OBSStudio Streamlabs.Streamlabs
Elgato.StreamDeck Logitech.OptionsPlus Razer.Synapse3 Corsair.iCUE.5
Nvidia.GeForceExperience AMD.RyzenMaster Intel.IntelDriverAndSupportAssistant
CPUID.CPU-Z TechPowerUp.GPU-Z CrystalDewWorld.CrystalDiskInfo
CrystalDewWorld.CrystalDiskMark REALiX.HWiNFO Piriform.Speccy
Glarysoft.GlaryUtilities IObit.AdvancedSystemCare Malwarebytes.Malwarebytes
Bitdefender.Bitdefender Kaspersky.Kaspersky NordVPN.NordVPN ExpressVPN.ExpressVPN
Surfshark.Surfshark HotspotShield.HotspotShield Windscribe.Windscribe
Proton.ProtonMail Proton.ProtonDrive MEGA.MEGAsync pCloud.pCloudDrive
Dropbox.Dropbox Box.Box Icedrive.Icedrive Tresorit.Tresorit
Everything.Everything Listary.Listary Flow-Launcher.Flow-Launcher
Microsoft.Sysinternals.ProcessExplorer Microsoft.Sysinternals.Autoruns
GeekUninstaller.GeekUninstaller RevoUninstaller.RevoUninstaller
BulkCrapUninstaller.BulkCrapUninstaller NanaZip.NanaZip Bandisoft.Bandizip
IrfanSkiljan.IrfanView XnSoft.XnViewMP FastStone.FastStoneImageViewer
ShareX.ShareX Greenshot.Greenshot Lightshot.Lightshot Snagit.Snagit
ScreenToGif.ScreenToGif LICEcap.LICEcap HandBrake.HandBrake MKVToolNix.MKVToolNix
MediaInfo.MediaInfo.GUI foobar2000.foobar2000 MusicBee.MusicBee AIMP.AIMP
Spotify.Spotify TIDAL.TIDAL Deezer.Deezer Apple.iTunes Apple.AppleMusic
Plex.PlexMediaServer Jellyfin.Jellyfin.Server Emby.EmbyServer Kodi.Kodi
Stremio.Stremio PotPlayer.PotPlayer MPC-HC.MPC-HC SMPlayer.SMPlayer
""".split()


def pkg_path(pkg_id):
    parts = pkg_id.split(".")
    return "/".join(["manifests", parts[0][0].lower()] + parts)


def parse_yaml(path):
    """极简 YAML 顶层键值解析（只取清单需要的字段）。"""
    out, key = {}, None
    for line in open(path, encoding="utf-8", errors="ignore"):
        m = re.match(r"^([A-Za-z]+):\s*(.*)$", line)
        if m:
            key = m.group(1)
            out[key] = m.group(2).strip().strip("'\"")
        elif key == "Tags" and line.strip().startswith("- "):
            out.setdefault("_tags", []).append(line.strip()[2:].strip())
    return out


def version_key(v):
    return [int(x) if x.isdigit() else x for x in re.split(r"[.\-+]", v)]


def main():
    ids = sorted(set(PACKAGE_IDS))
    index_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "winget-index.json")
    versions = {}
    if os.path.exists(index_file):
        for it in json.load(open(index_file, encoding="utf-8")).get("items", []):
            versions[it["fullName"].lower()] = it.get("version", "")
    def fetch_one(pkg_id):
        version = versions.get(pkg_id.lower(), "")
        if not version:
            return pkg_id, version, {}
        for loc in ("zh-CN", "en-US"):
            url = (f"https://raw.githubusercontent.com/microsoft/winget-pkgs/master/"
                   f"{pkg_path(pkg_id)}/{version}/{pkg_id}.locale.{loc}.yaml")
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "mylove-app-store"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    text = r.read().decode("utf-8", "ignore")
                meta = {}
                key = None
                for line in text.splitlines():
                    m = re.match(r"^([A-Za-z]+):\s*(.*)$", line)
                    if m:
                        key = m.group(1)
                        meta[key] = m.group(2).strip().strip("'\"")
                    elif key == "Tags" and line.strip().startswith("- "):
                        meta.setdefault("_tags", []).append(line.strip()[2:].strip())
                meta["_loc"] = loc
                return pkg_id, version, meta
            except Exception:
                continue
        return pkg_id, version, {}

    items, missing = [], []
    with concurrent.futures.ThreadPoolExecutor(10) as ex:
        results = list(ex.map(fetch_one, ids))
    for pkg_id, version, meta in results:
        if not meta:
            missing.append(pkg_id)
            continue
        name = meta.get("PackageName") or pkg_id.split(".")[-1]
        desc = meta.get("ShortDescription") or meta.get("Description") or ""
        tags = meta.get("_tags") or []
        items.append(base_item(
            id="winget-" + pkg_id.lower(), name=name, fullName=pkg_id,
            author=meta.get("Publisher") or "", avatar="", source="Winget",
            category=keyword_category(name + " " + desc + " " + " ".join(tags)),
            platforms=["windows"],
            zh=desc if meta.get("_loc") == "zh-CN" else "",
            en=desc if meta.get("_loc") != "zh-CN" else "",
            license=meta.get("License") or "", openSource=False,
            version=version, updatedAt="",
            homepage=meta.get("PublisherUrl") or meta.get("PackageUrl") or "",
            repoUrl=f"https://github.com/microsoft/winget-pkgs/tree/master/{pkg_path(pkg_id)}",
            downloadUrl=meta.get("PackageUrl") or meta.get("PublisherUrl") or "",
            install={"winget": pkg_id}, topics=tags[:8], history=[]))
    print(f"winget curated ids={len(ids)} kept={len(items)} missing={missing}")
    write_items("winget.json", items)


if __name__ == "__main__":
    main()
