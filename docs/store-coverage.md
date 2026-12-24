# 真实应用商店覆盖报告

合规：只收官方详情链接，不爬闭源商店全站、不存 APK/IPA。核实标准：HTTP 200 且页面含应用名或包名。

| 商店 | 本轮核实通过 | 未通过 | 主要原因 |
|---|---|---|---|
| 小米应用商店 | 0 | 16 | 页面提示不存在/已下架×16 |
| 应用宝 | 0 | 6 | HTTP 404×6 |
| Google Play | 0 | 75 | HTTP 404×50；页面提示不存在/已下架×25 |
| 三星应用商店 | 0 | 32 | HTTP 404×32 |
| 酷安 | 60 | 0 |  |
| 应用汇 | 1 | 3 | HTTP 404×3 |
| APKPure | 0 | 40 | HTTP 403×34；Remote end closed connection without response×6 |
| Aptoide | 0 | 29 | HTTP 403×22；Remote end closed connection without response×7 |
| IzzyOnDroid | 0 | 90 | HTTP 404×90 |

历史停运商店归档新增 0 条（仅记录，不提供下载）。

未接入/上限原因：华为/小米/OPPO/vivo/三星/魅族/一加/realme/荣耀/鸿蒙等厂商商店无公开全目录接口，只能精选热门官方链接；360/百度/安智/木蚂蚁/搜狗等详情页需站内 ID 且反爬，无法可靠核实；TapTap/好游快爆/4399 详情需站内 ID；Amazon Appstore 需 ASIN；Uptodown 需站内 slug；iOS助手类（爱思等）无公开应用目录，只收商店本身；电视市场（当贝/沙发/奇珀）无公开详情目录；PC下载站（华军/太平洋/中关村/多特/Softpedia/FileHippo）为下载站非官方商店且多为转载包，不收以免盗版/捆绑风险；Setapp/Quest/PlayStation/Xbox/Nintendo/微信支付宝抖音小程序无公开全目录接口；Chrome/Edge/Firefox/JetBrains/WordPress/Docker Hub/Snapcraft 已有精选或全量开放源覆盖部分。
