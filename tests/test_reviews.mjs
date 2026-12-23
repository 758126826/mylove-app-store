// 置顶替换逻辑单元测试（夹具数据，仅验证算法，不进入商店展示）
// 运行: node tests/test_reviews.mjs
import { createRequire } from "module";
const { pickPinned, sortRest } = createRequire(import.meta.url)("../assets/reviews.js");
import assert from "assert";

const R = (id, kind, likes, createdAt) => ({ id, kind, likes, createdAt });

// 1. 好评置顶 = 点赞最高
let list = [R(1, "good", 3, "2026-01-01"), R(2, "good", 9, "2026-01-02"), R(3, "bad", 20, "2026-01-01")];
assert.equal(pickPinned(list, "good").id, 2);
assert.equal(pickPinned(list, "bad").id, 3);

// 2. 新评价点赞超过现置顶 -> 自动替换
list.push(R(4, "good", 10, "2026-01-03"));
assert.equal(pickPinned(list, "good").id, 4, "likes exceed pinned -> replace");

// 3. 同赞时更早发表者保留置顶
list.push(R(5, "good", 10, "2026-01-04"));
assert.equal(pickPinned(list, "good").id, 4, "tie -> earlier wins");

// 4. 其余按点赞降序，同赞新到旧，且不含置顶
const rest = sortRest(list, "good", pickPinned(list, "good"));
assert.deepEqual(rest.map((r) => r.id), [5, 2, 1]);

// 5. 无评价 -> null（前端显示真实空状态）
assert.equal(pickPinned([], "good"), null);
assert.deepEqual(sortRest([], "bad", null), []);

console.log("test_reviews: all passed");
