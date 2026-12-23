"use strict";
const $ = (s) => document.querySelector(s);
const PLATFORMS = [
  ["all", "全部", "All"], ["android", "安卓", "Android"], ["windows", "Windows", "Windows"],
  ["macos", "macOS", "macOS"], ["linux", "Linux", "Linux"], ["root", "Root模块", "Root Modules"],
  ["extension", "浏览器扩展", "Extensions"], ["ios", "iOS", "iOS"], ["jailbreak", "iOS越狱", "iOS Jailbreak"],
];
const PLAT_LABEL = Object.fromEntries(PLATFORMS.map(([id, zh, en]) => [id, { zh, en }]));
const I18N = {
  zh: { title: "My Love 软件商店", sub: "精选开源软件 · 中文说明 · 版本历史 · 每日同步",
    search: "搜索软件名 / 说明 / 作者，如：剪辑、代理、Ollama",
    sort: "排序", score: "综合推荐", stars: "星标最高", updated: "最近更新", name: "名称 A-Z",
    onlyOpen: "只看开源", onlyFav: "我的收藏", download: "下载", detail: "详情", copy: "复制链接",
    copied: "已复制", results: (n) => `共 ${n} 个软件`,
    stats: (n, c, d) => `已收录 ${n} 个精选软件 · ${c} 个分类 · 数据同步于 ${d}`,
    empty: "没有符合条件的软件，换个关键词或分类试试。",
    foot: "本站只做目录与说明，安装包来自原作者官方发布页；闭源商店应用无法全量复制，历史版本以原作者保留为准。下载前请核对作者与签名，第三方包风险自查。",
    updatedNote: "每日自动同步 GitHub 最新版本",
    version: "最新版本", updatedAt: "更新时间", license: "许可证", source: "来源",
    author: "作者", homepage: "官方主页", repo: "源码仓库", history: "版本历史与安装包",
    install: "命令行安装", risk: "安全提示：安装包由原作者发布，本站不改包、不托管。Root 模块和代理类软件权限较高，只从官方仓库下载，安装前核对 SHA-256（有显示时）与签名；不确定的先看仓库说明和 Issues。",
    pre: "预发布", noLicense: "未标注", openSource: "开源", freeware: "免费软件",
    origDesc: "原文说明", assets: "个安装包", fav: "收藏", reviews: "用户评价", good: "好评", bad: "差评",
    pinnedGood: "置顶好评", pinnedBad: "置顶差评", noReviews: "暂无评价，来写第一条吧。",
    writeReview: "写评价（需 GitHub 登录）", like: "👍 点赞", sourceFilter: "来源", allSources: "全部来源", goStore: "去官方商店下载",
    verifyFilter: "验证等级", managerFilter: "适用管理器", allLevels: "全部等级", allManagers: "全部管理器",
    vOfficial: "①官方仓库收录", vAuthor: "②知名作者原仓", vCommunity: "③社区常用", vUnverified: "④未验证",
    verifyBasis: "验证依据", managers: "适用管理器", iosRange: "支持 iOS", devices: "支持设备",
    rootType: "有根/无根", needsPC: "是否需要电脑", compat: "兼容说明",
    moduleRisk: "刷模块有变砖风险：先备份重要数据，确认与机型和系统版本兼容，模块冲突时进安全模式卸载。验证等级只代表来源可信度，不保证在你的设备上没问题。",
    jbRisk: "越狱有变砖、丢数据和失去保修的风险：先完整备份，iOS 版本与设备不在支持范围内不要试，严格按官方教程操作。",
    appleHistory: "苹果官方 API 只提供当前版本，不提供历史版本下载。",
    storeHistory: "历史版本以官方商店为准，本站不提供历史安装包下载。",
    historyNote: "历史版本来自原作者 Release；原作者删除的版本链接可能失效。",
    storeNote: "该条目来自闭源应用商店精选：本站不托管安装包、不提供历史版本，点击按钮去官方商店下载。",
    reviewNote: "评价与点赞保存在 GitHub Issues，每日同步到本站；点赞最高的好评与差评各置顶一条，新评价点赞超过置顶会自动替换。" },
  en: { title: "My Love App Store", sub: "Curated open-source apps · Full descriptions · Version history · Daily sync",
    search: "Search name / description / author, e.g. editor, proxy, Ollama",
    sort: "Sort", score: "Recommended", stars: "Most stars", updated: "Recently updated", name: "Name A-Z",
    onlyOpen: "Open source only", onlyFav: "My favorites", download: "Download", detail: "Details", copy: "Copy link",
    copied: "Copied", results: (n) => `${n} apps`,
    stats: (n, c, d) => `${n} curated apps · ${c} categories · synced ${d}`,
    empty: "No apps match. Try another keyword or category.",
    foot: "This site is a catalog only; binaries come from the original authors' release pages. Closed app stores cannot be fully mirrored, and old versions exist only while authors keep them. Verify author and signature before installing.",
    updatedNote: "Synced daily from GitHub releases",
    version: "Latest version", updatedAt: "Updated", license: "License", source: "Source",
    author: "Author", homepage: "Homepage", repo: "Repository", history: "Version history & downloads",
    install: "Install via command line", risk: "Safety: packages are published by the original authors; this site does not modify or host them. Root modules and proxy tools need high privileges — download only from the official repo and verify SHA-256/signature when shown.",
    pre: "pre-release", noLicense: "Unspecified", openSource: "Open source", freeware: "Freeware",
    origDesc: "Original description", assets: "files", fav: "Favorite", reviews: "User reviews", good: "Positive", bad: "Negative",
    pinnedGood: "Top positive", pinnedBad: "Top negative", noReviews: "No reviews yet. Be the first.",
    writeReview: "Write a review (GitHub login)", like: "👍 Like", sourceFilter: "Source", allSources: "All sources", goStore: "Get it on the official store",
    verifyFilter: "Verification", managerFilter: "Manager", allLevels: "All levels", allManagers: "All managers",
    vOfficial: "1 Official repo", vAuthor: "2 Known author", vCommunity: "3 Community", vUnverified: "4 Unverified",
    verifyBasis: "Verification basis", managers: "Managers", iosRange: "iOS support", devices: "Devices",
    rootType: "Root type", needsPC: "Needs computer", compat: "Compatibility",
    moduleRisk: "Flashing modules can brick your device: back up first and check device/Android compatibility. Verification level means source trust, not a guarantee for your device.",
    jbRisk: "Jailbreaking risks bricking, data loss and warranty: back up fully, never try on unsupported iOS/device, follow official guides only.",
    appleHistory: "Apple's API provides only the current version; no historical downloads.",
    storeHistory: "Historical versions are up to the official store; this site does not provide old packages.",
    historyNote: "History comes from author releases; deleted versions may have dead links.",
    storeNote: "Curated entry from a closed app store: this site does not host packages or old versions; use the button to get it from the official store.",
    reviewNote: "Reviews and likes live in GitHub Issues and sync here daily. The most-liked positive and negative reviews are pinned; a review with more likes replaces the pin automatically." },
};
let lang = localStorage.getItem("mlas-lang") || "zh";
let theme = localStorage.getItem("mlas-theme") || "light";
let favs = new Set(JSON.parse(localStorage.getItem("mlas-favs") || "[]"));
let items = [], categories = [], generatedAt = "", reviewsData = { apps: {} };
let state = { platform: "all", category: "all", q: "", sort: "score", onlyOpen: false, onlyFav: false, source: "all", verify: "all", manager: "all" };

const t = () => I18N[lang === "en" ? "en" : "zh"];
const descOf = (it) => (lang === "zh" ? it.zh : (it.en || it.zh));
const catLabel = (c) => (lang === "en" ? c.en : c.zh);
const platLabel = (p) => (PLAT_LABEL[p] ? (lang === "en" ? PLAT_LABEL[p].en : PLAT_LABEL[p].zh) : p);
const fmtStars = (n) => (n >= 1000 ? (n / 1000).toFixed(1).replace(/\.0$/, "") + "k" : "" + n);
const fmtSize = (n) => n > 1048576 ? (n / 1048576).toFixed(1) + " MB" : Math.max(1, Math.round(n / 1024)) + " KB";
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const score = (it) => Math.log10(it.stars + 10) * 10 + (Date.parse(it.updatedAt) > Date.now() - 180 * 864e5 ? 5 : 0);

function applyChrome() {
  document.documentElement.lang = lang === "en" ? "en" : "zh-CN";
  document.documentElement.dataset.theme = theme;
  $("#themeBtn").textContent = theme === "dark" ? "☀️" : "🌙";
  document.querySelectorAll("[data-lang]").forEach((b) => b.classList.toggle("on", b.dataset.lang === lang));
  $("#siteTitle").textContent = t().title;
  $("#siteSub").textContent = t().sub;
  $("#search").placeholder = t().search;
  $("#sortLabel").textContent = t().sort;
  const opts = $("#sort").options;
  opts[0].textContent = t().score; opts[1].textContent = t().stars;
  opts[2].textContent = t().updated; opts[3].textContent = t().name;
  $("#onlyOpenLabel").textContent = t().onlyOpen;
  $("#sourceLabel").textContent = t().sourceFilter;
  $("#verifyLabel").textContent = t().verifyFilter;
  $("#managerLabel").textContent = t().managerFilter;
  renderSourceFilter(); renderVerifyFilter(); renderManagerFilter();
  $("#onlyFavLabel").textContent = t().onlyFav;
  $("#empty").textContent = t().empty;
  $("#footNote").textContent = t().foot;
  $("#updatedNote").textContent = t().updatedNote;
  const usedCats = new Set(items.map((i) => i.category)).size;
  $("#stats").textContent = t().stats(items.length, usedCats, (generatedAt || "").slice(0, 10));
}

function renderFilters() {
  const platCount = (p) => p === "all" ? items.length : items.filter((i) => i.platforms.includes(p)).length;
  $("#platforms").innerHTML = PLATFORMS.filter(([p]) => p === "all" || platCount(p) > 0)
    .map(([p]) => `<button class="chip ${state.platform === p ? "on" : ""}" data-plat="${p}">${esc(platLabel(p))}<b>${platCount(p)}</b></button>`).join("");
  const inPlat = items.filter((i) => state.platform === "all" || i.platforms.includes(state.platform));
  const catCount = (c) => inPlat.filter((i) => i.category === c).length;
  const allLabel = lang === "en" ? "All categories" : "全部分类";
  $("#categories").innerHTML =
    `<button class="chip ${state.category === "all" ? "on" : ""}" data-cat="all">${allLabel}<b>${inPlat.length}</b></button>` +
    categories.filter((c) => catCount(c.id) > 0)
      .map((c) => `<button class="chip ${state.category === c.id ? "on" : ""}" data-cat="${c.id}">${esc(catLabel(c))}<b>${catCount(c.id)}</b></button>`).join("");
  document.querySelectorAll("[data-plat]").forEach((b) => b.onclick = () => { state.platform = b.dataset.plat; state.category = "all"; render(); });
  document.querySelectorAll("[data-cat]").forEach((b) => b.onclick = () => { state.category = b.dataset.cat; render(); });
}

function filtered() {
  const q = state.q.trim().toLowerCase();
  let list = items.filter((i) =>
    (state.platform === "all" || i.platforms.includes(state.platform)) &&
    (state.category === "all" || i.category === state.category) &&
    (!state.onlyOpen || i.openSource) &&
    (state.source === "all" || i.source === state.source) &&
    (state.verify === "all" || (i.verify || "unverified") === state.verify) &&
    (state.manager === "all" || (i.managers || []).includes(state.manager)) &&
    (!state.onlyFav || favs.has(i.id)) &&
    (!q || [i.name, i.fullName, i.author, i.zh, i.en, ...(i.topics || [])].join(" ").toLowerCase().includes(q)));
  const by = { score: (a, b) => score(b) - score(a), stars: (a, b) => b.stars - a.stars,
    updated: (a, b) => (b.updatedAt || "").localeCompare(a.updatedAt || ""),
    name: (a, b) => a.name.localeCompare(b.name) };
  return list.sort(by[state.sort]);
}

function card(it) {
  const cat = categories.find((c) => c.id === it.category);
  return `<article class="card" data-id="${esc(it.id)}">
    <div class="card-head">
      ${it.avatar ? `<img class="avatar" src="${esc(it.avatar)}" alt="" loading="lazy" onerror="this.style.visibility='hidden'">` : `<span class="avatar initial">${esc(it.name.slice(0,1))}</span>`}
      <div><h3>${esc(it.name)}</h3><p class="author">${esc(it.author)} · ${esc(it.source)}</p></div>
      <button class="fav ${favs.has(it.id) ? "on" : ""}" data-fav="${esc(it.id)}" aria-label="${t().fav}">${favs.has(it.id) ? "♥" : "♡"}</button>
    </div>
    <p class="desc">${esc(descOf(it))}</p>
    <div class="tags">
      ${cat ? `<span class="tag">${esc(catLabel(cat))}</span>` : ""}
      ${it.platforms.map((p) => `<span class="tag plat">${esc(platLabel(p))}</span>`).join("")}
      ${it.verify ? `<span class="tag">${esc(verifyLabel(it.verify))}</span>` : ""}
      <span class="tag plat">${it.openSource ? t().openSource : t().freeware}${it.license ? " · " + esc(it.license) : ""}</span>
    </div>
    <div class="meta">
      ${it.stars ? `<span>★ ${fmtStars(it.stars)}</span><span>⑂ ${fmtStars(it.forks)}</span>` : ""}
      <span>${esc(it.version)}</span><span>${esc(it.updatedAt)}</span>
    </div>
    <div class="card-actions">
      <a class="btn" href="${esc(it.downloadUrl)}" target="_blank" rel="noopener" onclick="event.stopPropagation()">${it.storeEntry ? t().goStore : t().download}</a>
      <button class="btn ghost" data-copy="${esc(it.repoUrl)}">${t().copy}</button>
    </div>
  </article>`;
}

function render() {
  applyChrome();
  renderFilters();
  const list = filtered();
  $("#resultCount").textContent = t().results(list.length);
  $("#grid").innerHTML = list.map(card).join("");
  $("#empty").hidden = list.length > 0;
  document.querySelectorAll(".card").forEach((el) => el.onclick = () => openDetail(el.dataset.id));
  document.querySelectorAll("[data-fav]").forEach((b) => b.onclick = (e) => {
    e.stopPropagation();
    favs.has(b.dataset.fav) ? favs.delete(b.dataset.fav) : favs.add(b.dataset.fav);
    localStorage.setItem("mlas-favs", JSON.stringify([...favs]));
    render();
  });
  document.querySelectorAll("[data-copy]").forEach((b) => b.onclick = (e) => { e.stopPropagation(); copyText(b.dataset.copy, b); });
}

async function copyText(text, btn) {
  try { await navigator.clipboard.writeText(text); } catch { prompt("", text); return; }
  if (btn) { const old = btn.textContent; btn.textContent = t().copied; setTimeout(() => btn.textContent = old, 1200); }
}

function installCmds(it) {
  const map = { winget: (v) => `winget install ${v}`, brew: (v) => `brew install --cask ${v}`, scoop: (v) => `scoop install ${v}` };
  return Object.entries(it.install || {}).filter(([k]) => map[k])
    .map(([k, v]) => `<div class="install-cmd"><span>${esc(map[k](v))}</span><button data-cmd="${esc(map[k](v))}">${t().copy}</button></div>`).join("");
}

function openDetail(id) {
  const it = items.find((i) => i.id === id);
  if (!it) return;
  const cat = categories.find((c) => c.id === it.category);
  const extraKv = [
    it.verify ? [t().verifyBasis, verifyLabel(it.verify) + (it.verifyNote ? " · " + it.verifyNote : "")] : null,
    it.managers ? [t().managers, it.managers.join(" / ")] : null,
    it.compat ? [t().compat, it.compat] : null,
    it.iosRange ? [t().iosRange, it.iosRange] : null,
    it.devices ? [t().devices, it.devices] : null,
    it.rootType ? [t().rootType, it.rootType] : null,
    it.needsPC ? [t().needsPC, it.needsPC] : null,
  ].filter(Boolean);
  const kv = [...extraKv,
    [t().version, it.version], [t().updatedAt, it.updatedAt],
    [t().license, it.license || t().noLicense], [t().source, it.source],
    [t().author, it.author], ["★ / ⑂", `${it.stars.toLocaleString()} / ${it.forks.toLocaleString()}`],
  ].map(([k, v]) => `<div><small>${esc(k)}</small><span>${esc(v)}</span></div>`).join("");
  const history = (it.history || []).map((rel) => `<div class="rel">
      <div class="rel-head"><b>${esc(rel.version)}</b><time>${esc(rel.date)}</time>
      ${rel.prerelease ? `<span class="tag">${t().pre}</span>` : ""}
      <span class="tag plat">${rel.assets.length} ${t().assets}</span></div>
      ${rel.notes ? `<p class="notes">${esc(rel.notes)}</p>` : ""}
      ${rel.assets.map((a) => `<div class="asset"><span class="fn">${esc(a.name)}${a.arch ? ` · ${esc(a.arch)}` : ""}</span>
        <span class="sz">${fmtSize(a.size)}</span>
        <a href="${esc(a.url)}" target="_blank" rel="noopener">${t().download}</a></div>
        ${a.sha256 ? `<div class="sha">SHA-256 ${esc(a.sha256)}</div>` : ""}`).join("")}
    </div>`).join("");
  $("#drawer").innerHTML = `
    <button class="close" id="drawerClose" aria-label="Close">✕</button>
    <div class="card-head">
      ${it.avatar ? `<img class="avatar" src="${esc(it.avatar)}" alt="" onerror="this.style.visibility='hidden'">` : `<span class="avatar initial">${esc(it.name.slice(0,1))}</span>`}
      <div><h2>${esc(it.name)}</h2><p class="author">${esc(it.fullName)}</p></div>
    </div>
    <p class="full-desc">${esc(descOf(it))}</p>
    ${lang === "zh" && it.en ? `<p class="orig-desc">${t().origDesc}：${esc(it.en)}</p>` : ""}
    <div class="tags" style="margin-top:12px">
      ${cat ? `<span class="tag">${esc(catLabel(cat))}</span>` : ""}
      ${it.platforms.map((p) => `<span class="tag plat">${esc(platLabel(p))}</span>`).join("")}
      ${(it.topics || []).map((x) => `<span class="tag plat">#${esc(x)}</span>`).join("")}
    </div>
    <div class="kv">${kv}</div>
    <div class="drawer-actions">
      <a class="btn" href="${esc(it.downloadUrl)}" target="_blank" rel="noopener">${it.storeEntry ? t().goStore : t().download + " " + esc(it.version)}</a>
      <a class="btn ghost" href="${esc(it.repoUrl)}" target="_blank" rel="noopener">${t().repo}</a>
      ${it.homepage ? `<a class="btn ghost" href="${esc(it.homepage)}" target="_blank" rel="noopener">${t().homepage}</a>` : ""}
      <button class="btn ghost" id="drawerCopy">${t().copy}</button>
    </div>
    ${installCmds(it) ? `<h4>${t().install}</h4>${installCmds(it)}` : ""}
    ${it.storeEntry ? `<p class="risk">${t().storeNote}<br>${it.source === "苹果 App Store" ? t().appleHistory : t().storeHistory}</p>` : `<h4>${t().history}</h4><p class="review-note">${t().historyNote}</p>${history}`}
    ${it.type === "module" ? `<p class="risk">⚠️ ${t().moduleRisk}</p>` : ""}
    ${it.type === "jailbreak" ? `<p class="risk">⚠️ ${t().jbRisk}</p>` : ""}
    <h4>${t().reviews}</h4><div id="reviewBox">${reviewHtml(it)}</div>
    <p class="risk">${t().risk}</p>`;
  $("#drawerWrap").hidden = false;
  document.body.style.overflow = "hidden";
  $("#drawerClose").onclick = closeDetail;
  $("#drawerCopy").onclick = (e) => copyText(it.repoUrl, e.target);
  bindReviewTabs(it);
  document.querySelectorAll("[data-cmd]").forEach((b) => b.onclick = () => copyText(b.dataset.cmd, b));
}
function closeDetail() { $("#drawerWrap").hidden = true; document.body.style.overflow = ""; }
$("#drawerMask").onclick = closeDetail;
document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeDetail(); });

document.querySelectorAll("[data-lang]").forEach((b) => b.onclick = () => {
  lang = b.dataset.lang; localStorage.setItem("mlas-lang", lang); render();
});
$("#themeBtn").onclick = () => {
  theme = theme === "dark" ? "light" : "dark";
  localStorage.setItem("mlas-theme", theme); applyChrome();
};
$("#search").oninput = (e) => { state.q = e.target.value; render(); };
$("#sort").onchange = (e) => { state.sort = e.target.value; render(); };
$("#verifyFilter").onchange = (e) => { state.verify = e.target.value; render(); };
$("#managerFilter").onchange = (e) => { state.manager = e.target.value; render(); };
$("#sourceFilter").onchange = (e) => { state.source = e.target.value; render(); };
$("#onlyOpen").onchange = (e) => { state.onlyOpen = e.target.checked; render(); };
$("#onlyFav").onchange = (e) => { state.onlyFav = e.target.checked; render(); };

Promise.all([
  fetch("data/catalog.json").then((r) => r.json()),
  fetch("data/categories.json").then((r) => r.json()),
  ReviewSource.load(),
]).then(([catalog, cats, reviews]) => {
  items = catalog.items; generatedAt = catalog.generatedAt; categories = cats; reviewsData = reviews;
  render();
}).catch((err) => { $("#empty").hidden = false; $("#empty").textContent = "数据加载失败：" + err.message; });

/* ---- 评价区：好/差两栏，置顶各一条（点赞最高，自动替换） ---- */
let reviewTab = "good";
function reviewCard(r, pinnedLabel) {
  const stars = r.stars ? "★".repeat(r.stars) + "☆".repeat(5 - r.stars) : "";
  return `<div class="review ${pinnedLabel ? "pinned" : ""}">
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
  const entry = (reviewsData.apps || {})[it.id];
  const reviews = entry ? entry.reviews : [];
  const good = reviews.filter((r) => r.kind === "good");
  const bad = reviews.filter((r) => r.kind === "bad");
  const kind = reviewTab;
  const pinned = pickPinned(reviews, kind);
  const rest = sortRest(reviews, kind, pinned);
  const pinLabel = kind === "good" ? t().pinnedGood : t().pinnedBad;
  return `<div class="review-tabs">
      <button data-rtab="good" class="${kind === "good" ? "on" : ""}">👍 ${t().good} ${good.length}</button>
      <button data-rtab="bad" class="${kind === "bad" ? "on" : ""}">👎 ${t().bad} ${bad.length}</button>
      <a class="btn ghost write-review" href="${esc(ReviewSource.writeUrl(it, entry))}" target="_blank" rel="noopener">${t().writeReview}</a>
    </div>
    ${pinned ? reviewCard(pinned, pinLabel) : ""}
    ${rest.map((r) => reviewCard(r, "")).join("")}
    ${!pinned && !rest.length ? `<p class="empty" style="padding:26px 0">${t().noReviews}</p>` : ""}
    <p class="review-note">${t().reviewNote}</p>`;
}
function bindReviewTabs(it) {
  document.querySelectorAll("[data-rtab]").forEach((b) => b.onclick = () => {
    reviewTab = b.dataset.rtab;
    $("#reviewBox").innerHTML = reviewHtml(it);
    bindReviewTabs(it);
  });
}

function renderSourceFilter() {
  const sel = $("#sourceFilter");
  const counts = {};
  items.forEach((i) => counts[i.source] = (counts[i.source] || 0) + 1);
  const cur = state.source;
  sel.innerHTML = `<option value="all">${t().allSources} (${items.length})</option>` +
    Object.entries(counts).sort((a, b) => b[1] - a[1])
      .map(([src, n]) => `<option value="${esc(src)}">${esc(src)} (${n})</option>`).join("");
  sel.value = counts[cur] ? cur : "all";
  state.source = sel.value;
}

const VERIFY_LEVELS = ["official", "author", "community", "unverified"];
function verifyLabel(v) {
  return { official: t().vOfficial, author: t().vAuthor, community: t().vCommunity, unverified: t().vUnverified }[v] || v;
}
function renderVerifyFilter() {
  const sel = $("#verifyFilter");
  const counts = {};
  items.forEach((i) => { const v = i.verify || "unverified"; counts[v] = (counts[v] || 0) + 1; });
  sel.innerHTML = `<option value="all">${t().allLevels} (${items.length})</option>` +
    VERIFY_LEVELS.filter((v) => counts[v]).map((v) => `<option value="${v}">${verifyLabel(v)} (${counts[v]})</option>`).join("");
  sel.value = counts[state.verify] ? state.verify : "all";
  state.verify = sel.value;
}
function renderManagerFilter() {
  const sel = $("#managerFilter");
  const counts = {};
  items.forEach((i) => (i.managers || []).forEach((m) => counts[m] = (counts[m] || 0) + 1));
  const total = items.filter((i) => (i.managers || []).length).length;
  sel.innerHTML = `<option value="all">${t().allManagers} (${total})</option>` +
    Object.entries(counts).sort((a, b) => b[1] - a[1])
      .map(([m, n]) => `<option value="${esc(m)}">${esc(m)} (${n})</option>`).join("");
  sel.value = counts[state.manager] ? state.manager : "all";
  state.manager = sel.value;
}
