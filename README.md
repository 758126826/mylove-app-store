# My Love 软件商店

精选软件目录站：中文说明、完整分类、版本历史、官方下载链接、用户评价置顶。
全站运行在 GitHub 上（GitHub Pages + GitHub Actions + GitHub Issues），无自建服务器。

在线访问：https://758126826.github.io/mylove-app-store/

## 与普通 GitHub 商店的区别

- 每条软件都有**中文说明**（自写摘要）、作者、来源、许可证、星标、最新版本、更新时间，不是只有星数。
- **分类完整**：先按平台（安卓 / Windows / macOS / Linux / Root模块 / 浏览器扩展 / iOS），再按功能分 29 类，分类带真实数量，空分类不显示。
- **版本历史**：详情页列出最近若干个 Release 的版本号、日期、更新说明、每个安装包的文件名/大小/架构/SHA-256（有则显示）和下载链接。
- **多来源**：GitHub 开源软件为主，另有苹果 App Store 官方 API 条目，以及华为/三星/小米/应用宝/Google Play/微软商店的精选条目（官方跳转）。来源可筛选并带计数。
- **评价系统**：好评/差评各置顶一条（点赞最高者），新评价点赞超过置顶自动替换。
- 界面中文默认，可切换 English / 原文说明；浅色/深色切换；搜索、排序、只看开源、收藏。

## 数据来源与接入状态

| 来源 | 方式 | 状态 |
|---|---|---|
| GitHub | 官方 API 按种子清单核实仓库与 Release，只收有可安装资产的项目 | ✅ 已接入，每日同步 |
| 苹果 App Store | 官方 iTunes Search API 查公开元数据，按钮跳官方商店 | ✅ 已接入，每日同步 |
| 华为应用市场 / 三星应用商店 / 小米应用商店 / 应用宝 / Google Play / 微软商店 | 无第三方全量目录 API，人工精选热门应用 + 官方详情页跳转 | ✅ 精选条目 |
| 豌豆荚 | 无公开目录 API，且详情页链接无法核实 | ⏸ 未接入（不猜链接、不爬取） |
| F-Droid | 官方签名索引 index-v2.json，`scripts/collect_fdroid.py` 已实现 | 🧪 脚本就绪，未并入每日任务 |
| Flathub / Winget / Homebrew / Scoop | 各有公开元数据（Flathub API、winget-pkgs 清单、Homebrew formulae/cask API、Scoop bucket 清单）；本站已在详情页给出 winget/brew/scoop 安装命令 | ⏸ 待接入批量目录 |

闭源商店不能全量复制：华为 AppGallery Connect API、三星 Galaxy Store Developer API 都只是卖家管理自己应用的接口，不能拉全商店目录。本站不爬取商店页面、不绕过限制、不抓 APK 直链再分发。详见 [NOTICE.md](NOTICE.md)。

## 分类体系

每条软件必须有 `platforms`（平台）+ `category`（功能分类）+ `source`（来源）+ 标签（topics），采集器校验：无合法分类归入「其他」并在日志计数，无平台或无中文说明不入库。

功能分类：AI工具、聊天社交、影音播放、图片摄影、剪辑创作、办公文档、笔记知识、浏览器、下载传输、文件管理、系统工具、安全隐私、网络代理、开发编程、数据库、游戏娱乐、音乐音频、阅读资讯、学习教育、健康运动、生活服务、美化主题、备份同步、远程控制、虚拟机容器、Root/刷机、去广告、自动化、其他。

## 评价系统

全在 GitHub 生态内，无需自建后端：

- 每款软件对应一个 Issue，标题 `[评价] <app-id> <软件名>`，label 为 `review`；详情页「写评价」按钮按需预填创建，避免一次性刷大量空 Issue。
- 评价是 Issue 下的评论，模板区分【好评】/【差评】，含星级、所用版本、设备/系统、优点/问题。
- 点赞 = 评论的 👍 reaction，GitHub 登录一人一赞，天然防刷；写评价/点赞需 GitHub 登录。
- 详情页评价区分好评/差评两栏，**各置顶点赞最高的一条**，标注「置顶好评/置顶差评 · 👍 N」；其余按点赞降序（同赞新到旧）。置顶每次读取数据时重新计算，任何评价点赞超过现置顶即自动替换；同赞时更早发表者保留置顶。规则有单元测试：`node tests/test_reviews.mjs`。
- 每日 Actions 把 Issues 评论与点赞数同步为 `data/reviews.json` 提交回仓库，评价数据在 git 里有备份和历史。前端经 `assets/reviews.js` 适配层读取，以后换自建后端免登录评价不改 UI。
- 审核：差评须写具体问题（版本/设备/复现方式）；仓库管理员可删评、锁帖；评价内容只按纯文本转义渲染，防 XSS。

## 自动更新机制

GitHub Actions 每日（UTC 02:17，北京时间 10:17）自动运行：

1. `scripts/collect_github.py` 按 `data/seeds.json` 刷新 GitHub 条目的版本、星标、更新时间与历史版本；
2. `scripts/collect_apple.py` 用苹果官方 API 刷新 iOS 条目（低频查询，遵守约 20 次/分钟限流）；
3. `scripts/merge_catalog.py` 合并 GitHub + 苹果 + 商店精选条目生成 `data/catalog.json`；
4. `scripts/collect_reviews.py` 同步评价与点赞到 `data/reviews.json`；
5. 数据有变化则提交回仓库，并重新部署 GitHub Pages。

人工字段（中文说明、分类、平台、安装命令）存放在种子清单里，采集器合并时永远保留，不被 API 数据覆盖。

## 如何新增软件

- GitHub 软件：在 `data/seeds.json` 加一条 `{repo, category, platforms, zh, install?}`，中文说明自己写一两句；下次同步自动核实，无可安装 Release 的会被剔除并在日志说明。
- 苹果应用：在 `data/store-seeds.json` 的 `apple` 里加搜索词与期望名称关键词。
- 闭源商店应用：在 `data/store-seeds.json` 的 `entries` 里加条目，下载链接必须是经核实的官方商店详情页；核实不到就不要收，不要猜 URL。

## 限制说明

- 本站只做目录与说明，安装包来自原作者官方发布页或官方商店；历史版本以原作者保留为准，原作者删除后本站只保留版本记录。
- 闭源商店应用不托管、不镜像、不提供历史安装包；三星条目为 `samsungapps://` 官方深链，只在三星设备上打开。
- 下载前请核对作者与签名；Root 模块和代理类软件权限较高，只从官方渠道下载。
- 合规与下架通道见 [NOTICE.md](NOTICE.md)。
