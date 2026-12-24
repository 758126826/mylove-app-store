#!/usr/bin/env python3
"""上传软件自动检测：静态扫描为主，绝不执行用户程序。
判定：公开源码+全过 -> approve；闭源/敏感权限/追踪 -> manual；病毒/窃取/破解 -> reject。
输出 verdict.json + report.md（工作流据此回帖/入种子/关闭）。"""
import hashlib, json, os, re, subprocess, sys, urllib.parse, urllib.request, zipfile

BAD = ("stealer","keylogger","spyware","stalkerware","ransomware","trojan","phishing",
       "keygen","aimbot","wallhack","credential stealer","password stealer","盗号","窃取密码","游戏外挂")
TRACKERS = {"umeng":"友盟统计","jpush":"极光推送","getui":"个推","bugly":"腾讯Bugly",
            "firebase analytics":"Firebase统计","appsflyer":"AppsFlyer","adjust":"Adjust",
            "facebook sdk":"Facebook SDK","gdt":"腾讯广告","pangle":"穿山甲广告","sigmob":"Sigmob广告"}
SENSITIVE = {"READ_CONTACTS":"读通讯录","READ_SMS":"读短信","SEND_SMS":"发短信",
  "ACCESS_FINE_LOCATION":"精确定位","RECORD_AUDIO":"录音","READ_CALL_LOG":"通话记录",
  "READ_PHONE_STATE":"设备标识","CAMERA":"相机","READ_EXTERNAL_STORAGE":"读存储",
  "QUERY_ALL_PACKAGES":"枚举已装应用","REQUEST_INSTALL_PACKAGES":"安装其他应用"}
DOMAIN_BAD = ("bit.ly","tinyurl.com","pan.baidu.com","lanzou","123pan")
MAX_ASSET = 200*1024*1024
CAT = {"软件应用":"life","游戏":"game-indie","命令行工具":"cli","自托管服务":"selfhost",
 "AI模型与提示词":"ai-model","字体":"font","图标包":"iconpack","主题壁纸":"theme","用户脚本":"userscript",
 "插件扩展":"plugin","机器人Bot":"bot","脚本工具":"script","配置模板":"config","教程合集":"awesome",
 "ROM固件":"rom","Recovery恢复":"recovery","开发库框架":"library","数据集":"dataset","智能家居":"smarthome",
 "Root模块":"root","iOS越狱":"jb-tool","手机内核":"system","Shizuku专区":"shizuku","其他":"other"}
PLAT = {"安卓":["android"],"Windows":["windows"],"macOS":["macos"],"Linux":["linux"],
 "iOS":["ios"],"Root模块":["android","root"],"浏览器扩展":["extension"],
 "多平台":["windows","macos","linux","android"]}

def parse_body(body):
    fields, cur = {}, None
    for line in body.splitlines():
        m = re.match(r"^### (.+)$", line)
        if m: cur = m.group(1).strip(); fields[cur] = ""
        elif cur and line.strip() and line.strip() != "_No response_":
            fields[cur] = (fields[cur] + " " + line.strip()).strip()
    return fields

def gh(path):
    tok = os.environ.get("GITHUB_TOKEN","")
    req = urllib.request.Request("https://api.github.com"+path, headers={
        "Accept":"application/vnd.github+json","User-Agent":"mylove-upload-check",
        **({"Authorization":"Bearer "+tok} if tok else {})})
    try:
        with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)
    except Exception: return None

def main():
    body = os.environ.get("ISSUE_BODY","")
    author = os.environ.get("ISSUE_AUTHOR","")
    f = parse_body(body)
    name = f.get("软件名","").strip(); link = f.get("仓库或下载链接","").strip()
    desc = f.get("一句话说明有什么用","").strip()
    cat_zh = f.get("类型板块","其他").strip(); plat_zh = f.get("平台","多平台").strip()
    open_src = "公开源码" in f.get("是否开源","")
    report, risks, rejects = [], [], []
    # 频率限制
    if author:
        q = gh(f"/search/issues?q=repo:758126826/mylove-app-store+label:upload+author:{author}+created:>=" +
               __import__("datetime").datetime.utcnow().strftime("%Y-%m-%d"))
        if q and q.get("total_count",0) > 3: rejects.append("同账号今日提交超过 3 次，频率限制")
    if any(d in link for d in DOMAIN_BAD): rejects.append("链接域名在黑名单（短链/网盘）")
    text_all = (name+" "+desc+" "+link).lower()
    if any(w in text_all for w in BAD): rejects.append("命中病毒/窃取/破解黑名单关键词")
    m = re.match(r"https://github\.com/([\w.-]+/[\w.-]+)", link)
    repo = m.group(1).removesuffix(".git") if m else ""
    meta = gh(f"/repos/{repo}") if repo else None
    asset_url, sha, clam, perms, trackers, hosts, apk = "", "", "未扫描（无资产）", [], [], [], {}
    claimed_pkg = ""
    for k, v in f.items():
        if k.startswith("包名"): claimed_pkg = v.strip()
    if repo:
        if not meta: rejects.append("GitHub 仓库不存在或非公开")
        else:
            report.append(f"仓库核验：{repo} ★{meta.get('stargazers_count',0)}，"
                          f"许可证 {(meta.get('license') or {}).get('spdx_id') or '无'}，"
                          f"最近推送 {(meta.get('pushed_at') or '')[:10]}，归档={meta.get('archived')}")
            if meta.get("archived"): risks.append("仓库已归档停更")
            if not (meta.get("description") or desc): risks.append("仓库无说明文档")
            seeds = json.load(open("data/seeds.json",encoding="utf-8"))
            if any(s["repo"].lower()==repo.lower() for s in seeds): rejects.append("已收录，重复提交")
            rels = gh(f"/repos/{repo}/releases?per_page=3") or []
            for rel in rels:
                for a in rel.get("assets",[]):
                    if a.get("size",0) <= MAX_ASSET and not re.search(r"(sha256|checksum|\.sig$)",a["name"],re.I):
                        asset_url = a["browser_download_url"]; break
                if asset_url: break
    elif link.startswith("https://"):
        asset_url = link; risks.append("非 GitHub 仓库链接，无法核验源码")
    else:
        rejects.append("链接无效（需 https 官方链接）")
    # 下载资产静态扫描（不执行）
    if asset_url and not rejects:
        try:
            req = urllib.request.Request(asset_url, headers={"User-Agent":"mylove-upload-check"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read(MAX_ASSET+1)
            if len(data) > MAX_ASSET: risks.append("资产超过 200MB 上限，未完整扫描")
            sha = hashlib.sha256(data).hexdigest()
            report.append(f"资产 SHA256：{sha}（{len(data)} 字节）")
            open("/tmp/asset.bin","wb").write(data)
            blob = data.lower()
            if subprocess.run(["which","clamscan"],capture_output=True).returncode==0:
                p = subprocess.run(["clamscan","--no-summary","/tmp/asset.bin"],capture_output=True,text=True,timeout=600)
                clam = "ClamAV 未检出病毒" if p.returncode==0 else f"ClamAV 检出：{p.stdout.strip()[:200]}"
                if p.returncode not in (0,): rejects.append(clam)
            else:
                clam = "ClamAV 不可用，未扫描"; risks.append("ClamAV 未能扫描，转人工确认")
            report.append("病毒扫描："+clam)
            # VirusTotal 按 SHA256 查已有报告（可插拔：Secrets 有 VT_API_KEY 才启用）
            vt_key = os.environ.get("VT_API_KEY","")
            if vt_key and sha:
                try:
                    req = urllib.request.Request(f"https://www.virustotal.com/api/v3/files/{sha}",
                        headers={"x-apikey": vt_key})
                    with urllib.request.urlopen(req, timeout=30) as r: vt = json.load(r)
                    st = vt["data"]["attributes"]["last_analysis_stats"]
                    det = st.get("malicious",0)+st.get("suspicious",0)
                    tot = sum(st.values())
                    report.append(f"VirusTotal：{det}/{tot} 引擎检出")
                    if det >= 3: rejects.append(f"VirusTotal {det}/{tot} 引擎检出恶意")
                    elif det: risks.append(f"VirusTotal {det}/{tot} 引擎检出，需人工确认")
                except Exception as e:
                    report.append(f"VirusTotal：无已有报告或查询失败（{e}）")
            else:
                report.append("VirusTotal：未接入（仓库 Secrets 未配置 VT_API_KEY），未查")
            # Google Safe Browsing 链接检查（可插拔）
            sb_key = os.environ.get("SAFE_BROWSING_KEY","")
            if sb_key:
                try:
                    payload = json.dumps({"client":{"clientId":"mylove-store","clientVersion":"1"},
                      "threatInfo":{"threatTypes":["MALWARE","SOCIAL_ENGINEERING","UNWANTED_SOFTWARE"],
                      "platformTypes":["ANY_PLATFORM"],"threatEntryTypes":["URL"],
                      "threatEntries":[{"url":asset_url},{"url":link}]}}).encode()
                    req = urllib.request.Request(
                      f"https://safebrowsing.googleapis.com/v4/threatMatches:find?key={sb_key}",
                      data=payload, headers={"Content-Type":"application/json"})
                    with urllib.request.urlopen(req, timeout=30) as r: sb = json.load(r)
                    if sb.get("matches"): rejects.append("Google Safe Browsing 命中恶意链接")
                    else: report.append("Google Safe Browsing：链接未命中")
                except Exception as e: report.append(f"Safe Browsing 查询失败：{e}")
            else:
                report.append("Google Safe Browsing：未接入（未配置 SAFE_BROWSING_KEY），未查")
            # YARA/内置特征扫描（静态字符串特征，不执行）
            sigs = [b"mimikatz",b"cobalt strike",b"meterpreter",b"keylogger",b"stealer",
                    b"ransom note",b"encrypt your files",b"reverse shell",b"bind shell"]
            hits = [s.decode() for s in sigs if s in blob]
            if hits: rejects.append("特征扫描命中："+"、".join(hits))
            else: report.append("特征扫描（内置 YARA 风格规则）：未命中")
            if asset_url.lower().endswith(".apk") or data[:2]==b"PK":
                try:
                    z = zipfile.ZipFile("/tmp/asset.bin")
                    names = " ".join(z.namelist()).lower()
                    trackers = [v for k,v in TRACKERS.items() if k.replace(" ","") in names.replace("/","").replace("_","") or k in blob.decode("utf-8","ignore")]
                    # 包名与签名验真（静态解析 AndroidManifest + 签名块）
                    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
                    from apk_info import apk_info
                    apk = apk_info("/tmp/asset.bin")
                    if apk.get("package"):
                        perms = [v for k,v in SENSITIVE.items()
                                 if any(p.endswith(k) for p in apk.get("permissions",[]))]
                        report.append("APK 验真：包名 %s，versionName %s，versionCode %s，minSdk %s，targetSdk %s，ABI %s" % (
                            apk["package"], apk.get("versionName") or "?", apk.get("versionCode"),
                            apk.get("minSdk"), apk.get("targetSdk"),
                            "/".join(apk.get("abi") or []) or "通用（无原生库）"))
                        if apk.get("certSha256"):
                            report.append("签名证书 SHA256：" + "，".join(apk["certSha256"]))
                        else:
                            risks.append("未能提取签名证书指纹，转人工确认")
                        if claimed_pkg and claimed_pkg != apk["package"]:
                            risks.append(f"包名与宣称不符：宣称 {claimed_pkg}，包内实测 {apk['package']}，转人工确认")
                    elif "AndroidManifest.xml" in z.namelist():
                        risks.append("APK 清单解析失败，无法验真包名，转人工确认")
                except Exception as e:
                    risks.append(f"APK 验真失败：{e}")
            hosts = sorted(set(re.findall(rb"https?://([a-z0-9.-]+\.[a-z]{2,})", blob)))[:10]
            hosts = [h.decode() for h in hosts]
            if perms: risks.append("敏感权限："+"、".join(perms))
            if trackers: risks.append("疑似追踪/广告 SDK："+"、".join(trackers))
            if hosts: report.append("资产内域名（抽样）："+", ".join(hosts))
        except Exception as e:
            risks.append(f"资产下载/扫描失败：{e}")
    if not open_src: risks.append("闭源软件，无法核验源码")
    if rejects: verdict = "reject"
    elif open_src and repo and meta and not risks: verdict = "approve"
    else: verdict = "manual"
    result = {"verdict":verdict,"name":name,"repo":repo,"link":link,"desc":desc,
      "category":CAT.get(cat_zh,"other"),"platforms":PLAT.get(plat_zh,["android"]),
      "sha256":sha,"clamav":clam,"permissions":perms,"trackers":trackers,"apk":apk,
      "risks":risks,"rejects":rejects,"report":report}
    json.dump(result, open("verdict.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
    vlabel = {"approve":"自动同意收录","manual":"待人工确认","reject":"自动拒绝"}[verdict]
    md = [f"## 自动检测报告：{name or repo}","",f"**判定：{vlabel}**",""]
    md += ["- "+x for x in report]
    if risks: md += ["","**风险提示**"]+["- "+x for x in risks]
    if rejects: md += ["","**拒绝原因**"]+["- "+x for x in rejects]
    author = os.environ.get("ISSUE_AUTHOR","")
    if author: md.insert(2, f"@{author} 检测完成，请看下面结果。")
    if verdict != "approve":
        md += ["","**怎么改**：处理上面风险/拒绝项（去掉敏感权限与追踪 SDK、公开源码、换官方链接、更新说明文档），改好后在本 Issue 回复「重新检测」自动复检；不服判定可回复申诉理由，人工复核可推翻并记录。"]
        if repo:
            body = urllib.parse.quote(f"您好，您的软件 {name} 在 My Love 软件商店自动检测中发现以下问题：\n" +
                "\n".join("- "+x for x in risks+rejects) + "\n希望能修复，谢谢。")
            md += [f"[生成转交作者仓库的 Issue 文案](https://github.com/{repo}/issues/new?title=" +
                   urllib.parse.quote("[安全检测反馈] "+name) + f"&body={body})"]
    md += ["","静态扫描为主，未执行用户程序；检测通过不承诺绝对安全。"]
    open("report.md","w",encoding="utf-8").write("\n".join(md))
    print(json.dumps(result,ensure_ascii=False))

if __name__ == "__main__":
    main()
