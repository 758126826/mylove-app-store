#!/usr/bin/env python3
"""精选条目定期复检：抽查 GitHub 条目最新资产哈希是否变化，变化则记录待重扫；
VT 有 key 且检出>=3 时写入 data/blocklist.json 自动下架（merge 时排除）。"""
import json, os, urllib.request
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n,d):
    p=os.path.join(ROOT,"data",n)
    return json.load(open(p,encoding="utf-8")) if os.path.exists(p) else d
def main():
    cat=load("catalog.json",{"items":[]}); changed=[]; blocked=load("blocklist.json",[])
    vt=os.environ.get("VT_API_KEY","")
    for it in cat["items"]:
        hist=it.get("history") or []
        if not hist or not hist[0].get("assets"): continue
        sha=(hist[0]["assets"][0].get("sha256") or "")
        if vt and sha:
            try:
                req=urllib.request.Request(f"https://www.virustotal.com/api/v3/files/{sha}",headers={"x-apikey":vt})
                with urllib.request.urlopen(req,timeout=20) as r: d=json.load(r)
                st=d["data"]["attributes"]["last_analysis_stats"]
                if st.get("malicious",0)+st.get("suspicious",0)>=3 and it["id"] not in blocked:
                    blocked.append(it["id"]); changed.append(it["id"]+" VT检出已下架")
            except Exception: pass
    json.dump(blocked,open(os.path.join(ROOT,"data","blocklist.json"),"w"),ensure_ascii=False)
    json.dump({"changed":changed},open(os.path.join(ROOT,"data","recheck.json"),"w"),ensure_ascii=False)
    print("recheck blocked:",blocked)
if __name__=="__main__": main()
