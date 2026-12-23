"use strict";
/* 评价系统适配层：当前数据源 = GitHub Issues（data/reviews.json 每日同步）。
   以后换自建后端免登录评价时，只需替换 loadReviews 的实现，UI 不变。
   置顶规则：好评/差评各取点赞最高的一条置顶；同赞时更早发表者优先（先到先得，防刷榜抖动）。
   其余评价按点赞降序，同赞按发表时间新到旧。每次同步/读取时重新计算，
   任何评价点赞超过现置顶即自动替换置顶。 */
const ReviewSource = {
  kind: "github-issues",
  repo: "758126826/mylove-app-store",
  async load() {
    try {
      const r = await fetch("data/reviews.json");
      if (!r.ok) return { apps: {} };
      return await r.json();
    } catch { return { apps: {} }; }
  },
  writeUrl(app, existing) {
    if (existing && existing.issueUrl) return existing.issueUrl;
    const title = `[评价] ${app.id} ${app.name}`;
    const body = [
      "<!-- 在下面写你的评价，保留【好评】或【差评】标记，二选一删掉另一个 -->",
      "【好评】",
      "星级：5",
      `所用版本：${app.version || ""}`,
      "设备/系统：",
      "优点/问题：",
      "",
      "（差评请写清具体问题：什么版本、什么设备、怎么复现。点赞请给评论点 👍）",
    ].join("\n");
    return `https://github.com/${this.repo}/issues/new?labels=review&title=${encodeURIComponent(title)}&body=${encodeURIComponent(body)}`;
  },
};

function pickPinned(reviews, kind) {
  const list = reviews.filter((r) => r.kind === kind);
  if (!list.length) return null;
  return [...list].sort((a, b) => b.likes - a.likes || String(a.createdAt).localeCompare(String(b.createdAt)))[0];
}
function sortRest(reviews, kind, pinned) {
  return reviews.filter((r) => r.kind === kind && (!pinned || r.id !== pinned.id))
    .sort((a, b) => b.likes - a.likes || String(b.createdAt).localeCompare(String(a.createdAt)));
}
if (typeof module !== "undefined") module.exports = { ReviewSource, pickPinned, sortRest };
