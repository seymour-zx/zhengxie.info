# -*- coding: utf-8 -*-
"""Batch 0：为稿源专题 238 卡中站内已核验命中的 40 张补官网链接。

数据源：站内所有 xlsx 的 标题→链接01 映射（已核验过的历史数据，单一权威复用）。
判定：url 含 /paper、epaper 或 path 层级>1 → 电子报（链符"电子报"）；否则官网首页。
跳转属性统一"背书传权"（noopener + referrerpolicy=origin），与 media 频道一致。
原则：查不到就留空，不编造。本批只写命中的 40 张，其余 198 张不动。
"""
import os
import glob
import openpyxl
from urllib.parse import urlparse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
CP = os.path.join(ROOT, ".build", "build_homeplus", "cards-pages")
SOURCE = os.path.join(CP, "互联网新闻信息稿源单位名单索引.xlsx")
SKIP = {"cards.unified.xlsx", "pages.unified.xlsx", "互联网新闻信息稿源单位名单索引.xlsx"}

# 1) 构建站内已核验 标题→URL 映射（first-wins）
mapping = {}
for f in glob.glob(os.path.join(CP, "*.xlsx")):
    if os.path.basename(f) in SKIP:
        continue
    wb = openpyxl.load_workbook(f, data_only=True)
    ws = wb.worksheets[0]
    h = [c.value for c in ws[1]]
    idx = {v: i + 1 for i, v in enumerate(h) if v}
    if "卡片标题" not in idx or "链接01" not in idx:
        continue
    for r in range(2, ws.max_row + 1):
        t = ws.cell(r, idx["卡片标题"]).value
        u = ws.cell(r, idx["链接01"]).value
        if t and u:
            mapping.setdefault(str(t).strip(), str(u).strip())

def is_epaper(url):
    p = urlparse(url).path
    return ("/paper" in url) or ("epaper" in url) or (p.count("/") > 1)

# 2) 写入 source.xlsx
wb = openpyxl.load_workbook(SOURCE)
ws = wb.worksheets[0]
h = [c.value for c in ws[1]]
idx = {v: i + 1 for i, v in enumerate(h) if v}

home_n = epaper_n = 0
written = []
for r in range(2, ws.max_row + 1):
    t = str(ws.cell(r, idx["卡片标题"]).value or "").strip()
    if t in mapping:
        url = mapping[t]
        label = "电子报" if is_epaper(url) else "官网首页"
        ws.cell(r, idx["链符01"], label)
        ws.cell(r, idx["链接01"], url)
        ws.cell(r, idx["跳转属性"], "背书传权")
        if label == "电子报":
            epaper_n += 1
        else:
            home_n += 1
        written.append((t, label, url))

wb.save(SOURCE)
print(f"写入 {len(written)} 张：官网首页 {home_n} + 电子报 {epaper_n}")
for t, label, url in written:
    print(f"  [{label}] {t} -> {url}")
