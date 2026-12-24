#!/usr/bin/env python3
"""批量核实热门安卓应用的开发者官网 APK 直链（只在 GitHub Actions 服务器跑）。
抓官网页提取 .apk 链接，HEAD 核实可下载，写 data/direct-links.json。
核实不到的不编造，记入 failed，前端保留官方商店链接并标注。"""
import concurrent.futures as cf, datetime, json, re, ssl, urllib.parse, urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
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
"WhatsApp":("com.whatsapp","https://www.whatsapp.com/android"),"原神":["https://ys-api.mihoyo.com/event/download_porter/link/ys_cn/official/android_default"],
"崩坏：星穹铁道":["https://api-takumi.mihoyo.com/event/download_porter/link/hkrpg_cn/official/android_default"],
"明日方舟":["https://ak.hypergryph.com/downloads/android_lastest"],
"Firefox2":[],"Spotify":("com.spotify.music","https://www.spotify.com/download/android/"),
"Chrome":("com.android.chrome","https://www.google.com/chrome/"),"YouTube":("com.google.android.youtube","https://www.youtube.com/"),
"Instagram":("com.instagram.android","https://www.instagram.com/"),"X":("com.twitter.android","https://x.com/"),
"Gmail":("com.google.android.gm","https://mail.google.com/"),"Google Maps":("com.google.android.apps.maps","https://www.google.com/maps"),
"Netflix":("com.netflix.mediaclient","https://www.netflix.com/"),"ChatGPT":("com.openai.chatgpt","https://chatgpt.com/"),
"Microsoft Word":("com.microsoft.office.word","https://www.microsoft.com/zh-cn/microsoft-365/word"),
"Microsoft Excel":("com.microsoft.office.excel","https://www.microsoft.com/zh-cn/microsoft-365/excel"),
"手机淘宝特价版":("com.taobao.litetao","https://www.taobao.com/"),
}
UA={"User-Agent":"Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36","Accept-Language":"zh-CN"}
ctx=ssl.create_default_context()
def fetch(url):
    req=urllib.request.Request(url,headers=UA)
    with urllib.request.urlopen(req,timeout=20,context=ctx) as r:
        return r.geturl(),r.read(3000000).decode("utf-8","ignore")
def head_ok(url):
    try:
        req=urllib.request.Request(url,headers=UA,method="HEAD")
        with urllib.request.urlopen(req,timeout=20,context=ctx) as r:
            size=int(r.headers.get("Content-Length") or 0); ct=r.headers.get_content_type()
            final=r.geturl()
            if r.status==200 and (size>1000000 or "apk" in ct or "octet" in ct) and (".apk" in final.lower() or "apk" in ct):
                return final,size,ct
    except Exception: pass
    try:  # HEAD被拒/无长度时用Range取首KB验ZIP/APK头
        req=urllib.request.Request(url,headers={**UA,"Range":"bytes=0-1023"})
        with urllib.request.urlopen(req,timeout=20,context=ctx) as r:
            data=r.read(1024); final=r.geturl()
            if r.status in (200,206) and data[:2]==b"PK":
                return final,int((r.headers.get("Content-Range") or "/0").split("/")[-1] or 0),r.headers.get_content_type()
    except Exception: pass
    return None
KNOWN={  # 开发者官方固定下载地址候选，HEAD核实通过才采用，不通过自动丢弃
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
"原神":["https://ys-api.mihoyo.com/event/download_porter/link/ys_cn/official/android_default"],
"崩坏：星穹铁道":["https://api-takumi.mihoyo.com/event/download_porter/link/hkrpg_cn/official/android_default"],
"明日方舟":["https://ak.hypergryph.com/downloads/android_lastest"],
"Firefox2":[],"Spotify":["https://download.spotify.com/android/Spotify.apk"],
"Chrome":["https://dl.google.com/android/repository/platform-tools-latest-linux.zip"],
}
def extract(html,base):
    h=html.replace("\\/","/").replace("&amp;","&")
    c=sorted(set(re.findall(r'https?://[^"\'\s<>\\]+?\.apk(?:\?[^"\'\s<>\\]*)?',h,re.I)))
    c+=[urllib.parse.urljoin(base,u) for u in re.findall(r'["\']([^"\']+\.apk(?:\?[^"\']*)?)["\']',h,re.I)]
    return c
def probe(item):
    name,(pkg,page)=item
    try:
        cands=list(KNOWN.get(name,[]))
        final,html=fetch(page)
        cands+=extract(html,final)
        # 跟进官网下载页链接（最多6个）+ 常见官方下载路径
        links=re.findall(r'href=["\']([^"\']*(?:download|android|app)[^"\']*)["\']',html,re.I)
        origin="{0.scheme}://{0.netloc}".format(urllib.parse.urlparse(final))
        links+= [origin+x for x in ("/download","/app/download","/android","/download/android","/app")]
        seen=set()
        for u in links:
            u=urllib.parse.urljoin(final,u)
            if u in seen or len(seen)>=8: continue
            seen.add(u)
            if any(".apk" in c for c in cands): break
            try:
                f2,h2=fetch(u); cands+=extract(h2,f2)
            except Exception: pass
        for u in dict.fromkeys(cands):
            ok=head_ok(u.replace("\\/","/"))
            if ok: return name,{"package":pkg,"name":name,"url":ok[0],"size":ok[1],"contentType":ok[2],"officialPage":page}
        return name,{"package":pkg,"name":name,"failed":True,"reason":"官网未公开直链" if not cands else "直链核实未通过","officialPage":page}
    except Exception as e:
        return name,{"package":pkg,"name":name,"failed":True,"reason":f"官网抓取失败:{type(e).__name__}","officialPage":page}
def main():
    with cf.ThreadPoolExecutor(16) as ex: results=dict(ex.map(probe,PAGES.items()))
    ok={k:v for k,v in results.items() if not v.get("failed")}
    fail={k:v for k,v in results.items() if v.get("failed")}
    out={"checkedAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"total":len(results),
         "okCount":len(ok),"failCount":len(fail),"links":ok,"failed":fail,
         "note":"开发者官网官方APK直链，HEAD核实可下载；核实不到的保留官方商店链接。iOS为苹果系统限制，只能App Store。"}
    (ROOT/"data/direct-links.json").write_text(json.dumps(out,ensure_ascii=False,indent=1))
    print(f"直链成功 {len(ok)}/{len(results)}：{'、'.join(ok)}")
    print(f"失败 {len(fail)}：{'、'.join(fail)}")
if __name__=="__main__": main()
