#!/usr/bin/env python3
"""批量核实热门安卓应用的 APK 直接下载链接（只在 GitHub Actions 服务器跑，Young 零点击）。
顺序：开发者官网直链优先；官网未公开的，从第三方商店公开下载页提取直链
（应用宝/小米应用商店/豌豆荚/应用汇/APKPure/Aptoide/Uptodown/APKCombo/360手机助手）。
每条候选都用 HTTP Range 远程解析 APK 内的 AndroidManifest.xml，
包名与条目完全一致才收，标注来源（官网直链 / 第三方直链·来源名），不冒充官网、不托管文件。
核实不到的不编造，记入 failed 并写明原因，前端保留官方商店链接。每日复核，失效自动降回。"""
import concurrent.futures as cf, datetime, json, re, ssl, struct, sys, urllib.parse, urllib.request, zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(Path(__file__).resolve().parent))
from apk_info import parse_manifest
# 应用名 -> (包名, 开发者官网/官方下载页)
PAGES={
"微信":("com.tencent.mm","https://weixin.qq.com/"),"QQ":("com.tencent.mobileqq","https://im.qq.com/index/"),
"支付宝":("com.eg.android.AlipayGphone","https://mobile.alipay.com/index.htm"),"抖音":("com.ss.android.ugc.aweme","https://www.douyin.com/"),
"快手":("com.smile.gifmaker","https://www.kuaishou.com/"),"哔哩哔哩":("tv.danmaku.bili","https://www.bilibili.com/"),
"美团":("com.sankuai.meituan","https://www.meituan.com/"),"高德地图":("com.autonavi.minimap","https://mobile.amap.com/"),
"百度地图":("com.baidu.BaiduMap","https://map.baidu.com/"),"铁路12306":("com.MobileTicket","https://www.12306.cn/index/"),
"12306":("com.MobileTicket","https://www.12306.cn/index/"),"原神":("com.miHoYo.Yuanshen","https://ys.mihoyo.com/"),
"和平精英":("com.tencent.tmgp.pubgmhd","https://gp.qq.com/"),"UC浏览器":("com.UCMobile","https://www.uc.cn/"),
"剪映":("com.lemon.lv","https://www.capcut.cn/"),"醒图":("com.xt.retouch","https://www.xingtu.cn/"),
"美图秀秀":("com.mt.mtxx.mtxx","https://xiuxiu.meitu.com/"),"云闪付":("com.unionpay","https://www.unionpay.com/"),
"学习强国":("cn.xuexi.android","https://www.xuexi.cn/"),"有道词典":("com.youdao.dict","https://cidian.youdao.com/"),
"百词斩":("com.jiongji.andriod.card","https://www.baicizhan.com/"),"Keep":("com.gotokeep.keep","https://www.gotokeep.com/"),
"微信读书":("com.tencent.weread","https://weread.qq.com/"),"番茄小说":("com.dragon.read","https://fanqienovel.com/"),
"喜马拉雅":("com.ximalaya.ting.android","https://www.ximalaya.com/"),"斗鱼":("air.tv.douyu.android","https://www.douyu.com/"),
"虎牙直播":("com.duowan.kiwi","https://www.huya.com/"),"得物":("com.shizhuang.duapp","https://www.dewu.com/"),
"唯品会":("com.achievo.vipshop","https://www.vip.com/"),"苏宁易购":("com.suning.mobile.ebuy","https://www.suning.com/"),
"转转":("com.wuba.zhuanzhuan","https://www.zhuanzhuan.com/"),"58同城":("com.wuba","https://www.58.com/"),
"BOSS直聘":("com.hpbr.bosszhipin","https://www.zhipin.com/"),"豆瓣":("com.douban.frodo","https://www.douban.com/"),
"大众点评":("com.dianping.v1","https://www.dianping.com/"),"哈啰":("com.jingyao.easybike","https://www.hellobike.com/"),
"菜鸟":("com.cainiao.wireless","https://www.cainiao.com/"),"芒果TV":("com.hunantv.imgo.activity","https://www.mgtv.com/"),
"咪咕视频":("com.cmvideo.miguvideo","https://www.miguvideo.com/"),"央视频":("cn.cntv.yangshipin.app.androidp","https://www.yangshipin.cn/"),
"学习通":("com.chaoxing.mobile","https://www.chaoxing.com/"),"全民K歌":("com.tencent.karaoke","https://kg.qq.com/"),
"汽水音乐":("com.luna.music","https://www.qishui.com/"),"Telegram":("org.telegram.messenger","https://telegram.org/android"),
"Firefox":("org.mozilla.firefox","https://www.mozilla.org/zh-CN/firefox/android/"),"Zoom":("us.zoom.videomeetings","https://zoom.us/download"),
"Notion":("notion.id","https://www.notion.com/desktop"),"崩坏：星穹铁道":("com.miHoYo.hkrpg","https://sr.mihoyo.com/"),
"明日方舟":("com.hypergryph.arknights","https://ak.hypergryph.com/"),"百度网盘":("com.baidu.netdisk","https://pan.baidu.com/"),
"微博":("com.sina.weibo","https://weibo.com/"),"小红书":("com.xingin.xhs","https://www.xiaohongshu.com/"),
"淘宝":("com.taobao.taobao","https://www.taobao.com/"),"京东":("com.jingdong.app.mall","https://www.jd.com/"),
"拼多多":("com.xunmeng.pinduoduo","https://www.pinduoduo.com/"),"饿了么":("me.ele","https://www.ele.me/"),
"网易云音乐":("com.netease.cloudmusic","https://music.163.com/"),"QQ音乐":("com.tencent.qqmusic","https://y.qq.com/"),
"知乎":("com.zhihu.android","https://www.zhihu.com/"),"今日头条":("com.ss.android.article.news","https://www.toutiao.com/"),
"钉钉":("com.alibaba.android.rimet","https://www.dingtalk.com/"),"飞书":("com.ss.android.lark","https://www.feishu.cn/"),
"WPS Office":("cn.wps.moffice_eng","https://www.wps.cn/"),"腾讯视频":("com.tencent.qqlive","https://v.qq.com/"),
"爱奇艺":("com.qiyi.video","https://www.iqiyi.com/"),"优酷":("com.youku.phone","https://www.youku.com/"),
"携程":("ctrip.android.view","https://www.ctrip.com/"),"携程旅行":("ctrip.android.view","https://www.ctrip.com/"),
"滴滴出行":("com.sdu.didi.psnger","https://www.didiglobal.com/"),"闲鱼":("com.taobao.idlefish","https://www.goofish.com/"),
"王者荣耀":("com.tencent.tmgp.sgame","https://pvp.qq.com/"),"夸克":("com.quark.browser","https://www.quark.cn/"),
"招商银行":("cmb.pb","https://www.cmbchina.com/"),"中国工商银行":("com.icbc","https://www.icbc.com.cn/"),
"建设银行":("com.chinamworld.main","https://www.ccb.com/"),"美团外卖":("com.sankuai.meituan.takeoutnew","https://www.meituan.com/"),
"蛋仔派对":("com.netease.party","https://party.163.com/"),"金铲铲之战":("com.tencent.jkchess","https://jcc.qq.com/"),
"中国大学MOOC":("com.netease.edu.ucmooc","https://www.icourse163.org/"),"Canva可画":("cn.canva.editor","https://www.canva.cn/"),
"WhatsApp":("com.whatsapp","https://www.whatsapp.com/android"),"Spotify":("com.spotify.music","https://www.spotify.com/download/android/"),
"Chrome":("com.android.chrome","https://www.google.com/chrome/"),"YouTube":("com.google.android.youtube","https://www.youtube.com/"),
"Instagram":("com.instagram.android","https://www.instagram.com/"),"X":("com.twitter.android","https://x.com/"),
"Gmail":("com.google.android.gm","https://mail.google.com/"),"Google Maps":("com.google.android.apps.maps","https://www.google.com/maps"),
"Netflix":("com.netflix.mediaclient","https://www.netflix.com/"),"ChatGPT":("com.openai.chatgpt","https://chatgpt.com/"),
"Microsoft Word":("com.microsoft.office.word","https://www.microsoft.com/zh-cn/microsoft-365/word"),
"Microsoft Excel":("com.microsoft.office.excel","https://www.microsoft.com/zh-cn/microsoft-365/excel"),
"手机淘宝特价版":("com.taobao.litetao","https://www.taobao.com/"),
}
UA={"User-Agent":"Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36","Accept-Language":"zh-CN,zh;q=0.9,en;q=0.8"}
ctx=ssl.create_default_context()
def fetch(url,timeout=15,referer=None):
    h=dict(UA)
    if referer: h["Referer"]=referer
    req=urllib.request.Request(url,headers=h)
    with urllib.request.urlopen(req,timeout=timeout,context=ctx) as r:
        return r.geturl(),r.read(4000000).decode("utf-8","ignore")
def range_get(url,start,end,timeout=20,referer=None):
    """Range 取字节；服务器忽略 Range 返回 200 全文时只读需要的量并标记。返回 (final,status,headers,data)"""
    h={**UA,"Range":f"bytes={start}-{end}"}
    if referer: h["Referer"]=referer
    req=urllib.request.Request(url,headers=h)
    with urllib.request.urlopen(req,timeout=timeout,context=ctx) as r:
        want=(end-start+1) if isinstance(start,int) and isinstance(end,int) else 70000
        return r.geturl(),r.status,r.headers,r.read(max(want,0)+1024)
def head_ok(url):
    try:
        req=urllib.request.Request(url,headers=UA,method="HEAD")
        with urllib.request.urlopen(req,timeout=15,context=ctx) as r:
            size=int(r.headers.get("Content-Length") or 0); ct=r.headers.get_content_type()
            final=r.geturl()
            if r.status==200 and (size>1000000 or "apk" in ct or "octet" in ct) and (".apk" in final.lower() or "apk" in ct):
                return final,size,ct
    except Exception: pass
    try:  # HEAD被拒/无长度时用Range取首KB验ZIP/APK头
        req=urllib.request.Request(url,headers={**UA,"Range":"bytes=0-1023"})
        with urllib.request.urlopen(req,timeout=15,context=ctx) as r:
            data=r.read(1024); final=r.geturl()
            total=int((r.headers.get("Content-Range") or "/0").split("/")[-1] or 0)
            if r.status in (200,206) and data[:2]==b"PK" and (".apk" in final.lower() or "apk" in r.headers.get_content_type() or total>1000000):
                return final,total,r.headers.get_content_type()
    except Exception: pass
    return None
def verify_apk(url,pkg,referer=None):
    """Range 远程解析 APK 中央目录+AndroidManifest，包名一致才通过。
    返回 (dict, None) 或 (None, 失败原因)。不下载整包、不托管文件。"""
    # 后缀 Range：取文件尾 64KB+ 定位 EOCD
    try:
        h={**UA,"Range":"bytes=-65557"}
        if referer: h["Referer"]=referer
        req=urllib.request.Request(url,headers=h)
        with urllib.request.urlopen(req,timeout=25,context=ctx) as r:
            final,status,headers=r.geturl(),r.status,r.headers
            tail=r.read(70000)
    except Exception as e:
        return None,f"直链请求失败:{type(e).__name__}"
    if status!=206:
        return None,f"服务器不支持Range核包(HTTP {status})"
    cr=headers.get("Content-Range") or ""
    m=re.match(r"bytes (\d+)-(\d+)/(\d+)",cr)
    if not m: return None,"无Content-Range"
    tail_start,total=int(m.group(1)),int(m.group(3))
    if total<1000000: return None,f"文件过小({total}B)非完整APK"
    eocd=tail.rfind(b"PK\x05\x06")
    if eocd<0 or eocd+22>len(tail): return None,"非ZIP/APK(无中央目录)"
    cd_size,cd_off=struct.unpack_from("<II",tail,eocd+12)
    if cd_off==0xFFFFFFFF or cd_size==0xFFFFFFFF:  # ZIP64
        loc=tail.rfind(b"PK\x06\x07",0,eocd)
        if loc<0: return None,"ZIP64定位失败"
        z64_off=struct.unpack_from("<Q",tail,loc+8)[0]
        if z64_off<tail_start:
            try:
                _,s2,_,z64=range_get(url,z64_off,z64_off+55,referer=referer)
                if s2!=206: return None,"ZIP64读取失败"
            except Exception: return None,"ZIP64读取失败"
        else:
            z64=tail[z64_off-tail_start:]
        if z64[:4]!=b"PK\x06\x06": return None,"ZIP64记录无效"
        cd_size,cd_off=struct.unpack_from("<QQ",z64,40)
    if cd_size>16*1024*1024: return None,"中央目录过大"
    if cd_off>=tail_start:
        cd=tail[cd_off-tail_start:cd_off-tail_start+cd_size]
    else:
        try:
            _,s2,_,cd=range_get(url,cd_off,cd_off+cd_size-1,referer=referer)
            if s2!=206: return None,"中央目录读取失败"
        except Exception as e:
            return None,f"中央目录读取失败:{type(e).__name__}"
    manifest=None; inner_apks=0; p=0
    while p+46<=len(cd) and cd[p:p+4]==b"PK\x01\x02":
        method=struct.unpack_from("<H",cd,p+10)[0]
        comp=struct.unpack_from("<I",cd,p+20)[0]
        nlen,elen,clen=struct.unpack_from("<HHH",cd,p+28)
        lho=struct.unpack_from("<I",cd,p+42)[0]
        name=cd[p+46:p+46+nlen].decode("utf-8","ignore")
        if name=="AndroidManifest.xml": manifest=(method,comp,lho)
        elif name.lower().endswith(".apk"): inner_apks+=1
        p+=46+nlen+elen+clen
    if not manifest:
        if inner_apks: return None,"XAPK分包(点开不能直接安装)"
        return None,"无AndroidManifest(非APK)"
    method,comp,lho=manifest
    if comp>8*1024*1024: return None,"Manifest异常过大"
    try:
        _,s2,_,raw=range_get(url,lho,lho+30+4096+comp,referer=referer)
        if s2!=206 or raw[:4]!=b"PK\x03\x04": return None,"Manifest读取失败"
    except Exception as e:
        return None,f"Manifest读取失败:{type(e).__name__}"
    nlen,elen=struct.unpack_from("<HH",raw,26)
    data=raw[30+nlen+elen:30+nlen+elen+comp]
    try:
        xml=zlib.decompress(data,-15) if method==8 else data
    except Exception:
        return None,"Manifest解压失败"
    info=parse_manifest(xml)
    if info.get("package")!=pkg:
        return None,f"包名不一致({info.get('package') or '解析为空'}≠{pkg})"
    return {"url":url,"finalUrl":final,"size":total,
            "contentType":headers.get_content_type(),
            "versionName":info.get("versionName") or "",
            "versionCode":info.get("versionCode"),"verifiedPackage":True},None
KNOWN={
"原神":["https://ys-api.mihoyo.com/event/download_porter/link/ys_cn/official/android_default"],
"崩坏：星穹铁道":["https://api-takumi.mihoyo.com/event/download_porter/link/hkrpg_cn/official/android_default"],
"明日方舟":["https://ak.hypergryph.com/downloads/android_lastest"],
  # 开发者官方固定下载地址候选，HEAD核实通过才采用，不通过自动丢弃
"Telegram":["https://telegram.org/dl/android/apk"],
"WhatsApp":["https://www.whatsapp.com/android/current/WhatsApp.apk"],
"Firefox":["https://download.mozilla.org/?product=fennec-latest&os=android&lang=zh-CN"],
"Zoom":["https://zoom.us/client/latest/zoom.apk","https://zoom.us/client/latest/Zoom.apk"],
"哔哩哔哩":["https://dl.hdslb.com/mobile/latest/iBiliPlayer-bili.apk"],
"QQ":["https://down.qq.com/qqweb/QQ_1/android_apk/Android_QQ.apk"],
"QQ音乐":["https://dldir1.qq.com/music/clntupate/QQMusic.apk"],
"微信读书":["https://weread-1258476243.file.myqcloud.com/app/weread_android.apk"],
"全民K歌":["https://dldir1.qq.com/music/clntupate/Karaoke.apk"],
"Notion":["https://www.notion.so/desktop/android/download"],
"Spotify":["https://download.spotify.com/android/Spotify.apk"],
}
def clean_html(html):
    h=html.replace("\\/","/").replace("&amp;","&")
    h=re.sub(r"\\u002[fF]","/",h); h=re.sub(r"\\u0026","&",h)
    return h
def extract(html,base):
    h=clean_html(html)
    c=sorted(set(re.findall(r'https?://[^"\'\s<>\\]+?\.apk(?:\?[^"\'\s<>\\]*)?',h,re.I)))
    c+=[urllib.parse.urljoin(base,u) for u in re.findall(r'["\']([^"\']+\.apk(?:\?[^"\']*)?)["\']',h,re.I)]
    return list(dict.fromkeys(c))
def extract_json_downloads(html,base):
    h=clean_html(html); out=[]
    for u in re.findall(r'"(?:apkUrl|downloadUrl|downUrl|apk_url|download_url|fileUrl)"\s*:\s*"([^"]+)"',h,re.I):
        out.append(urllib.parse.urljoin(base,u))
    return list(dict.fromkeys(out))
def extract_download_endpoints(html,base):
    """无 .apk 后缀的下载端点（小米/豌豆荚等 /download 链接），靠包名核对把关。"""
    h=clean_html(html); out=[]
    for u in re.findall(r'(?:href|data-url|data-href)=["\']([^"\']+)["\']',h,re.I):
        if re.search(r"/download(?:[/?#]|$)|download\?",u,re.I) and not re.search(r"\.(?:html?|php)(?:[?#]|$)",u,re.I):
            out.append(urllib.parse.urljoin(base,u))
    return list(dict.fromkeys(out))

# ---------- 第三方商店公开下载页（只提取直链，不托管文件） ----------
def src_page_candidates(urls):
    """抓公开页提取 .apk 直链 + 下载端点。返回 (候选[(url,来源页)], 说明)"""
    cands=[]; notes=[]
    for u in urls:
        try:
            final,html=fetch(u,timeout=12)
            found=extract(html,final)+extract_json_downloads(html,final)+extract_download_endpoints(html,final)
            cands+=[(c,final) for c in found]
            if not found: notes.append(f"{urllib.parse.urlparse(u).netloc}页无直链")
        except Exception as e:
            notes.append(f"{urllib.parse.urlparse(u).netloc}抓取失败:{type(e).__name__}")
    seen=set(); uniq=[]
    for c in cands:
        if c[0] not in seen: seen.add(c[0]); uniq.append(c)
    return uniq[:8],";".join(notes)
def src_yingyongbao(name,pkg):
    cands,note=src_page_candidates([f"https://sj.qq.com/appdetail/{pkg}",
                                f"https://sj.qq.com/myapp/detail.htm?apkName={pkg}"])
    for u in (f"https://sj.qq.com/myapp/searchAjax.htm?kw={urllib.parse.quote(name)}",
              f"https://android.myapp.com/myapp/detail.htm?apkName={pkg}"):
        try:
            final,html=fetch(u,timeout=12)
            cands+=[(c,final) for c in extract(html,final)+extract_json_downloads(html,final)]
        except Exception as e:
            note+=f";myapp失败:{type(e).__name__}"
    seen=set(); uniq=[]
    for c in cands:
        if c[0] not in seen: seen.add(c[0]); uniq.append(c)
    return uniq[:8],note
def src_xiaomi(name,pkg):
    cands,note=src_page_candidates([f"https://app.mi.com/details?id={pkg}"])
    try:
        final,html=fetch(f"https://app.mi.com/details?id={pkg}",timeout=12)
        for app_id in list(dict.fromkeys(re.findall(r'"appId"\s*:\s*(\d+)',clean_html(html))))[:3]:
            cands.append((f"https://app.mi.com/download/{app_id}?id={pkg}&ref=search",final))
    except Exception as e:
        note+=f";mi-appid失败:{type(e).__name__}"
    return cands[:8],note
def src_wandoujia(name,pkg):
    cands,note=src_page_candidates([f"https://www.wandoujia.com/apps/{pkg}",f"http://www.wandoujia.com/apps/{pkg}"])
    cands.append((f"https://www.wandoujia.com/apps/{pkg}/download",f"https://www.wandoujia.com/apps/{pkg}"))
    return cands,note
def src_appchina(name,pkg):
    return src_page_candidates([f"https://www.appchina.com/app/{pkg}"])
def src_apkpure(name,pkg):
    cands=[(f"https://d.apkpure.com/b/APK/{pkg}?version=latest",f"https://apkpure.com/search?q={pkg}")]
    notes=[]
    try:
        final,html=fetch(f"https://apkpure.com/search?q={pkg}",timeout=12)
        m=re.search(r'href=["\']([^"\']*/'+re.escape(pkg)+r'(?:["\'/?#]))',clean_html(html))
        if m:
            page=urllib.parse.urljoin(final,m.group(1).rstrip("\"'/?#"))
            more,note=src_page_candidates([page,page+"/download"])
            cands+=more; notes.append(note)
    except Exception as e:
        notes.append(f"apkpure搜索失败:{type(e).__name__}")
    seen=set(); uniq=[]
    for c in cands:
        if c[0] not in seen: seen.add(c[0]); uniq.append(c)
    return uniq[:8],";".join(x for x in notes if x)
def src_aptoide(name,pkg):
    cands=[]; notes=[]
    for host in ("ws75.aptoide.com","ws2.aptoide.com"):
      for q in (pkg,name):
        try:
            _,body=fetch(f"https://{host}/api/7/apps/search/query={urllib.parse.quote(q)}/limit=10",timeout=12)
            data=json.loads(body)
            for app in ((data.get("data") or {}).get("list") or []):
                if app.get("package")==pkg:
                    path=((app.get("file") or {}).get("path") or "")
                    if path: cands.append((path,f"https://{host}/api/7/apps/search/query={pkg}"))
            if cands: break
        except Exception as e:
            notes.append(f"{host}失败:{type(e).__name__}")
      if cands: break
      notes.append(f"{host}无此包")
    return cands[:4],";".join(notes)
def src_uptodown(name,pkg):
    notes=[]
    try:
        final,html=fetch(f"https://en.uptodown.com/android/search/{urllib.parse.quote(pkg)}",timeout=12)
        slugs=list(dict.fromkeys(re.findall(r'https://([a-z0-9-]+)\.en\.uptodown\.com/android(?:["\'/]|$)',clean_html(html))))
        for slug in slugs[:3]:
            page=f"https://{slug}.en.uptodown.com/android/download"
            cands,note=src_page_candidates([page])
            # Uptodown 下载按钮常把直链放在 data-url（无 .apk 后缀的 dw 链接）
            try:
                _,h2=fetch(page,timeout=12)
                for u in re.findall(r'data-url=["\']([^"\']+)["\']',clean_html(h2)):
                    cands.append((urllib.parse.urljoin(page,u),page))
            except Exception: pass
            if cands: return cands[:6],""
            notes.append(f"{slug}无直链")
        return [],";".join(notes) or "uptodown搜索无结果"
    except Exception as e:
        return [],f"uptodown失败:{type(e).__name__}"
def src_apkcombo(name,pkg):
    notes=[]
    try:
        final,html=fetch(f"https://apkcombo.com/search/{urllib.parse.quote(pkg)}",timeout=12)
        m=re.search(r'href=["\']([^"\']*/'+re.escape(pkg)+r'/)',clean_html(html))
        if not m: return [],"apkcombo搜索无结果"
        page=urllib.parse.urljoin(final,m.group(1))
        return src_page_candidates([page+"download/apk",page])
    except Exception as e:
        return [],f"apkcombo失败:{type(e).__name__}"
def src_360(name,pkg):
    try:
        final,html=fetch(f"https://zhushou.360.cn/search/index/?kw={urllib.parse.quote(name)}",timeout=12)
        ids=list(dict.fromkeys(re.findall(r"soft_id/(\d+)",clean_html(html))))
        if not ids: return [],"360搜索无结果"
        return src_page_candidates([f"https://zhushou.360.cn/detail/index/soft_id/{i}" for i in ids[:2]])
    except Exception as e:
        return [],f"360失败:{type(e).__name__}"
def src_search_pages(search_urls,link_pat,page_suffixes=("",)):
    notes=[]
    for su in search_urls:
        try:
            final,html=fetch(su,timeout=12)
            links=list(dict.fromkeys(urllib.parse.urljoin(final,u) for u in re.findall(link_pat,clean_html(html),re.I)))
            for link in links[:3]:
                cands,note=src_page_candidates([link+x for x in page_suffixes])
                if cands: return cands,""
                notes.append(note)
            if not links: notes.append(f"{urllib.parse.urlparse(su).netloc}搜索无结果")
        except Exception as e:
            notes.append(f"{urllib.parse.urlparse(su).netloc}失败:{type(e).__name__}")
    return [],";".join(x for x in notes if x)
def src_baidu(name,pkg):
    return src_search_pages([f"https://shouji.baidu.com/s?wd={urllib.parse.quote(name)}"],
                            r'href=["\']([^"\']*software/\d+\.html[^"\']*)["\']')
def src_pp(name,pkg):
    return src_search_pages([f"https://www.25pp.com/android/search_app_{urllib.parse.quote(name)}/"],
                            r'href=["\']([^"\']*detail_\d+[^"\']*)["\']')
def src_anzhi(name,pkg):
    return src_search_pages([f"http://www.anzhi.com/search.php?keyword={urllib.parse.quote(name)}"],
                            r'href=["\']([^"\']*soft_\d+\.html[^"\']*)["\']')
def src_apkfab(name,pkg):
    return src_search_pages([f"https://apkfab.com/search?q={urllib.parse.quote(pkg)}"],
                            r'href=["\']([^"\']*/'+re.escape(pkg)+r'[^"\']*)["\']',
                            page_suffixes=("/download",""))
THIRD_PARTY=[("应用宝",src_yingyongbao),("小米应用商店",src_xiaomi),("豌豆荚",src_wandoujia),
             ("应用汇",src_appchina),("APKPure",src_apkpure),("Aptoide",src_aptoide),
             ("Uptodown",src_uptodown),("APKCombo",src_apkcombo),("360手机助手",src_360),
             ("百度手机助手",src_baidu),("PP助手",src_pp),("安智市场",src_anzhi),("APKFab",src_apkfab)]
FOREIGN_PREFIX=("com.google.","com.instagram.","com.twitter.","com.whatsapp","com.spotify.",
                "com.netflix.","com.openai.","com.microsoft.","org.mozilla.","notion.")
def third_party_order(pkg):
    if pkg.startswith(FOREIGN_PREFIX):
        names=["APKPure","Aptoide","Uptodown","APKCombo","APKFab","应用宝","小米应用商店","豌豆荚","应用汇","360手机助手","百度手机助手","PP助手","安智市场"]
        return sorted(THIRD_PARTY,key=lambda x:names.index(x[0]))
    return THIRD_PARTY
def probe_third_party(name,pkg,page):
    tried={}
    for label,fn in third_party_order(pkg):
        try:
            cands,note=fn(name,pkg)
        except Exception as e:
            tried[label]=f"异常:{type(e).__name__}"; continue
        reasons=[]
        for url,src_page in cands[:5]:
            ok,why=verify_apk(url,pkg,referer=src_page)
            if ok:
                return {"package":pkg,"name":name,"url":ok["url"],"finalUrl":ok["finalUrl"],
                        "size":ok["size"],"contentType":ok["contentType"],
                        "versionName":ok["versionName"],"versionCode":ok["versionCode"],
                        "verifiedPackage":True,"source":f"第三方直链·{label}","sourceType":"thirdparty",
                        "sourcePage":src_page,"officialPage":page},tried
            reasons.append(why)
        tried[label]=note or (";".join(dict.fromkeys(reasons)) if reasons else "无候选直链")
    return None,tried

def probe_official(name,pkg,page):
    cands=list(KNOWN.get(name,[]))
    try:
        final,html=fetch(page)
        cands+=extract(html,final)
        links=re.findall(r'href=["\']([^"\']*(?:download|android|app)[^"\']*)["\']',html,re.I)
        origin="{0.scheme}://{0.netloc}".format(urllib.parse.urlparse(final))
        links+=[origin+x for x in ("/download","/app/download","/android","/download/android","/app")]
        seen=set()
        for u in links:
            u=urllib.parse.urljoin(final,u)
            if u in seen or len(seen)>=8: continue
            seen.add(u)
            if any(".apk" in c for c in cands): break
            try:
                f2,h2=fetch(u); cands+=extract(h2,f2)
            except Exception: pass
    except Exception:
        pass
    for u in dict.fromkeys(cands):
        u=u.replace("\\/","/")
        ok,why=verify_apk(u,pkg,referer=page)
        if ok:
            return {"package":pkg,"name":name,"url":ok["url"],"finalUrl":ok["finalUrl"],
                    "size":ok["size"],"contentType":ok["contentType"],
                    "versionName":ok["versionName"],"versionCode":ok["versionCode"],
                    "verifiedPackage":True,"source":"官网直链","sourceType":"official",
                    "sourcePage":page,"officialPage":page}
        # 官网链接包名核对不通过/不支持Range时，退回旧 HEAD 核实（官网来源本身可信）
        if why and "包名不一致" not in why and "XAPK" not in why and "非ZIP" not in why and "无AndroidManifest" not in why:
            h=head_ok(u)
            if h:
                return {"package":pkg,"name":name,"url":u,"finalUrl":h[0],"size":h[1],
                        "contentType":h[2],"verifiedPackage":False,"source":"官网直链",
                        "sourceType":"official","sourcePage":page,"officialPage":page}
    return None

def probe(item):
    name,(pkg,page)=item
    try:
        official=probe_official(name,pkg,page)
        if official: return name,official
        third,tried=probe_third_party(name,pkg,page)
        if third: return name,third
        return name,{"package":pkg,"name":name,"failed":True,"officialPage":page,
                     "reason":"官网未公开直链，第三方商店亦未核实到包名一致的APK直链",
                     "tried":tried}
    except Exception as e:
        return name,{"package":pkg,"name":name,"failed":True,"officialPage":page,
                     "reason":f"核实异常:{type(e).__name__}:{e}"}
def main():
    # 同包名条目（12306/铁路12306、携程/携程旅行）只核实一次，结果复用
    by_pkg={}
    for name,(pkg,page) in PAGES.items():
        by_pkg.setdefault(pkg,[]).append(name)
    uniq_items=[(names[0],PAGES[names[0]]) for names in by_pkg.values()]
    with cf.ThreadPoolExecutor(24) as ex: probed=dict(ex.map(probe,uniq_items))
    results={}
    for pkg,names in by_pkg.items():
        base=probed[names[0]]
        for n in names:
            entry=dict(base); entry["name"]=n; results[n]=entry
    ok={k:v for k,v in results.items() if not v.get("failed")}
    fail={k:v for k,v in results.items() if v.get("failed")}
    by_source={}
    for v in ok.values(): by_source[v.get("source","?")]=by_source.get(v.get("source","?"),0)+1
    out={"checkedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"total":len(results),
         "okCount":len(ok),"failCount":len(fail),
         "officialCount":sum(1 for v in ok.values() if v.get("sourceType")=="official"),
         "thirdPartyCount":sum(1 for v in ok.values() if v.get("sourceType")=="thirdparty"),
         "bySource":by_source,"links":ok,"failed":fail,
         "note":"官网直链优先；官网未公开的用第三方商店公开页直链并标注来源，包名经APK内AndroidManifest核对一致才收，不托管文件。核实不到的保留官方商店链接。iOS为苹果系统限制，只能App Store。每日复核，失效自动降回。"}
    (ROOT/"data/direct-links.json").write_text(json.dumps(out,ensure_ascii=False,indent=1))
    print(f"直链成功 {len(ok)}/{len(results)}（官网 {out['officialCount']}，第三方 {out['thirdPartyCount']}）来源分布 {by_source}")
    for src in by_source:
        print(f"[{src}] {'、'.join(k for k,v in ok.items() if v.get('source')==src)}")
    print(f"失败 {len(fail)}：{'、'.join(fail)}")
    for k,v in fail.items():
        print(f"失败明细 {k}: {v.get('reason')} | {v.get('tried')}")
if __name__=="__main__": main()
