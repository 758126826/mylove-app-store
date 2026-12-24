#!/usr/bin/env python3
"""精选条目定期复检（免下载远程体检优先）：
对精选条目最新资产先发 HTTP Range 请求只读包头（前 64KB），
核对远端大小（Content-Range 总长）与目录记录是否一致；
Range 不支持/失败时退回 HEAD 全量核验。结果记录 data/recheck.json。
VT 有 key 且检出>=3 时写入 data/blocklist.json 自动下架（merge 时排除）。
每轮抽查上限 RECHECK_LIMIT（默认 160，按日期轮换起点，覆盖全部精选）。"""
import concurrent.futures, datetime, json, os, urllib.request, urllib.error
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n, d):
    p = os.path.join(ROOT, "data", n)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else d

def probe(url, expect_size):
    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "mylove-recheck", "Range": "bytes=0-65535"})
        with urllib.request.urlopen(req, timeout=20) as r:
            r.read(65536)
            cr = r.headers.get("Content-Range", "")
            total = None
            if "/" in cr and cr.rsplit("/", 1)[1].isdigit():
                total = int(cr.rsplit("/", 1)[1])
            elif r.headers.get("Content-Length", "").isdigit() and r.status == 200:
                total = int(r.headers["Content-Length"])
            method = "range" if r.status == 206 else "range-full"
            return (method, "ok" if (not expect_size or total in (None, expect_size)) else "size-mismatch", total)
    except urllib.error.HTTPError as e:
        if e.code in (404, 410):
            return ("range", "gone", None)
    except Exception:
        pass
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "mylove-recheck"})
        with urllib.request.urlopen(req, timeout=20) as r:
            total = int(r.headers["Content-Length"]) if r.headers.get("Content-Length", "").isdigit() else None
            return ("head", "ok" if (not expect_size or total in (None, expect_size)) else "size-mismatch", total)
    except urllib.error.HTTPError as e:
        return ("head", "gone" if e.code in (404, 410) else f"http-{e.code}", None)
    except Exception as e:
        return ("head", "error:" + type(e).__name__, None)

def main():
    cat = load("catalog.json", {"items": []})
    blocked = load("blocklist.json", [])
    vt = os.environ.get("VT_API_KEY", "")
    targets = []
    for it in cat["items"]:
        hist = it.get("history") or []
        if hist and hist[0].get("assets"):
            a = hist[0]["assets"][0]
            if (a.get("url") or "").startswith("https://"):
                targets.append((it, a))
    limit = int(os.environ.get("RECHECK_LIMIT", "160"))
    if len(targets) > limit:
        start = datetime.date.today().toordinal() * limit % len(targets)
        targets = (targets + targets)[start:start + limit]
    def work(pair):
        it, a = pair
        method, status, total = probe(a["url"], a.get("size"))
        return {"id": it["id"], "name": it["name"], "version": it.get("version", ""),
                "method": method, "status": status, "remoteSize": total,
                "catalogSize": a.get("size"), "sha256": a.get("sha256", "")}
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        results = list(ex.map(work, targets))
    changed = []
    for r in results:
        if r["status"] != "ok":
            changed.append(f'{r["id"]} {r["method"]} {r["status"]}')
        sha = r.get("sha256")
        if vt and sha:
            try:
                req = urllib.request.Request(f"https://www.virustotal.com/api/v3/files/{sha}",
                                             headers={"x-apikey": vt})
                with urllib.request.urlopen(req, timeout=20) as resp:
                    d = json.load(resp)
                st = d["data"]["attributes"]["last_analysis_stats"]
                if st.get("malicious", 0) + st.get("suspicious", 0) >= 3 and r["id"] not in blocked:
                    blocked.append(r["id"]); changed.append(r["id"] + " VT检出已下架")
            except Exception:
                pass
    json.dump(blocked, open(os.path.join(ROOT, "data", "blocklist.json"), "w"), ensure_ascii=False)
    ok = sum(1 for r in results if r["status"] == "ok")
    json.dump({"checkedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "checked": len(results), "ok": ok,
               "range": sum(1 for r in results if r["method"] == "range"),
               "changed": changed, "results": results},
              open(os.path.join(ROOT, "data", "recheck.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"recheck checked={len(results)} ok={ok} changed={len(changed)} blocked={blocked}")

if __name__ == "__main__":
    main()
