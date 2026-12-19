# -*- coding: utf-8 -*-
"""把 121 张政务发布平台卡片追加进 source.xlsx（互联网新闻信息稿源单位名单索引）。

前置：gov_data.py 提供 121 条转录数据。
安全：只追加、不改动现有 238 行；写入前校验源 md5 与备份一致。
用户拍板：每单位一卡；官网链接先留空（图片仅给平台名称，无URL）。
"""
import os
import sys
import hashlib
import openpyxl

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gov_data import build_rows, CAT_CENTRAL, CAT_PROVINCE

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
XLSX = os.path.join(ROOT, ".build", "build_homeplus", "cards-pages", "互联网新闻信息稿源单位名单索引.xlsx")
BAK = os.path.join(ROOT, ".workbuddy", "backup", "2026-12-16-1148-source-gov-platforms", "source.xlsx")
PAGE = "topics/互联网新闻信息稿源单位名单索引"
EXPECT_MD5 = "0d7913d766524b1ca9c208e807eb2d75"


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# 0) 安全校验
assert md5(XLSX) == EXPECT_MD5, "源文件 md5 与备份时不一致，拒绝写入"
assert md5(BAK) == EXPECT_MD5, "备份文件 md5 不一致，拒绝写入"

wb = openpyxl.load_workbook(XLSX)
ws = wb.worksheets[0]
h = [c.value for c in ws[1]]
idx = {v: i + 1 for i, v in enumerate(h) if v}

start = ws.max_row + 1
assert start == 240, f"期望追加起始行240（现有238卡+表头），实际{start}，拒绝写入"

rows = build_rows()
assert len(rows) == 121, f"卡片数应为121，实际{len(rows)}"

for n, c in enumerate(rows, start=1):
    r = start + n - 1
    seq = 238 + n  # 行类排序/卡片排序 接续 238
    ws.cell(r, idx["备注"], c["memo"])
    ws.cell(r, idx["行类排序"], seq)
    ws.cell(r, idx["卡片渲染"], "展示")
    ws.cell(r, idx["卡片排序"], seq)
    ws.cell(r, idx["页面路径"], PAGE)
    ws.cell(r, idx["分类名称"], c["cat"])
    ws.cell(r, idx["卡片版式"], "1")
    # 跳转属性留空（链接留空）
    ws.cell(r, idx["卡片标题"], c["title"])
    ws.cell(r, idx["卡片描述"], c["desc"])
    ws.cell(r, idx["卡片标签"], c["tags"])

# 配置 sheet 追加 2 个新分类字典
cfg = wb.worksheets[1]
existing = {str(cfg.cell(r, 5).value).strip() for r in range(1, cfg.max_row + 1) if cfg.cell(r, 5).value}
next_row = cfg.max_row + 1
added = []
for cat in (CAT_CENTRAL, CAT_PROVINCE):
    if cat not in existing:
        cfg.cell(next_row, 5, cat)
        added.append(cat)
        next_row += 1

wb.save(XLSX)
print("追加完成:", len(rows), "卡; 配置新增分类:", added)
print("新 md5:", md5(XLSX))
