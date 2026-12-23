#!/usr/bin/env python3
"""坏链每日巡检：抽查精选条目下载链接 HEAD 状态，记录失效链接。"""
import json, os, urllib.request, urllib.error
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cat=json.load(open(os.path.join(ROOT,"data","catalog.json"),encoding="utf-8"))
bad=[]
for it in cat["items"][:200]:
    url=it.get("downloadUrl") or ""
    if not url.startswith("https://"): continue
    try:
        req=urllib.request.Request(url,method="HEAD",headers={"User-Agent":"mylove-linkcheck"})
        with urllib.request.urlopen(req,timeout=15) as r:
            if r.status>=400: bad.append({"id":it["id"],"url":url,"status":r.status})
    except urllib.error.HTTPError as e:
        if e.code in (404,410): bad.append({"id":it["id"],"url":url,"status":e.code})
    except Exception: pass
json.dump({"bad":bad},open(os.path.join(ROOT,"data","linkcheck.json"),"w"),ensure_ascii=False)
print("bad links:",len(bad))
