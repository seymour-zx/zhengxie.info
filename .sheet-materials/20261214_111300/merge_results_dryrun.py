# -*- coding: utf-8 -*-
"""合并 inventory.json（329站）与 result_1..6.jsonl（联网查证的url/basis），产出 final_cards.json/csv。
同时输出分类清单，供 nav.xlsx 配置 sheet 新增分类使用。不读写任何 xlsx。"""
import json, csv, os, glob

D = os.path.dirname(os.path.abspath(__file__))
inv = json.load(open(os.path.join(D, "inventory.json"), encoding="utf-8"))

# 读所有 result
res = {}
for f in sorted(glob.glob(os.path.join(D, "result_*.jsonl"))):
    for line in open(f, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        o = json.loads(line)
        res[o["id"]] = o

missing = [v["id"] for v in inv if v["id"] not in res]
extra = [k for k in res if k not in {v["id"] for v in inv}]

final = []
for v in inv:
    r = res.get(v["id"], {})
    url = (r.get("url") or "").strip()
    basis = (r.get("basis") or "").strip()
    final.append({
        "id": v["id"],
        "name": v["name"],
        "cat": v["cat"],
        "src": "+".join(v["src"]),
        "desc": v["desc"],
        "url": url,
        "basis": basis,
    })

json.dump(final, open(os.path.join(D, "final_cards.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
with open(os.path.join(D, "final_cards.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "name", "cat", "src", "desc", "url", "basis"])
    for v in final:
        w.writerow([v["id"], v["name"], v["cat"], v["src"], v["desc"], v["url"], v["basis"]])

from collections import Counter
cats = Counter(v["cat"] for v in final)
with_url = [v for v in final if v["url"]]
no_url = [v for v in final if not v["url"]]
json.dump(sorted(cats.keys()), open(os.path.join(D, "new_cats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

print("inventory 总数:", len(inv))
print("result 文件数:", len(glob.glob(os.path.join(D, "result_*.jsonl"))), "result 条数:", len(res))
print("缺失 id:", missing)
print("多余 id:", extra)
print("final 总数:", len(final))
print("有 URL:", len(with_url), "| 留空:", len(no_url), "| 命中率: %.1f%%" % (100*len(with_url)/len(final)))
print("分类分布:", dict(cats))
print("有原文描述:", sum(1 for v in final if v["desc"]))
print("\n留空样例(前20):")
for v in no_url[:20]:
    print("  #%d %s [%s] - %s" % (v["id"], v["name"], v["cat"], v["basis"][:40]))
