# -*- coding: utf-8 -*-
"""补链总切片 · 第一步：复用站内历史已核验映射（来自 private.xlsx 等）727 条。

规则（沿用 batch0 / batch-C 拍板）：
- 只写当前无链接的卡片，不覆盖已有 149 条。
- 精确标题匹配；一标题多 URL 取 https 优先。
- 电子报判定沿用 batch0：url 含 epaper/paper/paperindex/pc/layout → 链符标「电子报」。
- 跳转属性统一「背书传权」。
- 不写任何新编造 URL；查不到的留空。
"""
import os, glob
import openpyxl
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
CP = os.path.join(ROOT, ".build", "build_homeplus", "cards-pages")
CUR = os.path.join(CP, "互联网新闻信息稿源单位名单索引.xlsx")

# 1) 站内历史映射
M = {}
for p in glob.glob(os.path.join(CP, "*.xlsx")):
    b = os.path.basename(p)
    if b in ("互联网新闻信息稿源单位名单索引.xlsx", "cards.unified.xlsx", "pages.unified.xlsx"):
        continue
    try:
        wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
    except Exception:
        continue
    for ws in wb.worksheets:
        hdr = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1), [])]
        if not hdr or "卡片标题" not in hdr or "链接01" not in hdr:
            continue
        ti, ui = hdr.index("卡片标题"), hdr.index("链接01")
        for r in ws.iter_rows(min_row=2, values_only=True):
            t = r[ti] if ti < len(r) else None
            u = r[ui] if ui < len(r) else None
            if t and u and isinstance(u, str) and u.startswith(("http://", "https://")):
                M.setdefault(str(t).strip(), set()).add(u)

def pick(urls):
    lst = sorted(urls)
    for u in lst:
        if u.startswith("https://"):
            return u
    return lst[0]

def is_epaper(url):
    p = urlparse(url).path.lower()
    return ("epaper" in url.lower()) or ("/paper" in p) or ("paperindex" in p) or ("/pc/layout" in p)

# 2) 写入
wb = openpyxl.load_workbook(CUR)
ws = wb["模板"]
hdr = [c.value for c in ws[1]]
C_CAT, C_T, C_SYM, C_JUMP, C_URL = (hdr.index(x) for x in ("分类名称", "卡片标题", "链符01", "跳转属性", "链接01"))
written = 0
from collections import Counter
stat = Counter()
for r in range(2, ws.max_row + 1):
    t = ws.cell(r, C_T + 1).value
    if not t or ws.cell(r, C_URL + 1).value:
        continue
    t = str(t).strip()
    if t not in M:
        continue
    url = pick(M[t])
    sym = "电子报" if is_epaper(url) else "官网首页"
    ws.cell(r, C_SYM + 1).value = sym
    ws.cell(r, C_URL + 1).value = url
    ws.cell(r, C_JUMP + 1).value = "背书传权"
    written += 1
    stat[(ws.cell(r, C_CAT + 1).value, sym)] += 1
wb.save(CUR)
print("复用写入:", written, "条")
for k, v in sorted(stat.items()):
    print(" ", k, v)
