# -*- coding: utf-8 -*-
"""诊断 cards.unified.xlsx 中 卡片排序 vs 行类排序 的差异分布与 skipped 行样本。"""
import os, collections
import openpyxl

XLSX = r"C:\Universal Space\zhengxie.info\.build\build_homeplus\cards.unified.xlsx"
wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
ws = wb.worksheets[0]
it = ws.iter_rows(values_only=True)
hdr = list(next(it))
idx = {n: i for i, n in enumerate(hdr)}
ic, il, ip, itt = idx["卡片排序"], idx["行类排序"], idx["页面路径"], idx["卡片标题"]

def toint(v):
    try:
        return int(v)
    except (ValueError, TypeError):
        return None

diff_by_page = collections.Counter()
skip_by_page = collections.Counter()
skip_sample = []
diff_detail = []
for n, r in enumerate(it, start=2):
    c = r[ic] if ic < len(r) else None
    l = r[il] if il < len(r) else None
    page = r[ip] if ip < len(r) else None
    title = r[itt] if itt < len(r) else None
    ci, li = toint(c), toint(l)
    if ci is None or li is None:
        skip_by_page[page] += 1
        if len(skip_sample) < 15:
            skip_sample.append({"row": n, "page": page, "卡片排序": c, "行类排序": l, "标题": title})
        continue
    if ci != li:
        diff_by_page[page] += 1
        diff_detail.append({"row": n, "page": page, "卡片排序": c, "行类排序": l, "标题": title, "分类": r[idx["分类名称"]] if "分类名称" in idx else None})
wb.close()

print("=== diff 按页面 ===")
for p, n in diff_by_page.most_common():
    print(f"  {n:>4}  {p}")
print("=== diff 明细(全部) ===")
for d in diff_detail:
    print(" ", d)
print("=== skipped 按页面 ===")
for p, n in skip_by_page.most_common():
    print(f"  {n:>5}  {p}")
print("=== skipped 样本 ===")
for s in skip_sample:
    print(" ", s)
