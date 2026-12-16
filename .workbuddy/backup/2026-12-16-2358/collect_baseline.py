# -*- coding: utf-8 -*-
"""采集基线：docs 下所有 index.html 的 md5 + 分类按钮顺序；并检查 cards.unified.xlsx 两列是否同值。
用法：python collect_baseline.py <输出json路径>
"""
import os, sys, json, hashlib, re

REPO = r"C:\Universal Space\zhengxie.info"
DOCS = os.path.join(REPO, "docs")
XLSX = os.path.join(REPO, ".build", "build_homeplus", "cards.unified.xlsx")
out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "baseline.json")

pages = {}
for root, dirs, files in os.walk(DOCS):
    for f in files:
        if f == "index.html":
            p = os.path.join(root, f)
            data = open(p, "rb").read()
            s = data.decode("utf-8", "ignore")
            cats = re.findall(r'<button[^>]*class="category-btn"[^>]*data-cat="([^"]*)"', s)
            rel = os.path.relpath(p, DOCS).replace("\\", "/")
            pages[rel] = {"md5": hashlib.md5(data).hexdigest(), "cats": cats}

# 检查两列同值
col_info = None
try:
    import openpyxl
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = list(next(it))
    i_card = hdr.index("卡片排序")
    i_line = hdr.index("行类排序")
    def toint(v):
        try:
            return int(v)
        except (ValueError, TypeError):
            return None
    diff = []
    total = 0
    skipped = 0
    for r in it:
        total += 1
        c = r[i_card] if i_card < len(r) else None
        l = r[i_line] if i_line < len(r) else None
        ci, li = toint(c), toint(l)
        if ci is None or li is None:
            skipped += 1
            continue
        if ci != li:
            diff.append({"row": total + 1, "卡片排序": c, "行类排序": l})
    wb.close()
    col_info = {"total_rows": total, "skipped_nonnumeric": skipped, "diff_count": len(diff), "diff_sample": diff[:20]}
except Exception as e:
    col_info = {"error": str(e)}

result = {"pages": pages, "cols": col_info}
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)

print("页面数:", len(pages))
print("列检查:", json.dumps(col_info, ensure_ascii=False)[:2000])
print("基线 ->", out_path)
