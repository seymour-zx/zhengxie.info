# -*- coding: utf-8 -*-
"""把地方新闻网站/单位卡片追加进 source.xlsx（互联网新闻信息稿源单位名单索引）。

前置：local_data.py 提供转录数据（22张图片可见内容）。
安全：只追加、不改动现有 359 行；写入前校验源 md5 与备份一致。
用户拍板：每名称一卡；逐条标省份；官网链接全部留空。
"""
import os
import sys
import hashlib
import openpyxl

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from local_data import build_rows, CAT_WEBSITE, CAT_UNIT

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
SRC = os.path.join(ROOT, ".build", "build_homeplus", "cards-pages", "互联网新闻信息稿源单位名单索引.xlsx")
BACKUP = os.path.join(ROOT, ".workbuddy", "backup", "2026-12-16-1201-source-local-news", "source.xlsx")
PAGE = "topics/互联网新闻信息稿源单位名单索引"
EXPECT_MD5 = "44c8b949c14290f05c70ab875e78c6ce"


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


# 0) 校验源与备份一致
cur, bak = md5(SRC), md5(BACKUP)
assert cur == EXPECT_MD5, f"源文件 md5 变化: {cur} != {EXPECT_MD5}"
assert bak == cur, f"备份与源不一致: {bak} != {cur}"
print("md5 校验通过:", cur)

wb = openpyxl.load_workbook(SRC)
ws = wb.worksheets[0]
hdr = [c.value for c in ws[1]]
idx = {v: i + 1 for i, v in enumerate(hdr) if v}

# 1) 现有卡片数与最大排序
existing, max_seq = 0, 0
for rr in range(2, ws.max_row + 1):
    if ws.cell(rr, idx["卡片标题"]).value:
        existing += 1
        seq = ws.cell(rr, idx["卡片排序"]).value
        if isinstance(seq, int):
            max_seq = max(max_seq, seq)
print("现有卡片:", existing, "最大排序:", max_seq)
assert existing == 359, f"现有卡片数异常: {existing}"

# 2) 追加卡片（分类名称用 type 字段：地方新闻网站/地方新闻单位）
rows = build_rows()
r = ws.max_row + 1
for n, c in enumerate(rows):
    seq = max_seq + 1 + n
    ws.cell(r, idx["备注"], c["memo"])
    ws.cell(r, idx["行类排序"], seq)
    ws.cell(r, idx["卡片渲染"], "展示")
    ws.cell(r, idx["卡片排序"], seq)
    ws.cell(r, idx["页面路径"], PAGE)
    ws.cell(r, idx["分类名称"], c["type"])
    ws.cell(r, idx["卡片版式"], "1")
    # 跳转属性留空（无外链）
    ws.cell(r, idx["卡片标题"], c["title"])
    ws.cell(r, idx["卡片描述"], c["desc"])
    ws.cell(r, idx["卡片标签"], c["tags"])
    r += 1
print("追加卡片:", len(rows))

# 3) 配置 sheet 追加 2 分类
cfg = wb.worksheets[1]
existing_cats = {str(cfg.cell(rr, 5).value).strip() for rr in range(1, cfg.max_row + 1) if cfg.cell(rr, 5).value}
cr = cfg.max_row + 1
for cat in (CAT_WEBSITE, CAT_UNIT):
    if cat not in existing_cats:
        cfg.cell(cr, 5, cat)
        cr += 1
        print("配置表新增分类:", cat)

wb.save(SRC)
print("保存完成:", SRC)
print("新 md5:", md5(SRC))
