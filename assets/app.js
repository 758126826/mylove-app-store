"use strict";
const $ = (s) => document.querySelector(s);
const PLATFORMS = [
  ["all", "全部", "All"], ["android", "安卓", "Android"], ["windows", "Windows", "Windows"],
  ["macos", "macOS", "macOS"], ["linux", "Linux", "Linux"], ["root", "Root模块", "Root Modules"],
  ["extension", "浏览器扩展", "Extensions"], ["ios", "iOS", "iOS"], ["jailbreak", "iOS越狱", "iOS Jailbreak"],
  ["games", "游戏", "Games"], ["kernel", "手机内核", "Phone Kernels"],
];
const PLAT_LABEL = Object.fromEntries(PLATFORMS.map(([id, zh, en]) => [id, { zh, en }]));
/* 分类图标：渐变底衬 + 白色线性图标（My Love 模块图标语言） */
const P = {
  spark: '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 15l.9 2.1L22 18l-2.1.9L19 21l-.9-2.1L16 18l2.1-.9z"/>',
  chat: '<path d="M21 12a8 8 0 0 1-8 8H4l2-3a8 8 0 1 1 15-5z"/><path d="M8.5 11h.01M12 11h.01M15.5 11h.01"/>',
  play: '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m10 9 5 3-5 3z"/>',
  camera: '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>',
  scissors: '<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M8.5 7.5 20 19M8.5 16.5 20 5"/>',
  doc: '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/>',
  note: '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6"/>',
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>',
  download: '<path d="M12 4v11m0 0 4-4m-4 4-4-4"/><path d="M4 19h16"/>',
  folder: '<path d="M3 7a2 2 0 0 1 2-2h4l2 3h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
  gear: '<circle cx="12" cy="12" r="3.2"/><path d="M12 2.8v3M12 18.2v3M2.8 12h3M18.2 12h3M5.5 5.5l2.1 2.1M16.4 16.4l2.1 2.1M18.5 5.5l-2.1 2.1M7.6 16.4l-2.1 2.1"/>',
  shield: '<path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z"/><path d="m9 12 2 2 4-4"/>',
  network: '<circle cx="12" cy="5" r="2.5"/><circle cx="5" cy="19" r="2.5"/><circle cx="19" cy="19" r="2.5"/><path d="M12 7.5V12m0 0-5.5 4.5M12 12l5.5 4.5"/>',
  code: '<path d="m8 7-5 5 5 5M16 7l5 5-5 5"/>',
  db: '<ellipse cx="12" cy="5.5" rx="8" ry="3"/><path d="M4 5.5v13c0 1.7 3.6 3 8 3s8-1.3 8-3v-13M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
  game: '<path d="M7 8h10a5 5 0 0 1 5 5c0 2.8-2.2 5-5 5-1.2 0-2-.5-2.8-1.2H9.8C9 17.5 8.2 18 7 18a5 5 0 0 1-5-5c0-2.8 2.2-5 5-5z"/><path d="M8 11v4M6 13h4"/><path d="M16 11h.01M18.5 14h.01"/>',
  music: '<path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/>',
  book: '<path d="M5 4a2 2 0 0 1 2-2h13v18H7a2 2 0 0 0-2 2z"/><path d="M5 18a2 2 0 0 1 2-2h13"/>',
  edu: '<path d="m12 4 10 5-10 5L2 9z"/><path d="M6 11.5V16c0 1.7 2.7 3 6 3s6-1.3 6-3v-4.5"/>',
  heart: '<path d="M12 20C6 15.5 3.5 12 3.5 8.8A4.6 4.6 0 0 1 12 6a4.6 4.6 0 0 1 8.5 2.8c0 3.2-2.5 6.7-8.5 11.2z"/>',
  home: '<path d="m4 11 8-7 8 7"/><path d="M6 9.5V20h12V9.5"/>',
  palette: '<circle cx="12" cy="12" r="9"/><circle cx="8" cy="10" r="1.2"/><circle cx="12" cy="7.5" r="1.2"/><circle cx="16" cy="10" r="1.2"/><path d="M12 21c4 0 3-3.5 6-3.5"/>',
  sync: '<path d="M20 12a8 8 0 1 1-2.3-5.6M20 3v5h-5"/>',
  remote: '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M9 20h6M12 16v4"/>',
  box: '<path d="m12 3 9 5v8l-9 5-9-5V8z"/><path d="m3 8 9 5 9-5M12 13v8"/>',
  wrench: '<path d="M15 4a5 5 0 0 0-4.6 6.8L4 17.2V20h2.8l6.4-6.4A5 5 0 0 0 20 9l-3.2 3.2-2.8-.7-.7-2.8L16.5 5.5A5 5 0 0 0 15 4z"/>',
  ban: '<circle cx="12" cy="12" r="9"/><path d="M6 6l12 12"/>',
  bolt: '<path d="M13 2 4 14h6l-1 8 9-12h-6z"/>',
  grid: '<rect x="4" y="4" width="7" height="7" rx="2"/><rect x="13" y="4" width="7" height="7" rx="2"/><rect x="4" y="13" width="7" height="7" rx="2"/><rect x="13" y="13" width="7" height="7" rx="2"/>',
  unlock: '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 7.8-1.3"/>',
  filter: '<path d="M4 5h16l-6.2 7.2V19l-3.6 2v-8.8z"/>',
  copy: '<rect x="9" y="9" width="11" height="11" rx="2.5"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/>',
  qr: '<rect x="4" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.5"/><path d="M13.5 13.5h3v3h-3zM20 17v3h-3"/>',
  share: '<circle cx="6" cy="12" r="2.6"/><circle cx="17.5" cy="5.5" r="2.6"/><circle cx="17.5" cy="18.5" r="2.6"/><path d="m8.4 10.8 6.8-4M8.4 13.2l6.8 4"/>',
  flag: '<path d="M5 21V4"/><path d="M5 4h13l-2.6 4L18 12H5"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4.5 20.5a7.5 7.5 0 0 1 15 0"/>',
  bell: '<path d="M6 16v-5a6 6 0 0 1 12 0v5l1.6 3H4.4z"/><path d="M10 21a2.2 2.2 0 0 0 4 0"/>',
  moon: '<path d="M20 14.5A8.5 8.5 0 1 1 9.5 4a7 7 0 0 0 10.5 10.5z"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2.8v2.6M12 18.6v2.6M2.8 12h2.6M18.6 12h2.6M5.2 5.2l1.9 1.9M16.9 16.9l1.9 1.9M18.8 5.2l-1.9 1.9M7.1 16.9l-1.9 1.9"/>',
  half: '<circle cx="12" cy="12" r="8.5"/><path d="M12 3.5a8.5 8.5 0 0 1 0 17z" fill="#fff" stroke="none"/>',
  type: '<path d="M5 6V4h14v2M12 4v16M9 20h6"/>',
  upload: '<path d="M12 15V4m0 0 4 4m-4-4-4 4"/><path d="M4 19h16"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  x: '<path d="m6 6 12 12M18 6 6 18"/>',
  star: '<path d="m12 3.5 2.6 5.4 5.9.8-4.3 4.1 1 5.8-5.2-2.8-5.2 2.8 1-5.8L3.5 9.7l5.9-.8z"/>',
  clock: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
  flame: '<path d="M12 3c1 3.5 5 5.4 5 9.5a5 5 0 0 1-10 0c0-2 1-3.6 2.2-5 .4 1.2 1.1 2 2.1 2.4C11 7.6 11.3 5.2 12 3z"/>',
  phone: '<rect x="7" y="3" width="10" height="18" rx="2.5"/><path d="M10.5 18h3"/>',
  monitor: '<rect x="3" y="4.5" width="18" height="12" rx="2"/><path d="M9 20h6M12 16.5V20"/>',
  puzzle: '<path d="M10 4a2 2 0 1 1 4 0h6v6a2 2 0 1 0 0 4v6h-6a2 2 0 1 0-4 0H4v-6a2 2 0 1 0 0-4V4z"/>',
  layers: '<path d="m12 3 9 5-9 5-9-5z"/><path d="m3 13 9 5 9-5"/>',
};

/* 图标风格：默认「模块原版」与 My Love 模块 chip 图形一致；右上角可换其他真人设计套；缺图回退模块原版。
   存储键 v2：旧版默认 Solar 的残留选择失效，打开即模块原版。 */
let iconStyle = localStorage.getItem("mlas-icon-style-v2") || "module";
const iconSets = () => (window.ICON_STYLES && window.ICON_STYLES.sets) || {};
if (!iconSets()[iconStyle]) iconStyle = "module";
function svgIcon(key) {
  const sets = iconSets();
  const hit = (sets[iconStyle] && sets[iconStyle].icons[key]) ||
              (sets.module && sets.module.icons[key]);
  if (hit) return `<svg viewBox="${hit[0]}" aria-hidden="true">${hit[1]}</svg>`;
  return `<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">${P[key] || P.grid}</svg>`;
}
function openIconStylePanel() {
  const sets = iconSets();
  const preview = ["heart", "download", "shield", "search", "gear", "chat"];
  const grads = ["pink", "orange", "blue", "green", "violet", "cyan"];
  const order = ["module","solar","hugeicons","mingcute","iconpark","fluent","iconoir","carbon","ion",
                 "lucide","phosphor","tabler","material","heroicons","remix"];
  const rows = order.filter((id) => sets[id]).map((id) => {
    const s = sets[id];
    const tiles = preview.map((k, i) => {
      const hit = s.icons[k] || (sets.module && sets.module.icons[k]);
      return `<span class="btn-ico" style="background:linear-gradient(145deg,${TONES[grads[i]]})"><svg viewBox="${hit[0]}">${hit[1]}</svg></span>`;
    }).join("");
    return `<button class="icon-style-row${id === iconStyle ? " on" : ""}" data-icon-style="${id}">
      <span class="isr-main"><b>${s.name}</b><small>${s.desc} · ${s.license}</small></span>
      <span class="isr-tiles">${tiles}</span>${id === iconStyle ? '<span class="isr-check">已选</span>' : ""}</button>`;
  }).join("");
  openPanel("图标风格（15 套任选）",
    `<p class="orig-desc">默认「模块原版」与 My Love 模块图标一模一样。点一套，整站图形立刻换并记住；缺图用模块原版补齐。</p>
     <p class="orig-desc"><b>真人设计排行</b>（按设计水准/辨识度/完整度）：1 苹果 SF Symbols（Apple 设计团队，7000+，专有仅限苹果平台，不可用）2 Streamline（8 名资深设计师团队，付费订阅，未收录）3 Nucleo（付费，未收录）4 微软 Fluent（微软设计团队，MIT，已收录）5 谷歌 Material Symbols（Google，Apache 2.0，已收录）6 Solar（480 Design，CC BY 4.0，已收录）7 Hugeicons（MIT，已收录）8 IconPark（字节跳动设计团队，Apache 2.0，已收录）9 MingCute（MingCute Design，Apache 2.0，已收录）10 Phosphor（MIT，已收录）。三星 One UI 同为专有，不可用。</p>
     <div class="icon-style-list">${rows}</div>`);
  document.querySelectorAll("[data-icon-style]").forEach((b) => b.onclick = () => {
    iconStyle = b.dataset.iconStyle;
    localStorage.setItem("mlas-icon-style-v2", iconStyle);
    render(); openIconStylePanel();
  });
}
const CAT_STYLE = {
  "ai": ["#c4b5fd", "#7c3aed", "spark"],
  "chat": ["#86efac", "#16a34a", "chat"],
  "video": ["#f9a8c9", "#e75480", "play"],
  "photo": ["#ff9a3d", "#e65100", "camera"],
  "editing": ["#c4b5fd", "#7c3aed", "scissors"],
  "office": ["#7dd3fc", "#1e88e5", "doc"],
  "notes": ["#fcd34d", "#d97706", "note"],
  "browser": ["#7dd3fc", "#0284c7", "globe"],
  "download": ["#86efac", "#16a34a", "download"],
  "files": ["#ff9a3d", "#e65100", "folder"],
  "system": ["#a5b4fc", "#6366f1", "gear"],
  "security": ["#5eead4", "#0d9488", "shield"],
  "network": ["#a5b4fc", "#6366f1", "network"],
  "dev": ["#67e8f9", "#0891b2", "code"],
  "database": ["#e9d5ff", "#9333ea", "db"],
  "games": ["#f9a8c9", "#e75480", "game"],
  "music": ["#fdba74", "#ea580c", "music"],
  "reading": ["#fcd34d", "#b45309", "book"],
  "education": ["#86efac", "#15803d", "edu"],
  "health": ["#f9a8c9", "#db2777", "heart"],
  "life": ["#fde68a", "#ca8a04", "home"],
  "theme": ["#e9d5ff", "#9333ea", "palette"],
  "backup": ["#7dd3fc", "#1e88e5", "sync"],
  "remote": ["#c4b5fd", "#7c3aed", "remote"],
  "vm": ["#7dd3fc", "#0284c7", "box"],
  "root": ["#fca5a5", "#dc2626", "wrench"],
  "adblock": ["#86efac", "#16a34a", "ban"],
  "automation": ["#fcd34d", "#d97706", "bolt"],
  "other": ["#a5b4fc", "#6366f1", "grid"],
  "jb-tool": ["#f9a8c9", "#db2777", "unlock"],
  "jb-manager": ["#e9d5ff", "#9333ea", "layers"],
  "jb-repo": ["#c4b5fd", "#7c3aed", "db"],
  "jb-tweak": ["#f9a8c9", "#e75480", "spark"],
  "jb-sideload": ["#7dd3fc", "#1e88e5", "download"],
  "jb-signing": ["#5eead4", "#0d9488", "shield"],
  "jb-history": ["#fcd34d", "#b45309", "book"],
  "kernel-samsung-galaxy-s23-ultra": ["#7dd3fc", "#1e88e5", "bolt"],
  "cli": ["#5eead4", "#0f766e", "code"],
  "selfhost": ["#fdba74", "#ea580c", "home"],
  "ai-model": ["#c4b5fd", "#7c3aed", "spark"],
  "font": ["#fcd34d", "#b45309", "note"],
  "iconpack": ["#f9a8c9", "#db2777", "palette"],
  "userscript": ["#fcd34d", "#d97706", "code"],
  "plugin": ["#a5b4fc", "#6366f1", "layers"],
  "bot": ["#67e8f9", "#0891b2", "chat"],
  "script": ["#86efac", "#65a30d", "bolt"],
  "config": ["#fcd34d", "#b45309", "gear"],
  "awesome": ["#fde68a", "#ca8a04", "book"],
  "rom": ["#fca5a5", "#dc2626", "layers"],
  "recovery": ["#fdba74", "#ea580c", "shield"],
  "library": ["#7dd3fc", "#1e88e5", "db"],
  "dataset": ["#5eead4", "#0d9488", "db"],
  "smarthome": ["#86efac", "#16a34a", "home"],
  "shizuku": ["#7dd3fc", "#0284c7", "bolt"],
  "game-classic": ["#f9a8c9", "#e75480", "game"],
  "game-indie": ["#f9a8c9", "#e75480", "game"],
  "game-board": ["#f9a8c9", "#e75480", "game"],
  "game-shooter": ["#f9a8c9", "#e75480", "game"],
  "game-rpg": ["#f9a8c9", "#e75480", "game"],
  "game-strategy": ["#f9a8c9", "#e75480", "game"],
  "game-action": ["#f9a8c9", "#e75480", "game"],
  "game-casual": ["#f9a8c9", "#e75480", "game"],
};
const catIcon = (catId) => {
  const [c1, c2, icon] = CAT_STYLE[catId] || CAT_STYLE.other;
  return `<span class="cat-ico" style="background:linear-gradient(145deg,${c1},${c2} 58%,${c2})">
    ${svgIcon(icon)}</span>`;
};
const TONES = { orange:"#ff9a3d,#e65100 55%,#c2185b", violet:"#c4b5fd,#7c3aed 60%,#5b21b6",
  blue:"#7dd3fc,#1e88e5 60%,#1565c0", pink:"#f9a8c9,#e75480 60%,#c2185b",
  teal:"#5eead4,#0d9488 60%,#0f766e", green:"#86efac,#16a34a 60%,#15803d",
  amber:"#fcd34d,#d97706 60%,#b45309", slate:"#a5b4fc,#6366f1 60%,#4338ca",
  red:"#fca5a5,#dc2626 60%,#991b1b", cyan:"#67e8f9,#0891b2 60%,#155e75" };
const btnIco = (icon, tone) =>
  `<span class="btn-ico" style="background:linear-gradient(145deg,${TONES[tone] || TONES.pink})" aria-hidden="true">${svgIcon(icon)}</span>`;
const I18N = {
  zh: { title: "My Love 软件商店", search: "搜索软件，如：剪辑、代理、Ollama",
    sort: "排序", score: "综合推荐", rating: "评分最高", stars: "热度最高（星标）", updated: "最近更新", name: "名称 A-Z",
    onlyOpen: "只看开源", onlyFav: "我的收藏", download: "下载", copy: "复制链接", copied: "已复制",
    results: (n) => `共 ${n} 个`, stats: (c, t, d) => `精选 ${c} · 全部 ${t} 个软件`,
    empty: "没有符合条件的软件，换个关键词或分类试试。",
    foot: "本站只做目录与说明，安装包来自原作者或官方商店；闭源商店应用无法全量复制，历史版本以原作者保留为准。下载前核对作者与签名。",
    updatedNote: "每日自动同步最新版本", featured: "精选热门", list: "软件列表",
    tierCurated: "精选", tierFull: "全部", filter: "筛选", loadMore: (n) => `加载更多（还剩 ${n} 个）`,
    allCats: "全部", expandCats: "展开全部分类 ▾", collapseCats: "收起分类 ▴",
    version: "版本", updatedAt: "更新", license: "许可证", source: "来源", author: "作者",
    homepage: "官方主页", repo: "源码仓库", history: "版本", install: "安装方式", sources: "下载来源",
    pre: "预发布", noLicense: "未标注", openSource: "开源", freeware: "免费",
    origDesc: "原文说明", origTag: "原文说明", assets: "个文件", fav: "收藏",
    reviews: "评价", good: "好评", bad: "差评", pinnedGood: "置顶好评", pinnedBad: "置顶差评",
    noReviews: "暂无评价", noReviewsCard: "暂无评价", writeReview: "写评价",
    reviewCount: (n) => `${n}条评价`, like: "👍 点赞", sourceFilter: "来源", allSources: "全部来源",
    goStore: "去官方商店", directDl: "直接下载", iosStore: "App Store下载", verifyFilter: "验证等级", managerFilter: "适用管理器",
    allLevels: "全部等级", allManagers: "全部管理器",
    vOfficial: "①官方仓库", vAuthor: "②知名作者", vCommunity: "③社区常用", vUnverified: "④未验证",
    verifyBasis: "验证依据", managers: "适用管理器", iosRange: "支持 iOS", devices: "支持设备",
    rootType: "有根/无根", needsPC: "需要电脑", compat: "兼容说明",
    tabAbout: "说明", tabVersions: "版本", tabReviews: "评价",
    features: "主要功能", audience: "适合谁", platformsLabel: "适用平台",
    moreInfo: "详细功能见官方主页", allAssets: "全部安装包（按平台分组）",
    changeNote: "本版变化", fullNotes: "完整更新说明", olderVersions: "旧版本",
    shaCopy: "校验值", shaCopied: "校验值已复制",
    moduleRisk: "刷模块有变砖风险：先备份，确认与机型和系统版本兼容。验证等级只代表来源可信度，不保证在你的设备上没问题。",
    jbRisk: "越狱有变砖、丢数据和失去保修的风险：先完整备份，iOS 版本与设备不在支持范围内不要试。",
    appleHistory: "苹果官方只提供当前版本，不提供历史版本下载。",
    storeHistory: "历史版本以官方商店为准，本站不提供历史安装包。",
    historyNote: "旧版本来自原作者发布页，原作者删除后链接可能失效。",
    storeNote: "点「直接下载」即下安装包：优先开发者官网直链，官网未公开的用第三方商店直链并标注来源，包名已核对一致；都核实不到的保留官方商店链接。iOS为苹果系统限制，只能走App Store。",
    reviewNote: "评价与点赞保存在 GitHub Issues（需 GitHub 登录），每日同步到本站；点赞最高的好评与差评各置顶一条，超过自动替换。",
    risk: "安全提示：只从官方来源下载，核对作者与校验值；Root 模块和代理类软件权限较高，不确定的先看评价与仓库说明。",
    loadingFull: "正在加载全量目录…", searchAllNote: "搜索范围：全部软件",
    detail: "详情", compare: "对比", basket: "收集篮", follow: "关注", followed: "已关注",
    boards: ["全部","今日更新","热门榜","最新更新","最近上架","评分最高"],
    collectionsTitle: "专题合集", hotSearch: "热门搜索", localHot: "本地热搜", recentBrowse: "最近浏览",
    utilBasket: "收集篮", utilFollows: "关注", utilDownloads: "最近下载", utilHealth: "来源健康", utilKeys: "快捷键 ?",
    curatedTag: "精选", fullTag: "全量", retry: "重试", loadFail: "全量目录加载失败，检查网络后重试。",
    close: "关闭", priceLabel: "价格", recentLabel: "更新", onlyZhLabel: "有中文说明", rating4Label: "评分4星以上",
    archLabel: "架构", sizeLabel: "大小", exportList: "导出装机清单", recommend: "推荐收录", upload: "上传软件" },
  en: { title: "My Love App Store", search: "Search apps, e.g. Ollama",
    sort: "Sort", score: "Recommended", rating: "Highest rated", stars: "Most popular (stars)", updated: "Recently updated", name: "Name A-Z",
    onlyOpen: "Open source only", onlyFav: "My favorites", download: "Download", copy: "Copy link", copied: "Copied",
    results: (n) => `${n} apps`, stats: (c, t, d) => `${c} curated · ${t} total · updated ${d}`,
    empty: "No apps match. Try another keyword or category.",
    foot: "Catalog only; binaries come from original authors or official stores. Verify author and signature before installing.",
    updatedNote: "Synced daily", featured: "Featured", list: "Apps",
    tierCurated: "Curated", tierFull: "All", filter: "Filter", loadMore: (n) => `Load more (${n} left)`,
    allCats: "All", expandCats: "All categories ▾", collapseCats: "Collapse ▴",
    version: "Version", updatedAt: "Updated", license: "License", source: "Source", author: "Author",
    homepage: "Homepage", repo: "Repository", history: "Versions", install: "Install", sources: "Sources",
    pre: "pre-release", noLicense: "Unspecified", openSource: "Open source", freeware: "Free",
    origDesc: "Original", origTag: "Original text", assets: "files", fav: "Favorite",
    reviews: "Reviews", good: "Positive", bad: "Negative", pinnedGood: "Top positive", pinnedBad: "Top negative",
    noReviews: "No reviews yet", noReviewsCard: "No reviews", writeReview: "Write a review",
    reviewCount: (n) => `${n} reviews`, like: "👍 Like", sourceFilter: "Source", allSources: "All sources",
    goStore: "Official store", verifyFilter: "Verification", managerFilter: "Manager",
    allLevels: "All levels", allManagers: "All managers",
    vOfficial: "1 Official", vAuthor: "2 Known author", vCommunity: "3 Community", vUnverified: "4 Unverified",
    verifyBasis: "Verification", managers: "Managers", iosRange: "iOS support", devices: "Devices",
    rootType: "Root type", needsPC: "Needs computer", compat: "Compatibility",
    tabAbout: "About", tabVersions: "Versions", tabReviews: "Reviews",
    features: "Features", audience: "For whom", platformsLabel: "Platforms",
    moreInfo: "See official homepage for details", allAssets: "All files by platform",
    changeNote: "What's new", fullNotes: "Full release notes", olderVersions: "Older versions",
    shaCopy: "Checksum", shaCopied: "Checksum copied",
    moduleRisk: "Flashing modules can brick your device: back up first and check compatibility.",
    jbRisk: "Jailbreaking risks bricking, data loss and warranty. Back up fully first.",
    appleHistory: "Apple provides only the current version.",
    storeHistory: "Historical versions are up to the official store.",
    historyNote: "Old versions come from author releases; deleted links may break.",
    storeNote: "Direct download: official developer link first, otherwise a labelled third-party store link with package name verified; official store link as fallback. iOS is limited to the App Store.",
    reviewNote: "Reviews live in GitHub Issues (login required) and sync daily. Most-liked positive/negative reviews are pinned and auto-replaced.",
    risk: "Safety: download only from official sources and verify checksums.",
    loadingFull: "Loading full catalog…", searchAllNote: "Searching all apps",
    detail: "Details", compare: "Compare", basket: "Basket", follow: "Follow", followed: "Following",
    boards: ["All","Updated today","Trending","Recently updated","Newly added","Highest rated"],
    collectionsTitle: "Collections", hotSearch: "Popular searches", localHot: "Your searches", recentBrowse: "Recently viewed",
    utilBasket: "Basket", utilFollows: "Following", utilDownloads: "Downloads", utilHealth: "Source health", utilKeys: "Shortcuts ?",
    curatedTag: "Curated", fullTag: "Full", retry: "Retry", loadFail: "Failed to load the full catalog. Check your connection and retry.",
    close: "Close", priceLabel: "Price", recentLabel: "Updated", onlyZhLabel: "Chinese description", rating4Label: "Rated 4+",
    archLabel: "Architecture", sizeLabel: "Size", exportList: "Export install list", recommend: "Recommend", upload: "Submit app" },
};
let lang = localStorage.getItem("mlas-lang") || "zh";
/* 主题模式：auto 跟随系统（默认，旧 mlas-theme 残留不再生效）/ light / dark 手动固定 */
let themeMode = ["light", "dark"].includes(localStorage.getItem("mlas-theme-mode"))
  ? localStorage.getItem("mlas-theme-mode") : "auto";
const sysTheme = () => matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
let theme = themeMode === "auto" ? sysTheme() : themeMode;
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
  if (themeMode === "auto") { theme = sysTheme(); applyChrome(); } });
let favs = new Set(JSON.parse(localStorage.getItem("mlas-favs") || "[]"));
let compareSet = new Set();
const ALTERNATIVES = [["Photoshop","GIMP"],["Illustrator","Inkscape"],["Microsoft Office","LibreOffice"],["Notion","Obsidian"],["Slack","Element"],["Zoom","Jitsi Meet"],["Dropbox","Nextcloud"],["Google 相册","Immich"],["1Password","Bitwarden"],["TeamViewer","RustDesk"],["VMware","VirtualBox"],["Premiere","Kdenlive"],["Audition","Audacity"],["Chrome","Firefox"],["Windows 媒体播放器","VLC"],["迅雷","qBittorrent"]];
let curated = [], fullItems = null, categories = [], meta = {}, reviewsData = { apps: {} };
let state = { board: "", tier: "curated", platform: "all", category: "all", q: "", sort: "score",
  onlyOpen: false, onlyFav: false, source: "all", verify: "all", manager: "all", arch: "all", size: "all", author: "",
  price: "all", recent: "all", onlyZh: false, onlyRating4: false,
  page: 1, catsExpanded: false };
const PAGE = 48;
const t = () => I18N[lang === "en" ? "en" : "zh"];
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const catLabel = (c) => (lang === "en" ? c.en : c.zh);
const platLabel = (p) => (PLAT_LABEL[p] ? (lang === "en" ? PLAT_LABEL[p].en : PLAT_LABEL[p].zh) : p);
const fmtStars = (n) => (n >= 1000 ? (n / 1000).toFixed(1).replace(/\.0$/, "") + "k" : "" + (n || 0));
const fmtSize = (n) => !n ? "" : n > 1048576 ? (n / 1048576).toFixed(1) + " MB" : Math.max(1, Math.round(n / 1024)) + " KB";
const REAL_SOURCES = new Set(["苹果 App Store","华为应用市场","小米应用商店","应用宝","Google Play","三星应用商店","微软商店","豌豆荚","酷安","应用汇","APKPure","Aptoide","Steam","Epic","GOG","itch.io"]);
const isRealApp = (it) => !!it.realApp || (it.sources || [{source: it.source}]).some((x) => REAL_SOURCES.has(x.source));
const score = (it) => Math.log10((it.stars || 0) + 10) * 10 +
  (Date.parse(it.updatedAt) > Date.now() - 180 * 864e5 ? 5 : 0) + (it.tier === "curated" ? 3 : 0) +
  (isRealApp(it) ? 14 + Math.log10((it.ratingCount || 0) + 10) * 2 : 0);
const isGame = (it) => (it.category || "").startsWith("game");
const SYNONYMS = {"代理":["clash","proxy","vpn","sing-box","v2ray"],"科学上网":["clash","proxy","vpn"],
 "翻墙":["clash","proxy"],"剪辑":["video editor","剪映","capcut"],"修图":["photo editor","gimp","醒图"],
 "下载":["downloader","yt-dlp"],"密码":["password","bitwarden","keepass"],"笔记":["notes","obsidian","joplin"],
 "去广告":["adblock","广告拦截"],"游戏":["game"],"weixin":["微信"],"zhifubao":["支付宝"],"taobao":["淘宝"],
 "bilibili":["哔哩哔哩"],"wangyiyun":["网易云音乐"],"内核":["kernel","s23 ultra","sm-s918b","三星"],"s23u":["s23 ultra","sm-s918b"],"字体":["font"],"自托管":["self-hosted","docker","家庭服务器"],"提示词":["prompt","prompts"],"rom":["lineageos","刷机"],"命令行":["cli","terminal"],"图标":["icon"],"壁纸":["wallpaper","theme"],"油猴":["userscript","tampermonkey"],"机器人":["bot"],"数据集":["dataset"],"智能家居":["home assistant","smart home"],"插件":["plugin","extension"],"shizuku":["shizuku"],"免root":["shizuku","无root"],"严选":["严选"]};
function descOf(it) {
  if (lang === "en") return it.en || (it.zh ? "Translation pending" : "");
  if (lang === "orig") return it.en || it.zh || "";
  return it.zh || it.en || "";
}
function cleanText(s) {
  return String(s || "")
    .replace(/<!--[\s\S]*?-->/g, " ").replace(/<[^>]+>/g, " ")
    .replace(/!\[[^\]]*\]\([^)]*\)/g, " ").replace(/\[([^\]]*)\]\([^)]*\)/g, "$1")
    .replace(/[#>*`_~|]{1,}/g, " ").replace(/\s+/g, " ").trim();
}
function reviewSummary(it) {
  const entry = (reviewsData.apps || {})[it.id];
  const reviews = entry ? entry.reviews : [];
  const rated = reviews.filter((r) => r.stars);
  const avg = rated.length ? (rated.reduce((a, r) => a + r.stars, 0) / rated.length) : 0;
  return { entry, reviews, count: reviews.length, avg };
}
function ratingValue(it) {
  // Young 口径：本站>=2条用本站均分，否则外部商店评分；不合并、不虚增
  const r = reviewSummary(it);
  return r.count >= 2 ? r.avg : (it.rating || 0);
}
function rateLine(it) {
  const { count, avg } = reviewSummary(it);
  const parts = [];
  if (count) parts.push(`<span class="st">★ ${avg ? avg.toFixed(1) : "-"}</span><span>${lang==="en"?"Store "+count+" reviews":"本站 "+count+"条评价"}</span>`);
  if (it.rating) parts.push(`<span class="st">★ ${Number(it.rating).toFixed(1)}</span><span>${esc(it.source)}${it.ratingCount ? " " + fmtStars(it.ratingCount) + "人评" : ""}</span>`);
  if (!parts.length) return `<div class="rate-line"><span class="no-rate">☆ ${t().noReviewsCard}</span></div>`;
  return `<div class="rate-line">${parts.join('<span class="dot">·</span>')}</div>`;
}
function iconHtml(it, cls) {
  if (it.avatar) return `<img class="avatar ${cls || ""}" src="${esc(it.avatar)}" alt="" loading="lazy"
    onerror="this.outerHTML=window.__iconFallback('${esc(it.category)}','${cls || ""}')">`;
  return iconFallback(it.category, cls);
}
window.__iconFallback = (catId, cls) => iconFallback(catId, cls);
function iconFallback(catId, cls) {
  const [c1, c2, icon] = CAT_STYLE[catId] || CAT_STYLE.other;
  return `<span class="avatar initial ${cls || ""}" style="background:linear-gradient(145deg,${c1},${c2} 58%,${c2})">
    ${svgIcon(icon)}</span>`;
}

function allItems() { return fullItems ? curated.concat(fullItems) : curated; }
let directLinks = {};
const DIRECT_ALIAS = {"优酷视频":"优酷","滴滴":"滴滴出行","QQ音乐":"QQ音乐"};
function directFor(it) {
  // APK 直链只给安卓条目；iOS 条目走 App Store（苹果系统限制）
  if (it.platforms && it.platforms.length===1 && it.platforms[0]==="ios") return null;
  if (directLinks[it.fullName]) return directLinks[it.fullName];
  if (directLinks[it.name]) return directLinks[it.name];
  const base = String(it.name||"").split(/[-–—·]/)[0].trim();
  return directLinks[base] || directLinks[DIRECT_ALIAS[base]] || null;
}
function dlBtn(it, extra) {
  const d = directFor(it);
  if (d) return `<a class="btn" href="${esc(d.url)}" target="_blank" rel="noopener" title="${esc(d.source||"直接下载")}${d.versionName?" · v"+esc(d.versionName):""}" onclick="event.stopPropagation()" data-dl="${esc(it.id)}">${btnIco("download","pink")}${t().directDl}${extra||""}</a>`;
  const iosOnly = it.platforms && it.platforms.length===1 && it.platforms[0]==="ios";
  return `<a class="btn" href="${esc(it.downloadUrl || it.repoUrl || "#")}" target="_blank" rel="noopener" onclick="event.stopPropagation()" data-dl="${esc(it.id)}">${btnIco("download","pink")}${iosOnly ? t().iosStore : it.storeEntry ? t().goStore : t().download}${extra||""}</a>`;
}
function pool() {
  if (state.q.trim()) return allItems();
  return state.tier === "full" ? allItems() : curated;
}
let fullPromise = null;
async function ensureFull() {
  if (fullItems) return true;
  if (fullPromise) return fullPromise;
  $("#resultCount").textContent = t().loadingFull;
  fullPromise = (async () => {
    try {
      const r = await fetch("data/search-index.json");
      if (!r.ok) throw new Error("HTTP " + r.status);
      const d = await r.json();
      fullItems = d.rows.map((row) => {
        const [id, name, author, desc, cat, pm, src, url, version, versionNote,
               updatedAt, stars, open, price, addedAt, srcMask] = row;
        const platforms = d.plats.filter((_, i) => pm & (1 << i));
        const sources = d.srcs.filter((_, i) => srcMask & (1 << i))
          .map((source) => ({ source, url: source === d.srcs[src] ? url : "" }));
        return { id, name, author, zh: desc, en: desc, category: d.cats[cat], platforms,
          source: d.srcs[src], sources, downloadUrl: url, repoUrl: "", version, versionNote,
          updatedAt, stars, openSource: !!open, price, addedAt, tier: "full", _slim: true,
          topics: [], install: {}, history: [] };
      });
      return true;
    } catch (e) {
      fullPromise = null;
      const el = $("#empty"); el.hidden = false;
      el.innerHTML = esc(t().loadFail) +
        ' <button class="btn" id="fullRetry" style="flex:none;padding:8px 22px">' + esc(t().retry) + "</button>";
      const b = $("#fullRetry");
      if (b) b.onclick = async () => { if (await ensureFull()) render(); };
      $("#resultCount").textContent = t().loadFail;
      return false;
    }
  })();
  return fullPromise;
}
const shardCache = {};
async function hydrate(ids) {
  // 详情/导出需要完整字段时，按分类取分片懒加载并回填
  const want = [...ids].map((id) => allItems().find((i) => i.id === id))
    .filter((i) => i && i._slim);
  const byCat = {};
  want.forEach((i) => { (byCat[i.category] = byCat[i.category] || []).push(i.id); });
  for (const cat of Object.keys(byCat)) {
    try {
      if (!shardCache[cat]) {
        const r = await fetch("data/shards/" + encodeURIComponent(cat) + ".json");
        if (!r.ok) throw new Error("HTTP " + r.status);
        shardCache[cat] = (await r.json()).items;
      }
      const map = new Map(shardCache[cat].map((i) => [i.id, i]));
      fullItems = fullItems.map((i) => map.get(i.id) || i);
    } catch (e) { /* 分片失败保留精简条目，详情仍可看基本信息 */ }
  }
}
function applyChrome() {
  document.documentElement.lang = lang === "en" ? "en" : "zh-CN";
  document.documentElement.dataset.theme = theme;
  const tb = $("#themeBtn");
  tb.innerHTML = btnIco(themeMode === "auto" ? "half" : theme === "dark" ? "sun" : "moon",
    themeMode === "auto" ? "slate" : theme === "dark" ? "amber" : "violet");
  tb.title = themeMode === "auto" ? "跟随系统（点按固定浅色）"
    : themeMode === "light" ? "浅色（点按固定深色）" : "深色（点按跟随系统）";
  tb.setAttribute("aria-label", "主题：" + tb.title);
  const fb = $("#fontBtn"); if (fb) fb.innerHTML = btnIco("type", "cyan");
  const ib = $("#iconStyleBtn"); if (ib) ib.innerHTML = btnIco("palette", "pink");
  document.querySelectorAll("[data-lang]").forEach((b) => b.classList.toggle("on", b.dataset.lang === lang));
  document.querySelectorAll("[data-tier]").forEach((b) => b.classList.toggle("on", b.dataset.tier === state.tier));
  $("#siteTitle").textContent = t().title;
  $("#stats").textContent = t().stats(meta.curatedCount || curated.length,
    meta.totalCount || curated.length, (meta.generatedAt || "").slice(0, 10));
  $("#search").placeholder = t().search;
  $("#tierCurated").textContent = `${t().tierCurated} ${meta.curatedCount || curated.length}`;
  $("#tierFull").textContent = `${t().tierFull} ${meta.totalCount || ""}`;
  $("#filterBtn").innerHTML = btnIco("filter", "violet") + t().filter + " ▾";
  $("#featuredTitle").textContent = t().featured;
  $("#listTitle").textContent = state.q.trim() ? t().searchAllNote : t().list;
  $("#sortLabel").textContent = t().sort;
  const opts = $("#sort").options;
  opts[0].textContent = t().score; opts[1].textContent = t().rating;
  opts[2].textContent = t().stars; opts[3].textContent = t().updated;
  opts[4].textContent = t().name;
  $("#onlyOpenLabel").textContent = t().onlyOpen;
  $("#onlyFavLabel").textContent = t().onlyFav;
  $("#sourceLabel").textContent = t().sourceFilter;
  $("#verifyLabel").textContent = t().verifyFilter;
  $("#managerLabel").textContent = t().managerFilter;
  $("#empty").textContent = t().empty;
  $("#footNote").textContent = t().foot;
  $("#updatedNote").textContent = `${t().updatedNote} · ${(meta.generatedAt || "").slice(0, 10)} · ${t().tierFull} ${meta.totalCount || ""}`;
  renderSourceFilter(); renderVerifyFilter(); renderManagerFilter();
  const setLab = (sel, txt) => { const el = document.querySelector(sel);
    if (el && el.firstChild) el.firstChild.textContent = txt + " "; };
  setLab("#priceFilter", ""); // select 本身无标签节点时跳过
  document.querySelectorAll(".filter-panel label").forEach((lab) => {
    const map = { priceFilter: t().priceLabel, recentFilter: t().recentLabel,
      archFilter: t().archLabel, sizeFilter: t().sizeLabel };
    const sel = lab.querySelector("select");
    if (sel && map[sel.id] && lab.firstChild) lab.firstChild.textContent = map[sel.id] + " ";
  });
  const oz = document.querySelector("#onlyZh")?.closest("label")?.querySelector("span");
  if (oz) oz.textContent = t().onlyZhLabel;
  const or4 = document.querySelector("#onlyRating4")?.closest("label")?.querySelector("span");
  if (or4) or4.textContent = t().rating4Label;
  const eb = $("#exportBtn"); if (eb) eb.innerHTML = btnIco("download", "green") + t().exportList;
  const optMap = { priceFilter: lang === "en" ? ["All prices","Free / open","Paid"] : ["全部价格","免费/开源","付费"],
    recentFilter: lang === "en" ? ["Any time","Updated <3mo","Updated <1yr"] : ["不限时间","3个月内更新","1年内更新"],
    archFilter: lang === "en" ? ["All arch","64-bit x64","ARM64","ARMv7"] : ["全部架构","64位 x64","ARM64","ARMv7"],
    sizeFilter: lang === "en" ? ["All sizes","Under 10MB","10-100MB","Over 100MB"] : ["全部大小","10MB内","10-100MB","100MB以上"] };
  Object.entries(optMap).forEach(([id, labels]) => {
    const sel = document.getElementById(id);
    if (sel) [...sel.options].forEach((o, i) => { if (labels[i]) o.textContent = labels[i]; });
  });
}
function renderFilters() {
  const base = pool();
  const platCount = (p) => p === "all" ? base.length : p === "games" ? base.filter(isGame).length
    : base.filter((i) => i.platforms.includes(p)).length;
  $("#platforms").innerHTML = PLATFORMS.filter(([p]) => p === "all" || platCount(p) > 0)
    .map(([p]) => { const pi = { all:["grid","pink"], android:["phone","green"], windows:["monitor","blue"],
      macos:["monitor","slate"], linux:["code","amber"], root:["wrench","red"], extension:["puzzle","violet"],
      ios:["phone","cyan"], jailbreak:["unlock","pink"], games:["game","orange"], kernel:["bolt","blue"] }[p] || ["grid","pink"];
    return `<button class="chip ${state.platform === p ? "on" : ""}" data-plat="${p}">${btnIco(pi[0], pi[1])}${esc(platLabel(p))}<b>${platCount(p)}</b></button>`; }).join("");
  const inPlat = base.filter((i) => state.platform === "all" ||
    (state.platform === "games" ? isGame(i) : i.platforms.includes(state.platform)));
  const catCount = (c) => inPlat.filter((i) => i.category === c).length;
  const cats = categories.filter((c) => catCount(c.id) > 0 &&
      (state.platform === "games" ? c.id.startsWith("game") : state.platform === "kernel" ? c.id.startsWith("kernel-") : !c.id.startsWith("game-") && !c.id.startsWith("kernel-")))
    .sort((a, b) => catCount(b.id) - catCount(a.id));
  const shown = state.catsExpanded ? cats : cats.slice(0, 11);
  $("#categories").innerHTML =
    `<button class="cat-tile ${state.category === "all" ? "on" : ""}" data-cat="all">
       ${catIcon("other")}<span class="cn">${t().allCats}</span><span class="cc">${inPlat.length}</span></button>` +
    shown.map((c) => `<button class="cat-tile ${state.category === c.id ? "on" : ""}" data-cat="${c.id}">
       ${catIcon(c.id)}<span class="cn">${esc(catLabel(c))}</span><span class="cc">${catCount(c.id)}</span></button>`).join("");
  const more = $("#catMore");
  more.hidden = cats.length <= 11;
  more.textContent = state.catsExpanded ? t().collapseCats : t().expandCats;
  const sc = $("#sourceChips");
  if (sc) {
    const counts = {};
    base.forEach((i) => (i.sources || [{source: i.source}]).forEach((x) => {
      if (REAL_SOURCES.has(x.source)) counts[x.source] = (counts[x.source] || 0) + 1; }));
    sc.innerHTML = Object.entries(counts).sort((a, b) => b[1] - a[1])
      .map(([src, n]) => `<button class="chip ${state.source === src ? "on" : ""}" data-src="${esc(src)}">${esc(src)}<b>${n}</b></button>`).join("");
    sc.querySelectorAll("[data-src]").forEach((b) => b.onclick = () => {
      state.source = state.source === b.dataset.src ? "all" : b.dataset.src;
      state.page = 1; render(); });
  }
  document.querySelectorAll("[data-plat]").forEach((b) => b.onclick = () => {
    state.platform = b.dataset.plat; state.category = "all"; state.page = 1; render(); });
  document.querySelectorAll("[data-cat]").forEach((b) => b.onclick = () => {
    state.category = b.dataset.cat; state.page = 1; render(); });
}
function filtered() {
  const q = state.q.trim().toLowerCase();
  const terms = q ? [q, ...(SYNONYMS[q] || [])] : [];
  const colFn = activeCollection >= 0 ? COLLECTIONS[activeCollection][4] : null;
  const list = pool().filter((i) =>
    (!colFn || colFn(i)) &&
    (state.platform === "all" || (state.platform === "games" ? isGame(i) : i.platforms.includes(state.platform))) &&
    (state.category === "all" || i.category === state.category) &&
    (!state.onlyOpen || i.openSource) &&
    (state.source === "all" || (i.sources || [{ source: i.source }]).some((s) => s.source === state.source)) &&
    (state.verify === "all" || (i.verify || "unverified") === state.verify) &&
    (state.manager === "all" || (i.managers || []).includes(state.manager)) &&
    (!state.onlyFav || favs.has(i.id)) &&
    (!state.author || i.author === state.author) &&
    (state.price === "all" || (state.price === "free"
      ? (i.openSource || /免费|Free/i.test(i.price || ""))
      : (i.price && !/免费|Free/i.test(i.price)))) &&
    (state.recent === "all" || (i.updatedAt &&
      Date.now() - Date.parse(i.updatedAt) < (+state.recent) * 864e5)) &&
    (!state.onlyZh || !!i.zh) &&
    (!state.onlyRating4 || ratingValue(i) >= 4) &&
    (state.arch === "all" || assetArchs(i).includes(state.arch)) &&
    (state.size === "all" || sizeBucket(i) === state.size) &&
    (!q || terms.some((term) => [i.name, i.fullName, i.author, i.zh, i.en,
      (categories.find((c) => c.id === i.category) || {}).zh || "",
      (categories.find((c) => c.id === i.category) || {}).en || "", ...(i.topics || [])]
      .join(" ").toLowerCase().includes(term))));
  const by = { score: (a, b) => score(b) - score(a),
    rating: (a, b) => ratingValue(b) - ratingValue(a) || reviewSummary(b).count - reviewSummary(a).count,
    stars: (a, b) => (b.stars || 0) - (a.stars || 0),
    updated: (a, b) => (b.updatedAt || "").localeCompare(a.updatedAt || ""),
    name: (a, b) => a.name.localeCompare(b.name) };
  if (q) return list.sort((x,y)=>{
    const s=(i)=>i.name.toLowerCase()===q?0:i.name.toLowerCase().startsWith(q)?1:i.name.toLowerCase().includes(q)?2:3;
    return s(x)-s(y)||score(y)-score(x);});
  if (state.board === "today") { const latest = list.reduce((m,i)=>i.updatedAt>m?i.updatedAt:m,"");
    return list.filter((i)=>i.updatedAt===latest).sort(by.updated); }
  if (state.board === "hot") return list.sort((a,b)=>score(b)-score(a));
  if (state.board === "updated") return list.sort(by.updated);
  if (state.board === "new") return list.sort((a,b)=>(b.addedAt||"").localeCompare(a.addedAt||"")||score(b)-score(a));
  if (state.board === "rated") return list.sort((a,b)=>{
    const ra=reviewSummary(a), rb=reviewSummary(b);
    const va=ra.count>=2?ra.avg:(a.rating||-1), vb=rb.count>=2?rb.avg:(b.rating||-1);
    return vb-va || rb.count-ra.count;});
  return list.sort(by[state.sort]);
}
function assetArchs(it){const s=new Set();(it.history||[]).forEach(h=>(h.assets||[]).forEach(x=>{
  const n=(x.name+" "+(x.arch||"")).toLowerCase();
  if(/arm64|aarch64/.test(n))s.add("arm64"); if(/x86_64|amd64|x64|win64/.test(n))s.add("x64");
  if(/armv7|armeabi/.test(n))s.add("armv7");}));return [...s];}
function sizeBucket(it){const a=((it.history||[])[0]||{}).assets||[]; if(!a.length)return "unknown";
  const m=Math.min(...a.map(x=>x.size||0)); return m<10485760?"s":m<104857600?"m":"l";}
function card(it) {
  const cat = categories.find((c) => c.id === it.category);
  const badges = [];
  if (cat) badges.push(`<span class="tag">${esc(catLabel(cat))}</span>`);
  badges.push(`<span class="tag plat">${esc(it.source)}</span>`);
  const _dl=directFor(it); if (_dl) badges.push(`<span class="tag trust">${esc(_dl.source||"直接下载")}</span>`);
  badges.push(`<span class="tag plat">${it.tier === "curated" ? t().curatedTag : t().fullTag}</span>`);
  if (isStrict(it)) badges.push(`<span class="tag strict">严选</span>`);
  if (it.officialMaintained) badges.push(`<span class="tag trust">✓ 官方维护</span>`);
  else if (it.verify === "official" || it.pinned) badges.push(`<span class="tag trust">✓ 官方仓库</span>`);
  else if (it.verify === "author") badges.push(`<span class="tag trust">✓ 已验证作者</span>`);
  if (it.securityCheck && it.securityCheck.apk && (it.securityCheck.apk.certSha256 || []).length)
    badges.push(`<span class="tag trust">✓ 已验签名</span>`);
  const fn = followNew(it);
  if (fn) badges.push(`<span class="tag newver">新版 ${esc(fn)} → ${esc(it.version)}</span>`);
  return `<article class="card" data-id="${esc(it.id)}">
    ${isGame(it) && it.screenshots && it.screenshots[0] ? `<img class="game-cover" src="${esc(it.screenshots[0])}" alt="" loading="lazy" onerror="this.remove()">` : ""}
    <div class="card-head">${iconHtml(it)}
      <div class="tt"><h3><a class="detail-link" title="${esc(it.name)}" href="apps/${encodeURIComponent(it.id)}/" data-detail="${esc(it.id)}">${esc(it.name)}</a></h3>
      <p class="author">${esc(it.author || "")}${it.author ? " · " : ""}${it.platforms.map(platLabel).join(" / ")}</p></div>
      <button class="fav ${favs.has(it.id) ? "on" : ""}" data-fav="${esc(it.id)}" aria-label="${t().fav}">${btnIco("heart", favs.has(it.id) ? "pink" : "slate")}</button>
    </div>
    <p class="desc">${esc(descOf(it))}</p>
    ${cardFeatHtml(it)}
    ${rateLine(it)}
    <div class="badges">${badges.slice(0, 5).join("")}
      ${lang === "zh" && !it.zh && it.en ? `<span class="tag plat">${t().origTag}</span>` : ""}</div>
    <div class="meta">
      ${it.stars ? `<span>★ ${fmtStars(it.stars)}</span>` : ""}
      ${it.version ? `<span>${esc(it.version)}</span>` : ""}
      ${it.updatedAt ? `<span>${esc(it.updatedAt)}</span>` : ""}
      ${it.price ? `<span>${esc(it.price)}</span>` : ""}
      ${it.ageRating ? `<span>${esc(it.ageRating)}</span>` : ""}
      <span title="${lang==="en"?"Completeness":"完整度"}">${[it.screenshots&&it.screenshots.length?(lang==="en"?"Screenshots":"有截图"):"",it.zh?(lang==="en"?"Chinese desc":"中文说明"):"",it.rating||reviewSummary(it).count?(lang==="en"?"Rated":"有评分"):""].filter(Boolean).join(" · ")}</span>
    </div>
    <div class="card-actions">
      ${dlBtn(it)}
      <a class="btn ghost" href="apps/${encodeURIComponent(it.id)}/" data-detail="${esc(it.id)}">${btnIco("doc","blue")}${t().detail}</a>
      <button class="btn ghost ${compareSet.has(it.id)?"on":""}" data-compare="${esc(it.id)}">${btnIco("layers","violet")}${t().compare}</button>
      <button class="btn ghost ${basket.has(it.id)?"on":""}" data-basket="${esc(it.id)}">${btnIco("box","orange")}${basket.has(it.id)?"已在篮":t().basket}</button>
      <button class="btn ghost ${follows[it.id]?"on":""}" data-follow="${esc(it.id)}">${btnIco("bell","teal")}${follows[it.id]?t().followed:t().follow}</button>
      <button class="btn ghost" data-copy="${esc(it.repoUrl || it.downloadUrl || "")}">${btnIco("copy","slate")}${t().copy}</button>
    </div>
  </article>`;
}
function bindCards(scope) {
  scope.querySelectorAll("[data-detail]").forEach((a) => a.onclick = (e) => {
    e.preventDefault(); e.stopPropagation(); openDetail(a.dataset.detail); });
  scope.querySelectorAll(".card").forEach((el) => el.onclick = (e) => {
    if (e.target.closest("a,button")) return;
    openDetail(el.dataset.id); });
  scope.querySelectorAll("[data-fav]").forEach((b) => b.onclick = (e) => {
    e.stopPropagation();
    if (favs.has(b.dataset.fav)) { favs.delete(b.dataset.fav);
      showUndo("已取消收藏", () => { favs.add(b.dataset.fav);
        localStorage.setItem("mlas-favs", JSON.stringify([...favs])); render(); }); }
    else { favs.add(b.dataset.fav);
      const fit = allItems().find((i) => i.id === b.dataset.fav);
      if (fit) maybeRatePrompt(fit); }
    localStorage.setItem("mlas-favs", JSON.stringify([...favs]));
    render();
  });
  scope.querySelectorAll("[data-compare]").forEach((b) => b.onclick = (e) => {
    e.stopPropagation();
    if (compareSet.has(b.dataset.compare)) compareSet.delete(b.dataset.compare);
    else if (compareSet.size >= 3) { alert("最多对比 3 款"); return; }
    else compareSet.add(b.dataset.compare);
    renderCompareBar(); render(); });
  scope.querySelectorAll("[data-copy]").forEach((b) => b.onclick = (e) => {
    e.stopPropagation(); copyText(b.dataset.copy, b); });
  scope.querySelectorAll("[data-basket]").forEach((b) => b.onclick = (e) => {
    e.stopPropagation();
    if (basket.has(b.dataset.basket)) { basket.delete(b.dataset.basket);
      showUndo("已移出收集篮", () => { basket.add(b.dataset.basket); saveBasket(); render(); }); }
    else basket.add(b.dataset.basket);
    saveBasket(); render(); });
  scope.querySelectorAll("[data-follow]").forEach((b) => b.onclick = (e) => {
    e.stopPropagation();
    const it = allItems().find((i) => i.id === b.dataset.follow);
    if (follows[b.dataset.follow]) { const old = follows[b.dataset.follow];
      delete follows[b.dataset.follow];
      showUndo("已取消关注", () => { follows[b.dataset.follow] = old; saveFollows(); render(); }); }
    else if (it) follows[it.id] = { version: it.version || "", name: it.name };
    saveFollows(); render(); });
  scope.querySelectorAll("[data-dl]").forEach((a) => a.onclick = (e) => {
    e.stopPropagation();
    recordDownload(allItems().find((i) => i.id === a.dataset.dl), a.href); });
}
function render() {
  const ae = document.activeElement;
  const focusKey = ae && ae.dataset
    ? (ae.dataset.detail || ae.dataset.fav || ae.dataset.compare || ae.dataset.basket ||
       ae.dataset.follow || ae.dataset.plat || ae.dataset.cat || ae.dataset.board || "") : "";
  const focusAttr = ae && ae.dataset
    ? ["detail","fav","compare","basket","follow","plat","cat","board"].find((k) => ae.dataset[k]) : "";
  applyChrome();
  renderFilters();
  const list = filtered();
  const show = list.slice(0, state.page * PAGE);
  $("#resultCount").textContent = t().results(list.length);
  const live = $("#liveStatus"); if (live) live.textContent = t().results(list.length);
  $("#grid").innerHTML = show.map(card).join("");
  bindCards($("#grid"));
  $("#empty").hidden = list.length > 0;
  const more = $("#loadMore");
  more.hidden = show.length >= list.length;
  more.textContent = t().loadMore(list.length - show.length);
  renderBoardsCollections(); renderHotRecent(); renderUtility();
  const isDefault = !state.q.trim() && state.tier === "curated" && state.platform === "all" &&
    state.category === "all" && state.source === "all" && !state.onlyFav;
  $("#featuredWrap").hidden = !isDefault;
  const hotWrap = $("#hotAppsWrap");
  if (hotWrap) {
    hotWrap.hidden = !isDefault;
    if (isDefault) {
      const hot = curated.filter((i) => isRealApp(i) && !i.discontinued)
        .sort((a, b) => (b.ratingCount || 0) - (a.ratingCount || 0) || score(b) - score(a)).slice(0, 12);
      $("#hotApps").innerHTML = hot.map(card).join("");
      bindCards($("#hotApps"));
    }
  }
  if (isDefault) {
    const top = curated.filter((i) => !i.pinned).sort((a, b) => score(b) - score(a)).slice(0, 12);
    $("#featured").innerHTML = top.map(card).join("");
    bindCards($("#featured"));
  }
  if (focusAttr && focusKey && document.activeElement === document.body) {
    const el = document.querySelector(`[data-${focusAttr}="${CSS.escape(focusKey)}"]`);
    if (el) el.focus({ preventScroll: true });
  }
}
function weeklyPicks() {
  // 每周精选：严选/评分/星标综合排序后按 ISO 周轮换取 12 款，规则公开不造假
  const now = new Date();
  const week = Math.floor((now - new Date(now.getFullYear(), 0, 1)) / (7 * 864e5));
  const ranked = curated.filter((i) => !i.pinned)
    .sort((a, b) => (isStrict(b) - isStrict(a)) || ratingValue(b) - ratingValue(a) || score(b) - score(a));
  if (!ranked.length) return new Set();
  const off = (week * 12) % ranked.length;
  return new Set([...ranked.slice(off), ...ranked.slice(0, off)].slice(0, 12).map((i) => i.id));
}
let weeklySet = null;
const COLLECTIONS = [
  ["本周精选", "严选高分轮换", "#f9a8c9,#e75480 60%,#c2185b", "spark", (i) => (weeklySet || (weeklySet = weeklyPicks())).has(i.id)],
  ["装机必备", "新机先装", "#f9a8c9,#e75480 60%,#c2185b", "box", (i) => ["system","files","browser","download"].includes(i.category)],
  ["隐私工具", "密码与加密", "#5eead4,#0d9488 60%,#0f766e", "shield", (i) => i.category === "security"],
  ["Root玩家", "模块分级", "#fca5a5,#dc2626 60%,#991b1b", "wrench", (i) => i.platforms.includes("root")],
  ["iOS越狱", "工具插件源", "#c4b5fd,#7c3aed 60%,#5b21b6", "unlock", (i) => i.platforms.includes("jailbreak")],
  ["热门游戏", "精选游戏", "#f9a8c9,#e75480 60%,#c2185b", "game", (i) => isGame(i)],
  ["免费游戏", "免费畅玩", "#ff9a3d,#e65100 55%,#c2185b", "game", (i) => isGame(i) && (!i.price || /免费|Free/i.test(i.price))],
  ["AI 工具", "本地大模型等", "#c4b5fd,#7c3aed 60%,#5b21b6", "spark", (i) => i.category === "ai"],
  ["开源替代", "替代闭源软件", "#86efac,#16a34a 60%,#15803d", "sync", (i) => ALTERNATIVES.some(([,alt]) => i.name.toLowerCase().includes(alt.toLowerCase()))],
  ["命令行工具", "终端效率", "#5eead4,#0f766e 60%,#134e4a", "code", (i) => i.category === "cli"],
  ["自托管服务", "家庭服务器装这些", "#fdba74,#ea580c 60%,#9a3412", "home", (i) => i.category === "selfhost"],
  ["AI模型与提示词", "模型权重与提示词", "#c4b5fd,#7c3aed 60%,#5b21b6", "spark", (i) => i.category === "ai-model"],
  ["字体", "编程与中文字体", "#fcd34d,#d97706 60%,#b45309", "note", (i) => i.category === "font"],
  ["图标包", "图标库与图标主题", "#f9a8c9,#db2777 60%,#9d174d", "palette", (i) => i.category === "iconpack"],
  ["主题壁纸", "配色主题与美化", "#e9d5ff,#9333ea 60%,#6b21a8", "palette", (i) => i.category === "theme"],
  ["用户脚本", "油猴脚本与管理器", "#fcd34d,#ca8a04 60%,#854d0e", "code", (i) => i.category === "userscript"],
  ["插件扩展", "VS Code / Obsidian 插件", "#a5b4fc,#6366f1 60%,#4338ca", "layers", (i) => i.category === "plugin"],
  ["机器人Bot", "聊天机器人框架", "#67e8f9,#0891b2 60%,#155e75", "chat", (i) => i.category === "bot"],
  ["脚本工具", "Shell 与终端脚本", "#86efac,#65a30d 60%,#3f6212", "bolt", (i) => i.category === "script"],
  ["配置模板", "dotfiles 与项目模板", "#fcd34d,#b45309 60%,#78350f", "gear", (i) => i.category === "config"],
  ["教程合集", "Awesome 与学习资源", "#fde68a,#ca8a04 60%,#854d0e", "book", (i) => i.category === "awesome"],
  ["ROM固件", "第三方安卓系统", "#fca5a5,#dc2626 60%,#991b1b", "layers", (i) => i.category === "rom"],
  ["Recovery恢复", "TWRP 等刷机恢复", "#fdba74,#ea580c 60%,#9a3412", "shield", (i) => i.category === "recovery"],
  ["开发库框架", "知名框架与库", "#7dd3fc,#1e88e5 60%,#1565c0", "db", (i) => i.category === "library"],
  ["数据集", "公开数据资源", "#5eead4,#0d9488 60%,#0f766e", "db", (i) => i.category === "dataset"],
  ["智能家居", "Home Assistant 生态", "#86efac,#16a34a 60%,#15803d", "home", (i) => i.category === "smarthome"],
  ["限免活动", "免费与限免官方入口", "#fcd34d,#ca8a04 60%,#854d0e", "download", (i) => /免费|Free/i.test(i.price||"") || i.source==="Epic"],
  ["Shizuku专区", "免 Root 玩机应用", "#7dd3fc,#0284c7 60%,#075985", "bolt", (i) => i.category === "shizuku"],
  ["严选", "官方仓库+活跃+检测通过", "#f9a8c9,#e75480 60%,#c2185b", "shield", (i) => isStrict(i)],
  ["手机内核", "按品牌型号分板块", "#7dd3fc,#1e88e5 60%,#1565c0", "bolt", (i) => i.platforms.includes("kernel")],
];
const COLLECTIONS_EN = [["Weekly picks","Strict & top-rated, rotates weekly"],["Essentials","Install these first"],["Privacy tools","Passwords & encryption"],["Root players","Modules by verification tier"],["iOS jailbreak","Tools & tweak repos"],["Popular games","Curated games"],["Free games","Free to play"],["AI tools","Local LLMs & more"],["Open alternatives","Replace closed-source staples"],["CLI tools","Terminal productivity"],["Self-hosted","Home server picks"],["AI models & prompts","Weights & prompts"],["Fonts","Coding & CJK fonts"],["Icon packs","Icon libraries & themes"],["Themes & wallpapers","Colors & customization"],["Userscripts","Tampermonkey & scripts"],["Plugins","VS Code / Obsidian"],["Bots","Chatbot frameworks"],["Script tools","Shell & terminal scripts"],["Config templates","dotfiles & starters"],["Tutorials","Awesome lists & learning"],["ROM firmware","Custom Android systems"],["Recovery","TWRP & flashing"],["Libraries","Well-known frameworks"],["Datasets","Public data"],["Smart home","Home Assistant ecosystem"],["Free & deals","Official free entries"],["Shizuku zone","No-root power apps"],["Strict picks","Official + active + checked"],["Phone kernels","By brand & model"]];
let activeCollection = -1, colExpanded = false;
function renderBoardsCollections() {
  const boardIds = ["", "today", "hot", "updated", "new", "rated"];
  const boards = boardIds.map((id, i) => [id, t().boards[i]]);
  const boardIco = [["grid","pink"],["bolt","amber"],["flame","orange"],["sync","teal"],["spark","violet"],["star","amber"]];
  $("#boards").innerHTML = boards.map(([id, label], i) =>
    `<button data-board="${id}" class="${state.board === id ? "on" : ""}">${btnIco(boardIco[i][0], boardIco[i][1])}${label}</button>`).join("");
  document.querySelectorAll("[data-board]").forEach((b) => b.onclick = () => {
    state.board = b.dataset.board; state.page = 1; render(); });
  $("#collectionsWrap").hidden = false;
  const ct = document.querySelector("#collectionsWrap .section-title");
  if (ct) ct.textContent = t().collectionsTitle;
  const colCards = COLLECTIONS.map(([name, sub, grad, icon], idx) => {
    const n = curated.filter(COLLECTIONS[idx][4]).length;
    if (!n) return "";
    const [nm, sb] = lang === "en" ? (COLLECTIONS_EN[idx] || [name, sub]) : [name, sub];
    return `<button class="collection ${activeCollection===idx?"on":""}" data-col="${idx}">
      <span class="col-ico" style="background:linear-gradient(145deg,${grad})">${svgIcon(icon)}</span>
      <span class="col-txt"><b>${nm}</b><small>${sb}</small></span>
      <span class="col-count">${n}</span></button>`;
  }).filter(Boolean);
  const COL_SHOW = 10;
  $("#collections").innerHTML =
    (colExpanded || activeCollection >= COL_SHOW ? colCards : colCards.slice(0, COL_SHOW)).join("") +
    (colCards.length > COL_SHOW
      ? `<button class="col-more" id="colMore">${colExpanded
          ? (lang === "en" ? "Show less ▴" : "收起专题 ▴")
          : (lang === "en" ? `All ${colCards.length} collections ▾` : `全部 ${colCards.length} 个专题 ▾`)}</button>`
      : "");
  const cm = $("#colMore");
  if (cm) cm.onclick = () => { colExpanded = !colExpanded; renderBoardsCollections(); };
  document.querySelectorAll("[data-col]").forEach((b) => b.onclick = () => {
    const idx = +b.dataset.col;
    activeCollection = activeCollection === idx ? -1 : idx;
    state.page = 1; render();
    document.querySelector("#listTitle").scrollIntoView({ behavior: "smooth" });
  });
}
async function copyText(text, btn, doneText) {
  try { await navigator.clipboard.writeText(text); } catch { prompt("", text); return; }
  if (btn) { const old = btn.innerHTML; btn.textContent = doneText || t().copied;
    setTimeout(() => btn.innerHTML = old, 1200); }
}

/* ---- 详情页 ---- */
let detailTab = "about", reviewTab = "good";
function assetLabel(a) {
  const n = a.name.toLowerCase();
  const arch = /arm64|aarch64/.test(n) ? "ARM64" : /armv7|armeabi/.test(n) ? "ARMv7"
    : /x86_64|amd64|x64|win64/.test(n) ? "64位" : /i386|i686|x86|win32/.test(n) ? "32位"
    : /universal/.test(n) ? "通用" : (a.arch || "");
  if (/\.apk$/.test(n)) return [`安卓安装包${arch ? " · " + arch : ""}`, "android"];
  if (/\.(exe|msi|msix)$/.test(n)) return [`Windows ${arch || ""}安装包`.replace("  ", " "), "windows"];
  if (/\.(dmg|pkg)$/.test(n)) return [/arm64|aarch64|apple.?silicon/.test(n)
    ? "macOS · 苹果 M 系列芯片" : /x64|intel/.test(n) ? "macOS · Intel 芯片" : "macOS 安装包", "macos"];
  if (/\.deb$/.test(n)) return [`Linux deb 包${arch ? " · " + arch : ""}`, "linux"];
  if (/\.rpm$/.test(n)) return [`Linux rpm 包${arch ? " · " + arch : ""}`, "linux"];
  if (/\.appimage$/.test(n)) return [`Linux AppImage${arch ? " · " + arch : ""}`, "linux"];
  if (/\.(ipa|tipa)$/.test(n)) return ["iOS 安装包", "ios"];
  if (/\.(zip|7z|tar\.gz|tgz|tar\.xz)$/.test(n)) {
    const plat = /win/.test(n) ? "windows" : /mac|darwin/.test(n) ? "macos"
      : /linux/.test(n) ? "linux" : /android/.test(n) ? "android" : "other";
    return [`${plat === "other" ? "压缩包" : platLabel(plat) + " 压缩包"}${arch ? " · " + arch : ""}`, plat];
  }
  return ["安装文件", "other"];
}
function detectPlatform() {
  const ua = navigator.userAgent || "";
  if (/Android/i.test(ua)) return "android";
  if (/iPhone|iPad/i.test(ua)) return "ios";
  if (/Macintosh|Mac OS/i.test(ua)) return "macos";
  if (/Windows/i.test(ua)) return "windows";
  if (/Linux/i.test(ua)) return "linux";
  return "windows";
}
function recommendAsset(it) {
  const rel = (it.history || [])[0];
  if (!rel || !rel.assets.length) return null;
  const want = state.platform !== "all" ? state.platform : detectPlatform();
  const scored = rel.assets.map((a) => {
    const [label, plat] = assetLabel(a);
    let s = plat === want ? 100 : 0;
    if (/\.exe$|\.msi$|\.dmg$|\.apk$/.test(a.name.toLowerCase())) s += 20;
    if (/x64|amd64|arm64/.test(a.name.toLowerCase())) s += 5;
    if (/portable|setup|installer/.test(a.name.toLowerCase())) s += 3;
    return { a, label, plat, s };
  }).sort((x, y) => y.s - x.s);
  return scored[0].s > 0 ? scored[0] : null;
}
function installCmds(it) {
  const map = {
    winget: (v) => `winget install ${v}`, brew: (v) => `brew install --cask ${v}`,
    brewFormula: (v) => `brew install ${v}`, scoop: (v) => `scoop install ${v}`,
    flatpak: (v) => `flatpak install flathub ${v}`,
  };
  return Object.entries(it.install || {}).filter(([k]) => map[k])
    .map(([k, v]) => `<div class="install-cmd"><span>${esc(map[k](v))}</span>
      <button data-cmd="${esc(map[k](v))}">${t().copy}</button></div>`).join("");
}
function featuresOf(it) {
  if (it.features && it.features.length) return it.features;
  const cat = categories.find((c) => c.id === it.category);
  const feats = [];
  if (descOf(it)) feats.push(descOf(it));
  if (cat) feats.push(`${catLabel(cat)}类软件，来源：${it.source}`);
  feats.push(`适用平台：${it.platforms.map(platLabel).join(" / ")}`);
  if (it.openSource) feats.push("开源软件，可查看源码");
  return feats.slice(0, 5);
}
function cardFeatHtml(it) {
  // 卡片功能特点：优先真实功能列表，其次从中文介绍后半句提炼，不编造
  let feats = (it.features || []).slice(0, 3);
  if (!feats.length && lang === "zh" && it.zh) {
    const parts = it.zh.replace(/。$/, "").split(/[，,；;]/).map((x) => x.trim()).filter(Boolean);
    if (parts.length > 1) feats = parts.slice(1, 4).filter((x) => x.length <= 24);
  }
  if (!feats.length && it.audience) feats = ["适合：" + it.audience];
  if (!feats.length) return "";
  return `<p class="card-feat"><b>${lang === "en" ? "Features" : "功能特点"}：</b>${esc(feats.join(" · "))}</p>`;
}
function usageHtml(it) {
  // 使用方法：安装步骤按类型/平台/来源的真实通用流程；软件专属操作
  // 只用已有功能/适合人群资料，没有就如实标注并给官方说明入口，不编造。
  const plats = it.platforms || [];
  const d = directFor(it);
  const steps = [];
  if (it.discontinued) {
    steps.push("该商店已停运，本站仅作历史归档，不提供下载，也没有使用方法。");
  } else if (it.type === "module") {
    steps.push("点下方下载键下模块压缩包（不要解压）。");
    steps.push(`打开${it.managers && it.managers.length ? it.managers.join(" / ") : "Magisk / KernelSU / APatch"}管理器，进「模块」页选「从本地安装」选这个压缩包。`);
    steps.push("刷入后重启手机，再按模块自己的说明开启功能；刷前先备份，确认与机型和系统版本兼容。");
  } else if ((it.category || "").startsWith("kernel-")) {
    steps.push("只适用于本板块标注的机型，型号不对千万别刷，会变砖。");
    steps.push("先备份原厂 boot 和 init_boot，再按仓库发布页的说明刷入；具体步骤以仓库说明为准。");
  } else if (it.type === "jailbreak") {
    steps.push("先核对支持的 iOS 版本和设备（见下方兼容说明），不在范围内不要试。");
    steps.push("从官方来源下载工具，按官方说明操作；先完整备份，越狱有变砖、丢数据和失去保修的风险。");
  } else if (it.type === "vscode-extension") {
    steps.push("在 VS Code 左侧扩展市场搜索这个名字点安装；或下载 .vsix 文件后在扩展页选「从 VSIX 安装」。");
  } else if (it.type === "obsidian-plugin") {
    steps.push("在 Obsidian 设置的「第三方插件」里浏览社区插件，搜索这个名字安装并启用。");
  } else if (plats.includes("ios") && !plats.includes("android")) {
    steps.push("点下方「App Store下载」跳到苹果官方商店获取（iOS 系统限制，不能直接下安装包）。");
    steps.push("装好打开，按应用内提示登录或开始使用。");
  } else if (it.storeEntry) {
    if (d) steps.push(`点下方「直接下载」下安装包（来源：${d.source || "直接下载"}${d.sourceType === "thirdparty" ? "，第三方直链，安装前核对签名" : ""}）。`);
    else steps.push("点下方按钮去官方商店安装（该应用官网未公开直链，核实不到就不给假链接）。");
    steps.push("下载完点安装包安装；系统拦「未知来源」时，只给浏览器或文件管理器开这一次安装权限。");
    steps.push("装好打开，按应用内提示登录或开始使用。");
  } else if (plats.includes("android")) {
    steps.push("点下方下载键下安卓安装包（.apk），详情「版本」页有全部文件可选。");
    steps.push("下载完点安装包安装；系统拦「未知来源」时，只给浏览器或文件管理器开这一次安装权限。");
    steps.push("装好打开，按应用内提示开始使用。");
  } else if (installCmds(it)) {
    steps.push("可以用下方「安装方式」里的命令一键安装，也可以点下载键下对应系统的安装包手动装。");
    steps.push("装好后从开始菜单/启动台打开使用；命令行工具在终端里敲命令运行，命令见官方说明。");
  } else {
    steps.push("点下方下载键，按你的系统选对应安装包（详情「版本」页有按平台分组的全部文件）。");
    steps.push("安装包双击安装，压缩包解压后运行里面的程序；装好打开即可使用。");
  }
  const feats = (it.features && it.features.length) ? it.features : null;
  const useLine = feats
    ? `主要功能：${feats.join("；")}。${it.audience ? "适合：" + it.audience + "。" : ""}`
    : (it.audience ? `适合：${it.audience}。` : "");
  const official = it.homepage || it.repoUrl;
  const noDetail = !feats && !it.audience;
  return `<div class="usage"><h4>使用方法</h4>
    <ol>${steps.map((x) => `<li>${esc(x)}</li>`).join("")}</ol>
    ${useLine ? `<p>${esc(useLine)}</p>` : ""}
    ${noDetail ? `<p class="usage-note">该软件暂无详细操作说明（来源未提供，不编造），功能见上方介绍${official ? `，详细教程见<a href="${esc(official)}" target="_blank" rel="noopener">官方说明</a>` : ""}。</p>`
      : official ? `<p class="usage-note">安装步骤为该平台通用流程，软件专属操作以<a href="${esc(official)}" target="_blank" rel="noopener">官方说明</a>为准。</p>` : ""}
  </div>`;
}
function changeSummary(rel) {
  const text = cleanText(rel.notes);
  if (!text) return "";
  const parts = text.split(/(?<=[。！？.!?])\s+/).filter((x) => x.length > 4);
  return parts.slice(0, 2).join(" ").slice(0, 220);
}
function assetRow(a) {
  const [label] = assetLabel(a);
  return `<div class="asset"><div class="lab"><b>${esc(label)}</b>
      <span class="fn">${esc(a.name)}</span></div>
    <span class="sz">${fmtSize(a.size)}</span>
    ${a.sha256 ? `<button class="sha-btn" data-sha="${esc(a.sha256)}">${t().shaCopy}</button>` : ""}
    <button class="sha-btn" data-qr="${esc(a.url)}">扫码</button>
    <a class="dl" href="${esc(a.url)}" target="_blank" rel="noopener" data-dl-url="${esc(a.url)}">${t().download}</a></div>`;
}
function versionsHtml(it) {
  if (it.discontinued) return `<p class="risk">【已停运】该商店已停止服务，本站仅作历史归档记录，不提供下载。</p>`;
  if (it.storeEntry) {
    const hist = it.history || [];
    const rows = hist.map((r) => `<div class="rel"><div class="rel-head"><b>${esc(r.version || "")}</b>
      <time>${esc(r.date || r.snapshotAt || "")}</time>${r.size ? `<span class="tag plat">${fmtSize(r.size)}</span>` : ""}
      ${r.source ? `<span class="tag plat">${esc(r.source)}</span>` : ""}</div>
      ${r.notes ? `<p class="change">${esc(cleanText(r.notes))}</p>` : ""}</div>`).join("");
    const _d=directFor(it);
    const _dn=_d?`当前下载：<b>${esc(_d.source||"直接下载")}</b>${_d.versionName?" · 版本 "+esc(_d.versionName):""}${_d.size?" · "+fmtSize(_d.size):""}${_d.sourceType==="thirdparty"?"。第三方直链非开发者官网，包名已核对一致，安装前请核对签名；链接每日复核，失效自动降回官方商店链接。":"。"}<br>`:"";
    return `<p class="risk">${_dn}${t().storeNote}<br>历史记录自收录日起积累，旧版下载以官方商店为准，不提供历史安装包。</p>` +
      (rows ? `<h4 style="margin:12px 0 6px;font-size:14px">版本历史（快照积累 ${hist.length} 条）</h4>${rows}` : "");
  }
  const history = it.history || [];
  if (!history.length) return `<p class="risk">${t().historyNote}</p>`;
  const relHtml = (rel, open) => {
    const groups = {};
    rel.assets.forEach((a) => { const [, plat] = assetLabel(a);
      (groups[plat] = groups[plat] || []).push(a); });
    const groupHtml = Object.entries(groups).map(([plat, assets]) =>
      `<details class="asset-group" ${open && Object.keys(groups).length <= 2 ? "open" : ""}>
        <summary>${esc(plat === "other" ? "其它文件" : platLabel(plat))}（${assets.length}）</summary>
        ${assets.map(assetRow).join("")}</details>`).join("");
    const summary = changeSummary(rel);
    return `<div class="rel">
      <div class="rel-head"><b>${esc(rel.version)}</b><time>${esc(rel.date)}</time>
      ${rel.prerelease ? `<span class="tag">${t().pre}</span>` : ""}
      <span class="tag plat">${rel.assets.length} ${t().assets}</span></div>
      ${summary ? `<p class="change"><b>${t().changeNote}：</b>${esc(summary)}</p>` : ""}
      ${rel.notes && cleanText(rel.notes).length > summary.length + 20
        ? `<details class="fold"><summary>${t().fullNotes}</summary>
           <p class="notes">${esc(cleanText(rel.notes))}</p></details>` : ""}
      <h4 style="margin:12px 0 2px;font-size:14px">${t().allAssets}</h4>${groupHtml}
    </div>`;
  };
  return `<p class="review-note">${t().historyNote}</p>` + relHtml(history[0], true) +
    (history.length > 1
      ? `<details class="fold"><summary>${t().olderVersions}（${history.length - 1}）</summary>
         <div style="margin-top:10px">${history.slice(1).map((r) => relHtml(r, false)).join("")}</div></details>`
      : "");
}
function aboutHtml(it) {
  const cat = categories.find((c) => c.id === it.category);
  const srcRows = (it.sources || [{ source: it.source, url: it.downloadUrl, packageId: it.fullName }])
    .map((s) => `<div class="src-row"><b>${esc(s.source)}</b>
      <span class="pkg">${esc(s.packageId || "")}</span>
      ${s.url ? `<a href="${esc(s.url)}" target="_blank" rel="noopener">${t().download} →</a>` : ""}</div>`).join("");
  return `
    ${it.screenshots && it.screenshots.length
      ? `<div class="shots">${it.screenshots.map((u) => `<img src="${esc(u)}" alt="" loading="lazy">`).join("")}</div>` : ""}
    <h4>${t().features}</h4>
    <ul class="d-features">${featuresOf(it).map((f) => `<li>${esc(f)}</li>`).join("")}</ul>
    ${it.audience ? `<p class="d-audience"><b>${t().audience}：</b>${esc(it.audience)}</p>` : ""}
    <p class="full-desc">${esc(descOf(it))}</p>
    ${lang === "zh" && it.zh && it.en ? `<p class="orig-desc">${t().origDesc}：${esc(cleanText(it.en))}</p>` : ""}
    ${!it.features && it.homepage ? `<p class="orig-desc">${t().moreInfo}：<a href="${esc(it.homepage)}" target="_blank" rel="noopener">${esc(it.homepage)}</a></p>` : ""}
    ${sourceCompareHtml(it)}
    <h4>${t().sources}</h4>${srcRows}
    ${permissionsHtml(it)}
    ${installCmds(it) ? `<h4>${t().install}</h4>${installCmds(it)}` : ""}
    ${it.type === "module" ? `<p class="risk">⚠️ ${t().moduleRisk}</p>` : ""}
    ${it.type === "jailbreak" ? `<p class="risk">⚠️ ${t().jbRisk}</p>` : ""}
    ${trustHtml(it)}
    ${similarHtml(it)}
    <p class="risk">${t().risk}</p>`;
}
const ANTI_LABEL = { Ads: "含广告", Tracking: "含追踪", NonFreeNet: "依赖闭源服务",
  NonFreeDep: "依赖闭源组件", NonFreeAdd: "含闭源附加内容", UpstreamNonFree: "上游非自由",
  KnownVuln: "已知漏洞", NoSourceSince: "源码已停止公开", DisabledAlgorithm: "使用弱加密" };
function trustHtml(it) {
  const badges = [];
  if (it.verify === "official" || it.pinned) badges.push("✓ 官方仓库");
  else if (it.verify === "author") badges.push("✓ 已验证作者");
  else if (it.verify === "community") badges.push("社区常用");
  const age = it.updatedAt ? (Date.now() - Date.parse(it.updatedAt)) / 864e5 : null;
  if (age !== null && age < 180) badges.push("✓ 持续维护中");
  if (age !== null && age > 730) badges.push('<span class="warn">⚠ 已停更超过2年</span>');
  badges.push("来源：" + (it.sources || [{ source: it.source }]).map((x) => x.source).join(" / "));
  const anti = (it.antiFeatures || []).map((a) => ANTI_LABEL[a] || a);
  if (it.price && !/免费|Free/i.test(it.price)) anti.push("需付费 " + it.price);
  return `<h4>信任与提示</h4><div class="trust">${badges.map((b) =>
    b.startsWith("<") ? b : `<span>${esc(b)}</span>`).join("")}
    ${anti.map((a) => `<span class="warn">⚠ ${esc(a)}</span>`).join("")}</div>
    ${it.verifyNote ? `<p class="orig-desc">${esc(it.verifyNote)}</p>` : ""}`;
}
function similarHtml(it) {
  const sim = allItems().filter((i) => i.id !== it.id && i.category === it.category)
    .sort((a, b) => score(b) - score(a)).slice(0, 8);
  const sameAuthor = it.author ? allItems().filter((i) => i.id !== it.id && i.author === it.author).slice(0, 8) : [];
  const row = (title, list) => list.length ? `<h4>${title}</h4>
    <div class="sim-row">${list.map(card).join("")}</div>` : "";
  setTimeout(() => { const d = $("#drawer"); if (d) bindCards(d); }, 0);
  return row("相似软件", sim) + row("同一作者的其他软件", sameAuthor);
}
let lastFocus = null;
async function openDetail(id) {
  let it = allItems().find((i) => i.id === id);
  if (it && it._slim) { await hydrate([id]); it = allItems().find((i) => i.id === id) || it; }
  if (!it) return;
  if ($("#drawerWrap").hidden) lastFocus = document.activeElement;
  detailTab = "about"; reviewTab = "good";
  const cat = categories.find((c) => c.id === it.category);
  const { entry, count, avg } = reviewSummary(it);
  const rec = recommendAsset(it);
  const kv = [
    it.version ? [t().version, it.version] : (it.versionNote ? [t().version, it.versionNote] : null),
    it.updatedAt ? [t().updatedAt, it.updatedAt] : null,
    it.license ? [t().license, it.license] : null,
    [t().source, it.source],
    it.stars ? ["★", fmtStars(it.stars)] : null,
    it.verify ? [t().verifyBasis, verifyLabel(it.verify)] : null,
    it.managers ? [t().managers, it.managers.join(" / ")] : null,
    it.iosRange ? [t().iosRange, it.iosRange] : null,
    it.devices ? [t().devices, it.devices] : null,
    it.rootType ? [t().rootType, it.rootType] : null,
    it.needsPC ? [t().needsPC, it.needsPC] : null,
    it.compat ? [t().compat, it.compat] : null,
    it.fileSize ? ["大小", fmtSize(it.fileSize)] : null,
    it.minOs ? ["系统要求", "iOS " + it.minOs + " 以上"] : null,
    assetArchs(it).length ? ["架构", assetArchs(it).join(" / ").replace("x64","64位").replace("arm64","ARM64")] : null,
    it.ageRating ? ["年龄分级", it.ageRating] : null,
    it.price ? ["价格", it.price] : null,
  ].filter(Boolean);
  const pinnedGood = entry ? pickPinned(entry.reviews, "good") : null;
  const pinnedBad = entry ? pickPinned(entry.reviews, "bad") : null;
  const pinMini = (r, label) => r ? `<div class="pin-mini"><b>${label} · 👍 ${r.likes}</b>
    ${esc(r.text.slice(0, 90))}${r.text.length > 90 ? "…" : ""}</div>` : "";
  $("#drawer").innerHTML = `
    <button class="close" id="drawerClose" aria-label="${t().close}">${btnIco("x","red")}</button>
    <div class="d-head">${iconHtml(it)}
      <div><h2>${esc(it.name)}</h2>
      <p class="author">${it.author ? `<button class="author-link" id="authorBtn">${esc(it.author)}</button>` : ""}${it.author ? " · " : ""}${esc(it.fullName || "")}</p>
      <div class="badges" style="margin-top:7px">
        ${cat ? `<span class="tag">${esc(catLabel(cat))}</span>` : ""}
        <span class="tag plat">${it.platforms.map(platLabel).join(" / ")}</span>
        ${it.openSource ? `<span class="tag plat">${t().openSource}</span>` : ""}
        ${isStrict(it) ? `<span class="tag strict" title="严选口径：官方仓库+近2年更新+中文说明+检测通过/验证等级高">严选</span>` : ""}
        ${followNew(it) ? `<span class="tag newver">新版 ${esc(follows[it.id].version)} → ${esc(it.version)}</span>` : ""}
      </div></div>
    </div>
    <p class="d-purpose">${esc(descOf(it))}</p>
    ${usageHtml(it)}
    ${(()=>{const alt=ALTERNATIVES.find(([,x])=>it.name.toLowerCase().includes(x.toLowerCase()));
      return alt?`<p class="alt-note">开源替代：可替代 ${esc(alt[0])}（人工核实对照）</p>`:"";})()}
    <div class="kv-line">${kv.map(([k, v]) => `<span>${esc(k)} <b>${esc(v)}</b></span>`).join("")}</div>
    <div class="d-actions">
      ${rec
        ? `<a class="btn" href="${esc(rec.a.url)}" target="_blank" rel="noopener">${btnIco("download","pink")}${t().download} ${esc(rec.label)}${it.version ? " · " + esc(it.version) : ""}</a>`
        : dlBtn(it, it.version && !it.storeEntry ? " " + esc(it.version) : "")}
      ${it.repoUrl ? `<a class="btn ghost" href="${esc(it.repoUrl)}" target="_blank" rel="noopener">${btnIco("code","slate")}${t().repo}</a>` : ""}
      ${it.homepage ? `<a class="btn ghost" href="${esc(it.homepage)}" target="_blank" rel="noopener">${btnIco("globe","blue")}${t().homepage}</a>` : ""}
      <button class="btn ghost" id="qrBtn">${btnIco("qr","cyan")}扫码装机</button>
      <button class="btn ghost ${basket.has(it.id)?"on":""}" id="basketBtn">${btnIco("box","orange")}${basket.has(it.id)?"已在收集篮":"收集篮"}</button>
      <button class="btn ghost ${follows[it.id]?"on":""}" id="followBtn">${btnIco("bell","teal")}${follows[it.id]?"已关注":"关注更新"}</button>
      <button class="btn ghost" id="shareTextBtn">${btnIco("copy","violet")}复制文案</button>
      <button class="btn ghost" id="shareBtn">${btnIco("share","blue")}分享</button>
      <button class="btn ghost" id="favGroupBtn">${btnIco("heart","pink")}收藏分组</button>
      ${it.funding ? `<a class="btn ghost" href="${esc(it.funding)}" target="_blank" rel="noopener">${btnIco("heart","amber")}捐赠作者</a>` : ""}
      <a class="btn ghost" target="_blank" rel="noopener"
         href="https://github.com/758126826/mylove-app-store/issues/new?template=report.yml&title=${encodeURIComponent("[报告] " + it.name)}">${btnIco("flag","red")}报告/举报</a>
      <a class="btn ghost" target="_blank" rel="noopener"
         href="https://github.com/758126826/mylove-app-store/issues/new?template=claim.yml&title=${encodeURIComponent("[认领] " + it.name)}">${btnIco("user","green")}作者认领</a>
    </div>
    <div id="qrBox"></div>
    <div class="review-bar">
      <span class="big">${count && avg ? "★ " + avg.toFixed(1) : "☆"}</span>
      <span class="cnt">口碑速览 · ${count ? "本站 " + t().reviewCount(count) : t().noReviews}</span>
      <a class="btn" href="${esc(ReviewSource.writeUrl(it, entry))}" target="_blank" rel="noopener">${btnIco("star","amber")}${t().writeReview}</a>
      ${pinMini(pinnedGood, t().pinnedGood)}${pinMini(pinnedBad, t().pinnedBad)}
      ${it.rating ? `<div class="pin-mini"><b>${esc(it.source)} ★ ${Number(it.rating).toFixed(1)}</b>${it.ratingCount ? " · " + fmtStars(it.ratingCount) + " 人评分" : ""}（外部商店评分）</div>` : ""}
      ${(it.extReviews||[]).map(r=>`<div class="ext-review"><b>${"★".repeat(r.stars)}</b> ${esc(r.title||"")}
        <p>${esc(r.text)}…</p><span>${esc(r.source)} · ${esc(r.author)} · ${esc(r.date)}</span></div>`).join("")}
      ${it.extReviews && it.extReviews.length ? `<div class="pin-mini">外部评论摘录同步于 ${esc(it.extReviewsAt||"")}，<a target="_blank" rel="noopener" href="${esc(it.downloadUrl||it.repoUrl||"#")}">去原商店看全部评价</a></div>` : ""}
      ${it.storeEntry && !(it.extReviews||[]).length ? `<div class="pin-mini"><a target="_blank" rel="noopener" href="${esc(it.downloadUrl||it.repoUrl||"#")}">去原商店看评价</a>（该商店无官方评论接口，不搬运）</div>` : ""}
      ${securityHtml(it)}
    </div>
    <div class="d-tabs" role="tablist">
      <button data-dtab="about" class="on">${t().tabAbout}</button>
      <button data-dtab="versions">${t().tabVersions}</button>
      <button data-dtab="reviews">${t().tabReviews}<span class="bdg">${count}</span></button>
    </div>
    <div id="detailBody">${aboutHtml(it)}</div>`;
  $("#drawerWrap").hidden = false;
  document.body.style.overflow = "hidden";
  $("#drawer").scrollTop = 0;
  $("#drawerClose").onclick = closeDetail;
  $("#drawerClose").focus();
  const ab=$("#authorBtn"); if(ab) ab.onclick=()=>{state.author=it.author;state.page=1;closeDetail();render();
    document.querySelector("#listTitle").scrollIntoView({behavior:"smooth"});};
  try{const bh=JSON.parse(localStorage.getItem("mlas-browse")||"[]").filter(x=>x!==it.id);
    bh.unshift(it.id);localStorage.setItem("mlas-browse",JSON.stringify(bh.slice(0,12)));}catch{}
  if (location.hash !== "#app/" + encodeURIComponent(it.id))
    history.pushState({ drawer: it.id }, "", "#app/" + encodeURIComponent(it.id));
  const fg=$("#favGroupBtn"); if(fg) fg.onclick=()=>{
    const groups=JSON.parse(localStorage.getItem("mlas-fav-groups")||"{}");
    const g=prompt("给收藏分组命名（如：装机必备 / 游戏 / 工作）", groups[it.id]||"");
    if(g===null)return; groups[it.id]=g.trim(); favs.add(it.id);
    localStorage.setItem("mlas-fav-groups",JSON.stringify(groups));
    localStorage.setItem("mlas-favs",JSON.stringify([...favs])); alert("已加入收藏分组："+(g.trim()||"未分组")); };
  const dlUrl = (rec && rec.a.url) || it.downloadUrl || it.repoUrl || "";
  const qrBtn = $("#qrBtn"); if (qrBtn) qrBtn.onclick = () => showQr(dlUrl, it.name);
  const basketBtn = $("#basketBtn"); if (basketBtn) basketBtn.onclick = () => {
    basket.has(it.id) ? basket.delete(it.id) : basket.add(it.id); saveBasket(); openDetail(it.id); };
  const followBtn = $("#followBtn"); if (followBtn) followBtn.onclick = () => {
    if (follows[it.id]) delete follows[it.id];
    else follows[it.id] = { version: it.version || "", name: it.name };
    saveFollows(); openDetail(it.id); };
  const stBtn = $("#shareTextBtn"); if (stBtn) stBtn.onclick = (e) =>
    copyText(shareText(it, dlUrl), e.target, "文案已复制");
  document.querySelectorAll("#drawer [data-dl]").forEach((a) => a.onclick = () =>
    recordDownload(it, a.href));
  const shareBtn = $("#shareBtn");
  if (shareBtn) shareBtn.onclick = async () => {
    const url = location.origin + location.pathname + "#app/" + encodeURIComponent(it.id);
    await copyText(url, shareBtn, "链接已复制");
    showQr(url, it.name);
  };
  bindDetail(it);
}
function bindDetail(it) {
  document.querySelectorAll("[data-dtab]").forEach((b) => b.onclick = () => {
    detailTab = b.dataset.dtab;
    document.querySelectorAll("[data-dtab]").forEach((x) =>
      x.classList.toggle("on", x.dataset.dtab === detailTab));
    $("#detailBody").innerHTML = detailTab === "about" ? aboutHtml(it)
      : detailTab === "versions" ? versionsHtml(it)
      : `<div id="reviewBox">${reviewHtml(it)}</div>`;
    bindDetail(it);
  });
  document.querySelectorAll("[data-cmd]").forEach((b) => b.onclick = () => copyText(b.dataset.cmd, b));
  document.querySelectorAll("[data-sha]").forEach((b) => b.onclick = () =>
    copyText(b.dataset.sha, b, t().shaCopied));
  document.querySelectorAll("[data-qr]").forEach((b) => b.onclick = () =>
    showQr(b.dataset.qr, b.dataset.qrname || it.name));
  document.querySelectorAll("[data-dl-url]").forEach((a) => a.onclick = () =>
    recordDownload(it, a.href));
  bindReviewTabs(it);
}
function closeDetail(fromPop) { const wasOpen = !$("#drawerWrap").hidden;
  $("#drawerWrap").hidden = true; document.body.style.overflow = "";
  if (wasOpen && !fromPop && location.hash.startsWith("#app/")) history.back();
  else if (location.hash.startsWith("#app/")) history.replaceState(null, "", location.pathname);
  if (wasOpen && lastFocus && lastFocus.focus) lastFocus.focus(); }
window.addEventListener("popstate", () => {
  if (!$("#drawerWrap").hidden) closeDetail(true);
  else {
    const m = location.hash.match(/^#app\/(.+)$/);
    if (m) openDetail(decodeURIComponent(m[1]));
  }
});
$("#drawerMask").onclick = closeDetail;

/* ---- 评价区 ---- */
function reviewCard(r, pinnedLabel, kind) {
  const stars = r.stars ? "★".repeat(r.stars) + "☆".repeat(5 - r.stars) : "";
  return `<div class="review ${pinnedLabel ? "pinned-" + kind : ""}">
    ${pinnedLabel ? `<div class="pin-label">📌 ${pinnedLabel} · 👍 ${r.likes}</div>` : ""}
    <div class="review-head">
      <img class="avatar sm" src="${esc(r.avatar)}" alt="" loading="lazy" onerror="this.style.visibility='hidden'">
      <b>${esc(r.author)}</b><span class="stars">${stars}</span>
      <time>${esc((r.createdAt || "").slice(0, 10))}</time>
    </div>
    ${r.version || r.device ? `<p class="review-meta">${esc([r.version, r.device].filter(Boolean).join(" · "))}</p>` : ""}
    <p class="review-text">${esc(r.text)}</p>
    <a class="like-btn" href="${esc(r.url)}" target="_blank" rel="noopener">${t().like} ${r.likes}</a>
  </div>`;
}
function reviewHtml(it) {
  const { entry } = reviewSummary(it);
  const reviews = entry ? entry.reviews : [];
  const good = reviews.filter((r) => r.kind === "good");
  const bad = reviews.filter((r) => r.kind === "bad");
  const kind = reviewTab;
  const pinned = pickPinned(reviews, kind);
  const rest = sortRest(reviews, kind, pinned);
  const rated = reviews.filter((r) => r.stars);
  const bars = rated.length ? `<div class="rate-bars">${[5,4,3,2,1].map((n) => {
    const c = rated.filter((r) => r.stars === n).length;
    return `<div class="row"><span>${n}星</span><span class="bar"><i style="width:${Math.round(c/rated.length*100)}%"></i></span><span>${c}</span></div>`;
  }).join("")}</div>` : "";
  return bars + `<div class="review-tabs">
      <button data-rtab="good" class="${kind === "good" ? "on" : ""}">👍 ${t().good} ${good.length}</button>
      <button data-rtab="bad" class="${kind === "bad" ? "on" : ""}">👎 ${t().bad} ${bad.length}</button>
      <a class="btn ghost write-review" href="${esc(ReviewSource.writeUrl(it, entry))}" target="_blank" rel="noopener">${btnIco("star","amber")}${t().writeReview}</a>
    </div>
    ${pinned ? reviewCard(pinned, kind === "good" ? t().pinnedGood : t().pinnedBad, kind) : ""}
    ${rest.map((r) => reviewCard(r, "", kind)).join("")}
    ${!pinned && !rest.length ? `<p class="empty" style="padding:26px 0">${t().noReviews}</p>` : ""}
    <p class="review-note">${t().reviewNote}</p>`;
}
function bindReviewTabs(it) {
  document.querySelectorAll("[data-rtab]").forEach((b) => b.onclick = () => {
    reviewTab = b.dataset.rtab;
    const box = $("#reviewBox");
    if (box) { box.innerHTML = reviewHtml(it); bindReviewTabs(it); }
  });
}
/* ---- 筛选器 ---- */
function renderSourceFilter() {
  const sel = $("#sourceFilter");
  const counts = meta.sources || {};
  sel.innerHTML = `<option value="all">${t().allSources} (${meta.totalCount || ""})</option>` +
    Object.entries(counts).sort((a, b) => b[1] - a[1])
      .map(([src, n]) => `<option value="${esc(src)}">${esc(src)} (${n})</option>`).join("");
  sel.value = counts[state.source] ? state.source : "all";
  state.source = sel.value;
}
const VERIFY_LEVELS = ["official", "author", "community", "unverified"];
function verifyLabel(v) {
  return { official: t().vOfficial, author: t().vAuthor,
           community: t().vCommunity, unverified: t().vUnverified }[v] || v;
}
function renderVerifyFilter() {
  const sel = $("#verifyFilter");
  const counts = {};
  curated.forEach((i) => { const v = i.verify || "unverified"; counts[v] = (counts[v] || 0) + 1; });
  sel.innerHTML = `<option value="all">${t().allLevels}</option>` +
    VERIFY_LEVELS.filter((v) => counts[v])
      .map((v) => `<option value="${v}">${verifyLabel(v)} (${counts[v]})</option>`).join("");
  sel.value = counts[state.verify] ? state.verify : "all";
  state.verify = sel.value;
}
function renderManagerFilter() {
  const sel = $("#managerFilter");
  const counts = {};
  curated.forEach((i) => (i.managers || []).forEach((m) => counts[m] = (counts[m] || 0) + 1));
  sel.innerHTML = `<option value="all">${t().allManagers}</option>` +
    Object.entries(counts).sort((a, b) => b[1] - a[1])
      .map(([m, n]) => `<option value="${esc(m)}">${esc(m)} (${n})</option>`).join("");
  sel.value = counts[state.manager] ? state.manager : "all";
  state.manager = sel.value;
}
function renderHotRecent(){
  const counts=JSON.parse(localStorage.getItem("mlas-search-counts")||"{}");
  const local=Object.entries(counts).sort((x,y)=>y[1]-x[1]).slice(0,5).map(x=>x[0]);
  const hot=[...new Set([...local,...(lang==="en"?["WeChat","video editor","proxy","fonts","self-hosted","games","adblock","AI"]:["微信","剪辑","代理","字体","自托管","游戏","去广告","AI"])])].slice(0,6);
  $("#hotRow").innerHTML=`<span class="hot-lab">${local.length?t().localHot:t().hotSearch}</span>`+
    hot.map(w=>`<button data-hot="${esc(w)}">${esc(w)}</button>`).join("")+
    `<span class="hot-recent" id="hotRecent"></span>`;
  document.querySelectorAll("[data-hot]").forEach(b=>b.onclick=()=>{
    $("#search").value=b.dataset.hot; $("#search").dispatchEvent(new Event("input"));});
  const bh=JSON.parse(localStorage.getItem("mlas-browse")||"[]");
  const items=bh.map(id=>curated.find(i=>i.id===id)).filter(Boolean).slice(0,6);
  $("#recentRow").innerHTML="";
  const hr=$("#hotRecent");
  if(hr) hr.innerHTML=items.length?`<span class="hot-sep">·</span><span class="hot-lab">${t().recentBrowse}</span>`+
    items.map(i=>`<button data-recent="${esc(i.id)}">${esc(i.name)}</button>`).join(""):"";
  document.querySelectorAll("[data-recent]").forEach(b=>b.onclick=()=>openDetail(b.dataset.recent));
  $("#searchHints").innerHTML=[...new Set([...hot,...curated.slice(0,200).map(i=>i.name),
    ...categories.map(c=>c.zh)])].map(w=>`<option value="${esc(w)}">`).join("");
}
/* ---- 对比 / 装机清单 ---- */
function renderCompareBar(){
  const bar=$("#compareBar"); if(!bar) return;
  bar.hidden = compareSet.size===0;
  bar.innerHTML = `<span>已选 ${compareSet.size}/3 款对比</span>
    <button class="btn" id="compareGo" ${compareSet.size<2?"disabled":""}>开始对比</button>
    <button class="btn ghost" id="compareClear">清空</button>`;
  const go=$("#compareGo"); if(go) go.onclick=openCompare;
  const cl=$("#compareClear"); if(cl) cl.onclick=()=>{compareSet.clear();renderCompareBar();render();};
}
function openCompare(){
  const items=[...compareSet].map(id=>allItems().find(i=>i.id===id)).filter(Boolean);
  const rows=[["作用",i=>descOf(i)],["平台",i=>i.platforms.map(platLabel).join(" / ")],
    ["分类",i=>(categories.find(c=>c.id===i.category)||{}).zh||i.category],
    ["版本",i=>i.version||"-"],["更新",i=>i.updatedAt||"-"],
    ["大小",i=>{const x=((i.history||[])[0]||{}).assets||[];return x.length?fmtSize(Math.min(...x.map(y=>y.size||0))):"-";}],
    ["评分",i=>{const r=reviewSummary(i);return r.count?("★ "+r.avg.toFixed(1)+" · "+r.count+"条"):"暂无评价";}],
    ["星标",i=>i.stars?fmtStars(i.stars):"-"],["许可证",i=>i.license||"-"],["来源",i=>i.source]];
  $("#drawer").innerHTML=`<button class="close" id="drawerClose" aria-label="${t().close}">${btnIco("x","red")}</button>
    <h2 style="margin-bottom:12px">软件对比</h2>
    <div class="cmp-wrap"><table class="cmp"><tr><th></th>${items.map(i=>`<th>${iconHtml(i)}<div>${esc(i.name)}</div></th>`).join("")}</tr>
    ${rows.map(([k,f])=>`<tr><th>${k}</th>${items.map(i=>`<td>${esc(f(i))}</td>`).join("")}</tr>`).join("")}
    <tr><th>下载</th>${items.map(i=>`<td><a class="btn" target="_blank" rel="noopener" href="${esc(i.downloadUrl||i.repoUrl||"#")}">下载</a></td>`).join("")}</tr>
    </table></div>`;
  $("#drawerWrap").hidden=false; document.body.style.overflow="hidden";
  $("#drawerClose").onclick=closeDetail;
}
function exportScript(){
  const items=allItems().filter(i=>favs.has(i.id));
  if(!items.length){alert("先收藏软件（点卡片上的爱心），再导出装机清单");return;}
  const favGroups=JSON.parse(localStorage.getItem("mlas-fav-groups")||"{}");
  const lines=["# My Love 软件商店 · 装机清单", "# 收藏分组: "+[...new Set(items.map(i=>favGroups[i.id]||"未分组"))].join(" / "),"# 生成于 "+new Date().toISOString().slice(0,10),""];
  const grp=(title,fn)=>{const ls=items.map(fn).filter(Boolean);
    if(ls.length)lines.push("# ---- "+title+" ----",...ls,"");};
  grp("Windows (winget)",i=>i.install&&i.install.winget?`winget install --id ${i.install.winget} -e`:null);
  grp("macOS (brew)",i=>i.install&&i.install.brew?`brew install ${i.install.brew}`:null);
  grp("Windows (scoop)",i=>i.install&&i.install.scoop?`scoop install ${i.install.scoop}`:null);
  grp("Linux (flatpak)",i=>i.install&&i.install.flatpak?`flatpak install -y flathub ${i.install.flatpak}`:null);
  const noCmd=items.filter(i=>!(i.install&&(i.install.winget||i.install.brew||i.install.scoop||i.install.flatpak)));
  if(noCmd.length)lines.push("# ---- 手动下载 ----",...noCmd.map(i=>`# ${i.name}: ${i.downloadUrl||i.repoUrl||""}`),"");
  const text=lines.join("\n");
  const share=location.origin+location.pathname+"#fav="+[...favs].map(encodeURIComponent).join(",");
  $("#drawer").innerHTML=`<button class="close" id="drawerClose" aria-label="${t().close}">${btnIco("x","red")}</button>
    <h2 style="margin-bottom:10px">装机清单（${items.length} 款收藏）</h2>
    <p class="orig-desc">按平台分组的安装命令，没有命令的给出手动下载链接。分享链接打开后自动导入收藏。</p>
    <textarea id="exportText" class="export-text" readonly>${esc(text)}</textarea>
    <div class="d-actions"><button class="btn" id="exportCopy">复制脚本</button>
    <button class="btn ghost" id="exportDl">下载脚本文件</button>
    <button class="btn ghost" id="exportShare">复制分享链接</button></div>`;
  $("#drawerWrap").hidden=false; document.body.style.overflow="hidden";
  $("#drawerClose").onclick=closeDetail;
  $("#exportCopy").onclick=(e)=>copyText(text,e.target,"已复制");
  $("#exportShare").onclick=(e)=>copyText(share,e.target,"链接已复制");
  $("#exportDl").onclick=()=>{const b=new Blob([text],{type:"text/plain"});
    const a=document.createElement("a");a.href=URL.createObjectURL(b);
    a.download="mylove-install-list.txt";a.click();URL.revokeObjectURL(a.href);};
}

/* ---- App Hub / ShizuStore 借鉴：收集篮 / 关注 / 扫码 / 版本对照 / 严选 / 权限解释 ---- */
let basket = new Set(JSON.parse(localStorage.getItem("mlas-basket") || "[]"));
let follows = JSON.parse(localStorage.getItem("mlas-follows") || "{}"); // id -> {version,name}
let downloads = JSON.parse(localStorage.getItem("mlas-downloads") || "[]");
let followSettings = Object.assign({ freq: "open", wifiOnly: false },
  JSON.parse(localStorage.getItem("mlas-follow-settings") || "{}"));
const saveBasket = () => { localStorage.setItem("mlas-basket", JSON.stringify([...basket])); renderUtility(); };
const saveFollows = () => { localStorage.setItem("mlas-follows", JSON.stringify(follows)); renderUtility(); };
const saveDownloads = () => localStorage.setItem("mlas-downloads", JSON.stringify(downloads.slice(0, 40)));

let toastTimer = null;
function showUndo(msg, restore) {
  const el = $("#toast"); if (!el) return;
  el.hidden = false;
  el.innerHTML = `<span>${esc(msg)}</span><button id="toastUndo">撤销</button>`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { el.hidden = true; }, 6000);
  $("#toastUndo").onclick = () => { restore(); el.hidden = true; };
}
function showToast(msg) { showUndo(msg, () => {}); const b = $("#toastUndo"); if (b) b.remove(); }

function isStrict(it) {
  // 严选口径：精选层 + 官方仓库 + 近2年更新 + 有中文说明 + (检测通过或验证等级官方/作者)
  if (it.tier !== "curated" || !it.zh) return false;
  const official = (it.source === "GitHub" && it.repoUrl) || it.verify === "official" || it.pinned;
  const fresh = it.updatedAt && (Date.now() - Date.parse(it.updatedAt)) < 730 * 864e5;
  const checked = !!(it.securityCheck || it.verify === "official" || it.verify === "author");
  return !!(official && fresh && checked);
}
function followNew(it) {
  const f = follows[it.id];
  return f && it.version && f.version && f.version !== it.version ? f.version : "";
}
function verNums(v) {
  const m = String(v || "").match(/\d+(?:\.\d+)*/);
  return m ? m[0].split(".").map(Number) : null;
}
function cmpVer(a, b) {
  const x = verNums(a), y = verNums(b);
  if (!x || !y) return 0;
  for (let i = 0; i < Math.max(x.length, y.length); i++) {
    const d = (x[i] || 0) - (y[i] || 0);
    if (d) return d;
  }
  return 0;
}
function sourceCompareHtml(it) {
  const srcs = (it.sources && it.sources.length) ? it.sources
    : [{ source: it.source, url: it.downloadUrl || it.repoUrl, packageId: it.fullName,
         version: it.version, updatedAt: it.updatedAt }];
  if (srcs.length < 2) return "";
  const known = srcs.filter((s) => verNums(s.version));
  let latest = null;
  known.forEach((s) => { if (!latest || cmpVer(s.version, latest.version) > 0) latest = s; });
  const rows = srcs.map((s) => {
    const isLatest = latest && verNums(s.version) && cmpVer(s.version, latest.version) === 0;
    const lag = latest && verNums(s.version) && cmpVer(s.version, latest.version) < 0;
    const badge = isLatest ? '<span class="ver-latest">最新</span>'
      : lag ? '<span class="ver-lag">滞后</span>' : '<span class="ver-unknown">版本以来源为准</span>';
    return `<tr><td><b>${esc(s.source)}</b></td>
      <td>${esc(verNums(s.version) ? s.version : "—")}</td>
      <td>${esc(s.updatedAt || "—")}</td><td>${badge}</td>
      <td>${s.url ? `<a href="${esc(s.url)}" target="_blank" rel="noopener" data-dl="${esc(it.id)}">去下载</a>
        <button class="mini-btn" data-qr="${esc(s.url)}" data-qrname="${esc(it.name)}">扫码</button>` : ""}</td></tr>`;
  }).join("");
  return `<h4>多来源版本对照</h4>
    <p class="orig-desc">同一软件在各官方来源的版本，推荐下载指向最新来源；闭源商店不提供版本号的如实标“以来源为准”，不猜。</p>
    <div class="cmp-wrap"><table class="cmp src-cmp">
    <tr><th>来源</th><th>版本</th><th>更新时间</th><th>状态</th><th>下载</th></tr>${rows}</table></div>`;
}
const PERM_EXPLAIN = [
  [/READ_CONTACTS|通讯录/, "读通讯录：能读取联系人姓名电话，非通讯类应用要这个权限需警惕"],
  [/READ_SMS|读短信/, "读短信：能读取短信内容，含验证码，非短信类应用需警惕"],
  [/SEND_SMS|发短信/, "发短信：能替你发短信，可能产生费用"],
  [/ACCESS_FINE_LOCATION|精确定位/, "精确定位：能获取准确位置"],
  [/ACCESS_COARSE_LOCATION|粗略定位/, "粗略定位：能获取大概位置"],
  [/ACCESS_BACKGROUND_LOCATION|后台定位/, "后台定位：不在使用时也能持续获取位置"],
  [/RECORD_AUDIO|录音/, "录音：能使用麦克风录音"],
  [/CAMERA|相机/, "相机：能拍照录像"],
  [/READ_CALL_LOG|通话记录/, "通话记录：能读取拨打接听记录"],
  [/READ_PHONE_STATE|设备标识/, "设备标识：能读取 IMEI 等设备编号，用于识别设备"],
  [/READ_EXTERNAL_STORAGE|读存储|MANAGE_EXTERNAL_STORAGE/, "读存储：能读取手机里的文件照片"],
  [/QUERY_ALL_PACKAGES|枚举已装应用/, "枚举已装应用：能看到你装了哪些应用"],
  [/REQUEST_INSTALL_PACKAGES|安装其他应用/, "安装其他应用：能弹出安装其他软件的请求"],
  [/WRITE_SECURE_SETTINGS/, "改安全设置：能修改系统安全设置（Shizuku 授权后常用）"],
  [/INTERNET|网络/, "联网：能访问网络上传下载数据"],
  [/POST_NOTIFICATIONS|通知/, "发通知：能在通知栏推送消息"],
  [/FOREGROUND_SERVICE|前台服务/, "前台服务：能在后台持续运行并显示通知"],
  [/RECEIVE_BOOT_COMPLETED|开机自启/, "开机自启：手机重启后自动运行"],
  [/SYSTEM_ALERT_WINDOW|悬浮窗/, "悬浮窗：能在其他应用上层显示窗口"],
  [/ACCESSIBILITY|无障碍/, "无障碍：能读取屏幕内容并模拟点击，权限很高"],
  [/API_V23|shizuku/i, "Shizuku 接口：通过 Shizuku 服务调用系统级功能"],
];
function permExplain(p) {
  for (const [re, text] of PERM_EXPLAIN) if (re.test(p)) return text;
  return "";
}
function permissionsHtml(it) {
  const blocks = [];
  const sc = it.securityCheck || {};
  const apkPerms = (sc.apk && sc.apk.permissions) || [];
  if (apkPerms.length) {
    blocks.push(`<p class="orig-desc">来源：上传检测报告（静态解析安装包清单）</p>
      <ul class="perm-list">${apkPerms.map((p) =>
        `<li><code>${esc(p.split(".").pop())}</code>${permExplain(p) ? " — " + esc(permExplain(p)) : ""}</li>`).join("")}</ul>`);
  } else if (sc.permissions && sc.permissions.length) {
    blocks.push(`<p class="orig-desc">来源：上传检测报告</p>
      <ul class="perm-list">${sc.permissions.map((p) =>
        `<li>${esc(p)}${permExplain(p) ? " — " + esc(permExplain(p)) : ""}</li>`).join("")}</ul>`);
  }
  if (it.antiFeatures && it.antiFeatures.length) {
    blocks.push(`<p class="orig-desc">来源：F-Droid 标注</p>
      <ul class="perm-list">${it.antiFeatures.map((a) =>
        `<li>⚠ ${esc(ANTI_LABEL[a] || a)}</li>`).join("")}</ul>`);
  }
  if (it.category === "shizuku") {
    blocks.push(`<p class="orig-desc">${esc(it.compat || "需先运行 Shizuku 服务；无需 Root")}。Shizuku 通过 ADB 给普通应用系统级权限，重启手机后服务需重新启动；只给信任的应用授权。</p>`);
  }
  if (!blocks.length) return "";
  return `<h4>权限与隐私</h4>${blocks.join("")}`;
}
let recheckMap = {};
function securityHtml(it) {
  const sc = it.securityCheck || {};
  const apk = sc.apk || {};
  const lines = [];
  lines.push("来源：" + (it.sources || [{ source: it.source }]).map((x) => x.source).join(" / ") +
    "（官方来源下载，本站不托管安装包）");
  if (it.verify === "official" || it.pinned) lines.push("✓ 官方仓库");
  else if (it.verify === "author") lines.push("✓ 已验证作者");
  if (it.officialMaintained) lines.push("✓ 官方维护（作者已认领）");
  const asset = ((it.history || [])[0] || {}).assets?.find((a) => a.sha256);
  if (asset) lines.push(`安装包 SHA-256（${esc(asset.name)}）：<code class="cert">${esc(asset.sha256)}</code>`);
  if (apk.package) lines.push(`包名 ${esc(apk.package)} · 版本 ${esc(apk.versionName || "?")} (${esc(apk.versionCode ?? "?")}) · minSdk ${esc(apk.minSdk ?? "?")} / targetSdk ${esc(apk.targetSdk ?? "?")}${apk.abi && apk.abi.length ? " · ABI " + esc(apk.abi.join("/")) : ""}`);
  if (apk.certSha256 && apk.certSha256.length) lines.push(`签名证书 SHA256：<code class="cert">${esc(apk.certSha256[0])}</code>`);
  if (sc.date || sc.result) lines.push(`<b>安全检测</b> ${esc(sc.date || "")} · ${esc(sc.result || "")}`);
  if (sc.permissions && sc.permissions.length) lines.push("敏感权限：" + esc(sc.permissions.join("、")));
  if (sc.trackers && sc.trackers.length) lines.push("追踪标注：" + esc(sc.trackers.join("、")));
  if ((it.downloadUrl || "").startsWith("http://"))
    lines.push('<span class="warn">⚠ 下载页为明文 HTTP（无加密），传输途中可能被篡改；下载后务必核对 SHA-256 一致再安装。HTTPS 需域名与证书，已列路线图。</span>');
  if (sc.sha256) lines.push(`文件 SHA-256：<code class="cert">${esc(sc.sha256)}</code>（核实于 ${esc(sc.date || "")}）`);
  const rc = recheckMap[it.id];
  if (rc) lines.push(`最近复检：${esc(rc.checkedAt || "")} · ${rc.status === "ok" ? "远端包核对一致" : esc(rc.status)}`);
  else if (it.tier === "curated") lines.push("复检口径：精选条目每日轮换复检一批（远端包头核对），本条尚未轮到，不代表未核验来源。");
  lines.push("静态检测与来源核验不承诺绝对安全；发现问题点上方“报告错误/举报”。");
  return `<div class="pin-mini"><b>安全信息</b><br>${lines.join("<br>")}</div>`;
}
function shareText(it, url) {
  const size = (() => { const a = ((it.history || [])[0] || {}).assets || [];
    return a.length ? fmtSize(Math.min(...a.map((x) => x.size || 0))) : ""; })();
  return `${it.name}${it.version ? " " + it.version : ""}${size ? "（" + size + "）" : ""}\n${descOf(it)}\n来源：${it.source}\n下载：${url || it.downloadUrl || it.repoUrl || ""}`;
}
function showQr(url, name) {
  const box = $("#qrBox");
  if (!box) return;
  box.innerHTML = `<div class="qr-card"><p>手机扫码直达官方下载${name ? "：" + esc(name) : ""}</p>
    <div id="qrImg" class="qr-img"></div>
    <p class="orig-desc">${esc(url)}</p>
    <button class="btn ghost" id="qrCopy">复制分享文案</button></div>`;
  try {
    new QRCode(document.getElementById("qrImg"),
      { text: url, width: 160, height: 160, correctLevel: QRCode.CorrectLevel.M });
  } catch (e) { $("#qrImg").textContent = "二维码生成失败，请复制链接"; }
  const it = allItems().find((i) => i.name === name) || {};
  $("#qrCopy").onclick = (e) => copyText(it.id ? shareText(it, url) : url, e.target, "文案已复制");
  box.scrollIntoView({ behavior: "smooth", block: "nearest" });
}
function maybeRatePrompt(it) {
  // 下载/收藏后轻量提示：每款 30 天最多一次，不诱导好评，好差评都欢迎
  try {
    const key = "mlas-rate-prompt";
    const seen = JSON.parse(localStorage.getItem(key) || "{}");
    if (Date.now() - (seen[it.id] || 0) < 30 * 864e5) return;
    seen[it.id] = Date.now(); localStorage.setItem(key, JSON.stringify(seen));
  } catch { return; }
  const el = $("#toast"); if (!el) return;
  el.hidden = false;
  el.innerHTML = `<span>用过 ${esc(it.name)} 后，欢迎回来写真实评价（好评差评都可以）</span>
    <a href="${esc(ReviewSource.writeUrl(it, reviewSummary(it).entry))}" target="_blank" rel="noopener">写评价</a>
    <button id="toastClose">不用了</button>`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { el.hidden = true; }, 8000);
  $("#toastClose").onclick = () => { el.hidden = true; };
}
function recordDownload(it, url) {
  if (!it) return;
  maybeRatePrompt(it);
  downloads = downloads.filter((d) => !(d.id === it.id && d.url === url));
  downloads.unshift({ id: it.id, name: it.name, version: it.version || "",
    source: it.source, url, at: new Date().toISOString().slice(0, 10) });
  saveDownloads(); renderUtility();
}
function openPanel(title, html) {
  $("#drawer").innerHTML = `<button class="close" id="drawerClose" aria-label="${t().close}">${btnIco("x","red")}</button>
    <h2 style="margin-bottom:12px">${esc(title)}</h2>${html}`;
  if ($("#drawerWrap").hidden) lastFocus = document.activeElement;
  $("#drawerWrap").hidden = false; document.body.style.overflow = "hidden";
  $("#drawer").scrollTop = 0;
  $("#drawerClose").onclick = closeDetail;
  $("#drawerClose").focus();
}
function basketItems() {
  return [...basket].map((id) => allItems().find((i) => i.id === id)).filter(Boolean);
}
function installScriptFor(items, title) {
  const lines = ["# My Love 软件商店 · " + title, "# 生成于 " + new Date().toISOString().slice(0, 10), ""];
  const grp = (t2, fn) => { const ls = items.map(fn).filter(Boolean);
    if (ls.length) lines.push("# ---- " + t2 + " ----", ...ls, ""); };
  grp("Windows (winget)", (i) => i.install && i.install.winget ? `winget install --id ${i.install.winget} -e` : null);
  grp("macOS (brew)", (i) => i.install && i.install.brew ? `brew install ${i.install.brew}` : null);
  grp("Windows (scoop)", (i) => i.install && i.install.scoop ? `scoop install ${i.install.scoop}` : null);
  grp("Linux (flatpak)", (i) => i.install && i.install.flatpak ? `flatpak install -y flathub ${i.install.flatpak}` : null);
  const noCmd = items.filter((i) => !(i.install && (i.install.winget || i.install.brew || i.install.scoop || i.install.flatpak)));
  if (noCmd.length) lines.push("# ---- 手动下载 ----", ...noCmd.map((i) => `# ${i.name}: ${i.downloadUrl || i.repoUrl || ""}`), "");
  return lines.join("\n");
}
function downloadFile(name, text, type) {
  const b = new Blob([text], { type: type || "text/plain;charset=utf-8" });
  const a = document.createElement("a"); a.href = URL.createObjectURL(b);
  a.download = name; a.click(); URL.revokeObjectURL(a.href);
}
async function openBasket() {
  if (basket.size) { await ensureFull(); await hydrate([...basket]); }
  const items = basketItems();
  openPanel(`收集篮（${items.length}）`, `
    <p class="orig-desc">跨搜索临时暂存，和收藏分开；导出后可清空，清空可撤销。</p>
    ${items.length ? items.map((i) => `<div class="src-row"><b>${esc(i.name)}</b>
      <span class="pkg">${esc(i.version || "")} · ${esc(i.source)}</span>
      <button class="mini-btn" data-basket-rm="${esc(i.id)}">移除</button></div>`).join("")
      : '<p class="empty" style="padding:26px 0">收集篮是空的，在卡片上点「+收集篮」暂存。</p>'}
    <div class="d-actions">
      <button class="btn" id="basketCsv" ${items.length ? "" : "disabled"}>导出 CSV</button>
      <button class="btn ghost" id="basketJson" ${items.length ? "" : "disabled"}>导出 JSON</button>
      <button class="btn ghost" id="basketScript" ${items.length ? "" : "disabled"}>安装命令脚本</button>
      <button class="btn ghost" id="basketShare" ${items.length ? "" : "disabled"}>复制分享文案</button>
      <button class="btn ghost" id="basketClear" ${items.length ? "" : "disabled"}>清空</button>
    </div>`);
  document.querySelectorAll("[data-basket-rm]").forEach((b) => b.onclick = () => {
    basket.delete(b.dataset.basketRm); saveBasket(); openBasket(); render(); });
  const csv = () => downloadFile("mylove-basket.csv",
    "名称,版本,来源,平台,下载链接\n" + items.map((i) =>
      [i.name, i.version || "", i.source, i.platforms.join("/"), i.downloadUrl || i.repoUrl || ""]
        .map((x) => '"' + String(x).replace(/"/g, '""') + '"').join(",")).join("\n"), "text/csv;charset=utf-8");
  const js = () => downloadFile("mylove-basket.json", JSON.stringify(items.map((i) =>
    ({ name: i.name, version: i.version, source: i.source, platforms: i.platforms,
       url: i.downloadUrl || i.repoUrl })), null, 1), "application/json");
  const bc = $("#basketCsv"); if (bc) bc.onclick = csv;
  const bj = $("#basketJson"); if (bj) bj.onclick = js;
  const bs = $("#basketScript"); if (bs) bs.onclick = () =>
    downloadFile("mylove-basket-install.txt", installScriptFor(items, "收集篮装机清单"));
  const bh = $("#basketShare"); if (bh) bh.onclick = (e) =>
    copyText(items.map((i) => shareText(i)).join("\n\n"), e.target, "文案已复制");
  const bl = $("#basketClear"); if (bl) bl.onclick = () => {
    const old = new Set(basket); basket.clear(); saveBasket(); openBasket(); render();
    showUndo("收集篮已清空", () => { basket = old; saveBasket(); render(); }); };
}
async function openFollows() {
  if (Object.keys(follows).length) { await ensureFull(); await hydrate(Object.keys(follows)); }
  const items = Object.keys(follows).map((id) => allItems().find((i) => i.id === id)).filter(Boolean);
  const updated = items.filter((i) => followNew(i));
  openPanel(`关注更新（${items.length}）`, `
    <p class="orig-desc">网页版在打开商店时检查更新并标记新版；静默安装需要安卓客户端 + Shizuku，已写入路线图，网页版不假装能装。</p>
    <div class="follow-settings">
      <label>检查频率 <select id="followFreq">
        <option value="open">每次打开</option><option value="daily">每天一次</option>
        <option value="weekly">每周一次</option></select></label>
      <label class="check"><input type="checkbox" id="followWifi"> 仅 Wi-Fi 时提示</label>
    </div>
    ${updated.length ? `<p class="fav-banner">有 ${updated.length} 款新版：${updated.map((i) =>
      `${esc(i.name)} 新版 ${esc(follows[i.id].version)} → ${esc(i.version)}`).join("；")}</p>` : ""}
    ${items.length ? items.map((i) => `<div class="src-row"><b>${esc(i.name)}</b>
      <span class="pkg">${followNew(i) ? `新版 ${esc(follows[i.id].version)} → ${esc(i.version)}` : "已是最新 " + esc(i.version || "")}</span>
      <button class="mini-btn" data-follow-open="${esc(i.id)}">查看</button>
      <button class="mini-btn" data-follow-rm="${esc(i.id)}">取消关注</button></div>`).join("")
      : '<p class="empty" style="padding:26px 0">还没有关注，在卡片或详情点「关注」。</p>'}
    <div class="d-actions"><button class="btn" id="followSeen" ${updated.length ? "" : "disabled"}>全部标为已看</button></div>`);
  $("#followFreq").value = followSettings.freq;
  $("#followWifi").checked = !!followSettings.wifiOnly;
  const saveSet = () => { followSettings = { freq: $("#followFreq").value, wifiOnly: $("#followWifi").checked };
    localStorage.setItem("mlas-follow-settings", JSON.stringify(followSettings)); };
  $("#followFreq").onchange = saveSet; $("#followWifi").onchange = saveSet;
  document.querySelectorAll("[data-follow-open]").forEach((b) => b.onclick = () => openDetail(b.dataset.followOpen));
  document.querySelectorAll("[data-follow-rm]").forEach((b) => b.onclick = () => {
    delete follows[b.dataset.followRm]; saveFollows(); openFollows(); render(); });
  const fs = $("#followSeen"); if (fs) fs.onclick = () => {
    items.forEach((i) => { if (i.version) follows[i.id].version = i.version; });
    saveFollows(); openFollows(); render(); };
}
function openDownloads() {
  openPanel(`最近下载（${downloads.length}）`, `
    <p class="orig-desc">只保存在本机浏览器，最多 40 条。</p>
    ${downloads.length ? downloads.map((d) => `<div class="src-row"><b>${esc(d.name)}</b>
      <span class="pkg">${esc(d.version)} · ${esc(d.source)} · ${esc(d.at)}</span>
      <a href="${esc(d.url)}" target="_blank" rel="noopener">重新下载</a></div>`).join("")
      : '<p class="empty" style="padding:26px 0">还没有下载记录。</p>'}
    <div class="d-actions"><button class="btn ghost" id="dlClear" ${downloads.length ? "" : "disabled"}>清空记录</button></div>`);
  const c = $("#dlClear"); if (c) c.onclick = () => {
    const old = downloads; downloads = []; saveDownloads(); openDownloads(); renderUtility();
    showUndo("下载记录已清空", () => { downloads = old; saveDownloads(); renderUtility(); }); };
}
async function openHealth() {
  openPanel("来源健康状态", '<p class="orig-desc">正在读取每日同步记录…</p>');
  try {
    const h = await fetch("data/source-health.json").then((r) => r.json());
    openPanel("来源健康状态", `
      <p class="orig-desc">数据来自每日同步日志，生成于 ${esc((h.generatedAt || "").slice(0, 16).replace("T", " "))} UTC。</p>
      <div class="cmp-wrap"><table class="cmp src-cmp">
      <tr><th>数据源</th><th>状态</th><th>条数</th><th>最近同步</th></tr>
      ${h.sources.map((s) => `<tr><td><b>${esc(s.source)}</b></td>
        <td>${s.ok ? '<span class="ver-latest">正常</span>' : '<span class="ver-lag">异常</span>'}</td>
        <td>${s.count}</td><td>${esc((s.generatedAt || "—").slice(0, 16).replace("T", " "))}</td></tr>`).join("")}
      </table></div>
      <p class="orig-desc">目录内各来源条数：${Object.entries(h.catalogSources || {})
        .sort((a, b) => b[1] - a[1]).map(([k, v]) => `${esc(k)} ${v}`).join(" · ")}</p>`);
  } catch (e) {
    openPanel("来源健康状态", '<p class="empty" style="padding:26px 0">健康记录暂未生成，明日同步后可见。</p>');
  }
}
function openShortcuts() {
  openPanel("键盘快捷键", `<ul class="perm-list">
    <li><code>/</code> 或 <code>Ctrl+K</code> — 聚焦搜索框</li>
    <li><code>Esc</code> — 关闭详情/面板</li>
    <li><code>?</code> — 打开本帮助</li></ul>
    <p class="orig-desc">严选口径：精选层 + 官方仓库 + 近2年更新 + 有中文说明 + 检测通过或验证等级为官方/作者，满足才标「严选」。</p>
    <p class="orig-desc">路线图：安卓客户端 + Shizuku 静默安装、免登录评价、下载量统计、个性化推荐。</p>`);
}
function renderUtility() {
  const el = $("#utilityRow"); if (!el) return;
  const newCount = curated.filter((i) => followNew(i)).length;
  const util = [
    ["basket", "box", t().utilBasket, basket.size || "", "orange"],
    ["follows", "heart", t().utilFollows, newCount ? `新${newCount}` : (Object.keys(follows).length || ""), "pink"],
    ["downloads", "download", t().utilDownloads, downloads.length || "", "green"],
    ["health", "shield", t().utilHealth, "", "teal"],
    ["keys", "gear", t().utilKeys.replace(" ?", ""), "", "violet"],
  ];
  el.innerHTML = util.map(([id, icon, label, badge, tone]) =>
    `<button data-util="${id}" class="util-tile">
      <span class="util-ico" style="background:linear-gradient(145deg,${TONES[tone]})">${svgIcon(icon)}</span>
      <span class="util-lab">${label}</span>${badge !== "" ? `<span class="util-badge">${badge}</span>` : ""}
    </button>`).join("");
  el.querySelectorAll("[data-util]").forEach((b) => b.onclick = () => {
    ({ basket: openBasket, follows: openFollows, downloads: openDownloads,
       health: openHealth, keys: openShortcuts })[b.dataset.util]();
  });
}
document.addEventListener("keydown", (e) => {
  const tag = (document.activeElement || {}).tagName;
  const typing = tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
    e.preventDefault(); $("#search").focus(); $("#search").select(); return;
  }
  if (typing) return;
  if (e.key === "/") { e.preventDefault(); $("#search").focus(); }
  else if (e.key === "?") { openShortcuts(); }
  else if (e.key === "Escape") { closeDetail(); }
});
function checkFollowUpdates() {
  const last = +(localStorage.getItem("mlas-follow-checked") || 0);
  const gap = { open: 0, daily: 864e5, weekly: 7 * 864e5 }[followSettings.freq] || 0;
  if (Date.now() - last < gap) return;
  if (followSettings.wifiOnly) {
    const conn = navigator.connection || {};
    if (conn.type && !["wifi", "ethernet"].includes(conn.type)) return;
  }
  localStorage.setItem("mlas-follow-checked", String(Date.now()));
  const updated = curated.filter((i) => followNew(i));
  if (updated.length) {
    const b = $("#favBanner"); b.hidden = false;
    b.textContent = "关注的软件有新版：" + updated.map((i) =>
      `${i.name} 新版 ${follows[i.id].version} → ${i.version}`).join("；") + "（点上方「关注」查看）";
  }
  renderUtility();
}

/* ---- 事件 ---- */
document.querySelectorAll("[data-lang]").forEach((b) => b.onclick = () => {
  lang = b.dataset.lang; localStorage.setItem("mlas-lang", lang); render(); });
document.querySelectorAll("[data-tier]").forEach((b) => b.onclick = async () => {
  state.tier = b.dataset.tier; state.page = 1;
  if (state.tier === "full") await ensureFull();
  render(); });
$("#themeBtn").onclick = () => {
  themeMode = themeMode === "auto" ? "light" : themeMode === "light" ? "dark" : "auto";
  if (themeMode === "auto") localStorage.removeItem("mlas-theme-mode");
  else localStorage.setItem("mlas-theme-mode", themeMode);
  localStorage.removeItem("mlas-theme");
  theme = themeMode === "auto" ? sysTheme() : themeMode;
  applyChrome(); };
const _isb = $("#iconStyleBtn"); if (_isb) _isb.onclick = openIconStylePanel;
$("#filterBtn").onclick = () => { const fp = $("#filterPanel");
  fp.hidden = !fp.hidden;
  if (!fp.hidden) { const f = fp.querySelector("select,input"); if (f) f.focus(); }
  else $("#filterBtn").focus(); };
$("#catMore").onclick = () => { state.catsExpanded = !state.catsExpanded; renderFilters(); };
$("#loadMore").onclick = () => { state.page += 1; render(); };
let searchTimer = null;
$("#search").oninput = (e) => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(async () => {
    state.q = e.target.value; state.page = 1;
    if (state.q.trim().length>=2){try{const c=JSON.parse(localStorage.getItem("mlas-search-counts")||"{}");
      c[state.q.trim()]=(c[state.q.trim()]||0)+1;localStorage.setItem("mlas-search-counts",JSON.stringify(c));}catch{}}
    if (state.q.trim()) await ensureFull();
    render();
  }, 200);
};
$("#sort").onchange = (e) => { state.sort = e.target.value; state.page = 1; render(); };
$("#verifyFilter").onchange = (e) => { state.verify = e.target.value; state.page = 1; render(); };
$("#managerFilter").onchange = (e) => { state.manager = e.target.value; state.page = 1; render(); };
$("#sourceFilter").onchange = async (e) => {
  state.source = e.target.value; state.page = 1;
  if (state.source !== "all") await ensureFull();
  render(); };
$("#onlyOpen").onchange = (e) => { state.onlyOpen = e.target.checked; state.page = 1; render(); };
$("#archFilter").onchange = (e) => { state.arch = e.target.value; state.page = 1; render(); };
$("#sizeFilter").onchange = (e) => { state.size = e.target.value; state.page = 1; render(); };
$("#exportBtn").onclick = async () => { await ensureFull(); await hydrate([...favs]); exportScript(); };
$("#fontBtn").onclick = () => { const on=document.body.classList.toggle("large-font");
  localStorage.setItem("mlas-large-font", on?"1":""); };
if (localStorage.getItem("mlas-large-font")) document.body.classList.add("large-font");
$("#onlyFav").onchange = (e) => { state.onlyFav = e.target.checked; state.page = 1; render(); };
$("#priceFilter").onchange = (e) => { state.price = e.target.value; state.page = 1; render(); };
$("#recentFilter").onchange = (e) => { state.recent = e.target.value; state.page = 1; render(); };
$("#onlyZh").onchange = (e) => { state.onlyZh = e.target.checked; state.page = 1; render(); };
$("#onlyRating4").onchange = (e) => { state.onlyRating4 = e.target.checked; state.page = 1; render(); };

const aboutLink=$("#aboutLink"); if(aboutLink) aboutLink.onclick=(e)=>{e.preventDefault();
  $("#drawer").innerHTML=`<button class="close" id="drawerClose" aria-label="${t().close}">${btnIco("x","red")}</button>
  <h2 style="margin-bottom:12px">帮助 / 关于</h2><div class="full-desc">
  <p><b>收录规则</b>：开放源全量同步，闭源商店精选收录，下载优先官网直链、其次标注来源的第三方直链（包名核对），不托管安装包；病毒木马、窃取个人资料、盗号钓鱼、破解盗版、外挂作弊一律不收。含追踪/广告的如实标注，不承诺绝对安全。</p>
  <p><b>评价</b>：本站评价用 GitHub 登录，好评差评各置顶点赞最高一条；外部商店评论只用官方接口摘录并标注出处。</p>
  <p><b>上传软件</b>：点页脚“上传软件”提交，自动检测病毒与数据上传风险，公开源码且检测通过可自动同意，闭源或敏感权限多转人工确认。</p>
  <p><b>下架/纠错</b>：详情页“报告错误”或仓库 Issue，权利人可申请下架。</p>
  <p><b>联系</b>：GitHub 仓库 Issues。</p></div>`;
  $("#drawerWrap").hidden=false;document.body.style.overflow="hidden";
  $("#drawerClose").onclick=closeDetail;};
Promise.all([
  fetch("data/catalog.json").then((r) => r.json()),
  fetch("data/categories.json").then((r) => r.json()),
  ReviewSource.load(),
]).then(async ([catalog, cats, reviews]) => {
  curated = catalog.items; meta = catalog; categories = cats; reviewsData = reviews;
  fetch("data/direct-links.json").then((r)=>r.json()).then((d)=>{
    Object.values(d.links||{}).forEach((v)=>{ directLinks[v.package]=v; directLinks[v.name]=v; });
    render();
  }).catch(()=>{});
  fetch("data/recheck.json").then((r) => r.json()).then((rc) => {
    (rc.results || []).forEach((x) => { recheckMap[x.id] = { ...x, checkedAt: (rc.checkedAt || "").slice(0, 10) }; });
  }).catch(() => {});
  render(); checkFollowUpdates();
  try {
    const seen = JSON.parse(localStorage.getItem("mlas-seen") || "{}");
    const updated = curated.filter((i) => favs.has(i.id) && seen[i.id] && i.version && seen[i.id] !== i.version);
    if (updated.length) { const b = $("#favBanner"); b.hidden = false;
      b.textContent = "你收藏的软件有新版：" + updated.map((i) => i.name + " " + seen[i.id] + " → " + i.version).join("；"); }
    curated.forEach((i) => { if (favs.has(i.id) && i.version) seen[i.id] = i.version; });
    localStorage.setItem("mlas-seen", JSON.stringify(seen));
  } catch {}
  const fm = location.hash.match(/^#fav=(.+)$/);
  if (fm) { fm[1].split(",").map(decodeURIComponent).forEach((id)=>favs.add(id));
    localStorage.setItem("mlas-favs", JSON.stringify([...favs]));
    state.onlyFav = true; $("#onlyFav").checked = true; render(); }
  const m = location.hash.match(/^#app\/(.+)$/);
  if (m) { const id = decodeURIComponent(m[1]);
    if (!allItems().some((i) => i.id === id)) await ensureFull();
    openDetail(id); }
  if ("serviceWorker" in navigator) {
    // 自动更新：主动查新版 SW，新版接管后自动刷新一次（10 秒内不重复，防循环）
    const hadController = !!navigator.serviceWorker.controller;
    const reloadOnce = () => {
      const last = +sessionStorage.getItem("mlas-sw-reload") || 0;
      if (Date.now() - last < 10000) return;
      sessionStorage.setItem("mlas-sw-reload", String(Date.now()));
      location.reload();
    };
    navigator.serviceWorker.addEventListener("controllerchange", () => { if (hadController) reloadOnce(); });
    navigator.serviceWorker.addEventListener("message", (e) => {
      if (e.data && e.data.type === "sw-updated" && hadController) reloadOnce();
    });
    navigator.serviceWorker.register("sw.js", { updateViaCache: "none" })
      .then((reg) => reg.update()).catch(() => {});
  }
}).catch((err) => { $("#empty").hidden = false;
  $("#empty").textContent = "数据加载失败：" + err.message; });

/* 动态光影控制：页面隐藏停动画、精选离屏停扫光、滚动驱动卡片光泽视差。
   全部 rAF 节流 + passive 监听，低耗电；减动效用户不驱动视差。 */
(() => {
  const root = document.documentElement;
  document.addEventListener("visibilitychange", () => {
    root.classList.toggle("page-hidden", document.hidden);
  });
  const featured = document.querySelector(".featured");
  if (featured && "IntersectionObserver" in window) {
    new IntersectionObserver(([e]) => {
      featured.classList.toggle("sheen-off", !e.isIntersecting);
    }, { rootMargin: "80px" }).observe(featured);
  }
  // 离屏暂停熔融动画：只有视口附近的卡片/按键/图标在动，其余全停，
  // 动画层从几百降到几十，效果不减。滚动不再写根变量（旧扫光视差已废，
  // 每帧改变量会让全站卡片重绘，是卡顿源之一）。
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => {
      for (const e of entries) e.target.classList.toggle("anim-off", !e.isIntersecting);
    }, { rootMargin: "240px 0px" });
    const watch = () => document.querySelectorAll(
      ".card:not([data-anim-w]),.collection:not([data-anim-w])," +
      ".cat-tile:not([data-anim-w]),.util-tile:not([data-anim-w])")
      .forEach((el) => { el.dataset.animW = "1"; el.classList.add("anim-off"); io.observe(el); });
    watch();
    new MutationObserver(() => watch()).observe(document.body,
      { childList: true, subtree: true });
  }
})();
