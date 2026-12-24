#!/usr/bin/env python3
"""把精选条目头像本地化到 assets/appicons/<id>.webp（96px），避免热链 GitHub 头像慢/打不开。
构建时 build_site 按 id 改写 avatar 路径；下载失败的条目保留远程地址，页面有首字母 fallback。
"""
import concurrent.futures, io, json, urllib.request
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/appicons"
OUT.mkdir(parents=True, exist_ok=True)
items = json.loads((ROOT / "data/catalog.json").read_text())["items"]
todo = [i for i in items if (i.get("avatar") or "").startswith("http")
        and not (OUT / (i["id"] + ".webp")).exists()]


def fetch(it):
    try:
        req = urllib.request.Request(it["avatar"], headers={"User-Agent": "mylove-store"})
        with urllib.request.urlopen(req, timeout=20) as r:
            data = r.read()
        im = Image.open(io.BytesIO(data)).convert("RGB")
        im.thumbnail((96, 96))
        im.save(OUT / (it["id"] + ".webp"), "WEBP", quality=80)
        return it["id"], True
    except Exception as e:
        return it["id"], str(e)


if __name__ == "__main__":
    ok = fail = 0
    with concurrent.futures.ThreadPoolExecutor(16) as ex:
        for _id, res in ex.map(fetch, todo):
            if res is True:
                ok += 1
            else:
                fail += 1
                print("fail", _id, res)
    total = sum(f.stat().st_size for f in OUT.glob("*.webp"))
    print(f"avatars: 新增 {ok}，失败 {fail}，本地共 {len(list(OUT.glob('*.webp')))} 个，{total/1048576:.2f}MB")
