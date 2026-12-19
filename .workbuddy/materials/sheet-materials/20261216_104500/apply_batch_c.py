# -*- coding: utf-8 -*-
"""板块C 机关群团 120张 —— 把 verified_urls_batch_c.py 的核验映射写入 source.xlsx。

原则（用户拍板）：
- 只写板块C（分类名含"机关"且"群团"）且当前 链接01 为空的卡片；
- 不动 batch 0 已补链的 40 张，不动其他板块；
- 链符01 按 verified 的档位（homepage=官网首页 / epaper=电子报）；
- 跳转属性统一"背书传权"（noopener + referrerpolicy=origin）；
- 查不到就留空，绝不编造。
"""
import os
import importlib.util
from urllib.parse import urlparse

def is_epaper(url):
    """与 batch0 完全一致的电子报判定口径。"""
    p = urlparse(url).path
    return ("/paper" in url) or ("epaper" in url) or (p.count("/") > 1)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
XLSX = os.path.join(ROOT, ".build", "build_homeplus", "cards-pages", "互联网新闻信息稿源单位名单索引.xlsx")

spec = importlib.util.spec_from_file_location(
    "vf", os.path.join(os.path.dirname(os.path.abspath(__file__)), "verified_urls_batch_c.py")
)
vf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vf)
V = vf.VERIFIED

import openpyxl
wb = openpyxl.load_workbook(XLSX)
ws = wb["模板"]

# 列索引
C_CAT, C_TITLE, C_JUMP, C_SYM, C_URL = 6, 9, 8, 14, 15

changed = []
skipped_haslink = []
notfound = []
for r in range(2, ws.max_row + 1):
    cat = ws.cell(r, C_CAT).value
    if not (cat and "机关" in str(cat) and "群团" in str(cat)):
        continue
    title = ws.cell(r, C_TITLE).value
    if title not in V:
        notfound.append((r, title))
        continue
    if ws.cell(r, C_URL).value:  # 已有链接，跳过（batch0 命中）
        skipped_haslink.append((r, title))
        continue
    kind, url = V[title]
    # 以 URL 实际形态判定电子报（与 batch0 口径统一），verified 档位作兜底
    label = "电子报" if (is_epaper(url) or kind == "epaper") else "官网首页"
    ws.cell(r, C_JUMP).value = "背书传权"
    ws.cell(r, C_SYM).value = label
    ws.cell(r, C_URL).value = url
    changed.append((r, title, label, url))

wb.save(XLSX)

print(f"写入 {len(changed)} 张")
print(f"已有链接跳过 {len(skipped_haslink)} 张：{skipped_haslink}")
print(f"无映射（留空）{len(notfound)} 张：")
for r, t in notfound:
    print(f"  {r}|{t}")
print("--- 写入明细 ---")
for r, t, label, url in changed:
    print(f"{r}|{t}|{label}|{url}")
