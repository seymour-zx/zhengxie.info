# -*- coding: utf-8 -*-
"""生成 source.xlsx（互联网新闻信息稿源单位名单索引）并追加 pages.unified.xlsx 行。

前置：source_data.py 提供 238 张卡片数据。
模板：cards-pages/bank.xlsx（复制为 source.xlsx），沿用其列结构与配置。
本期无外链（用户拍板④：官网后期补）。
"""
import os
import shutil
import openpyxl
from source_data import build_cards, CATS, BLOCK_D, INTRO

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
CP = os.path.join(ROOT, ".build", "build_homeplus", "cards-pages")
SRC = os.path.join(CP, "bank.xlsx")
DST = os.path.join(CP, "互联网新闻信息稿源单位名单索引.xlsx")
PAGE = "topics/互联网新闻信息稿源单位名单索引"

# 1) 复制模板
shutil.copyfile(SRC, DST)
wb = openpyxl.load_workbook(DST)
ws = wb.worksheets[0]
h = [c.value for c in ws[1]]
idx = {v: i + 1 for i, v in enumerate(h) if v}

# 2) 清空模板数据行（保留表头）
for r in range(ws.max_row, 1, -1):
    ws.delete_rows(r)

# 3) 写 238 卡片
cards = build_cards()
for n, c in enumerate(cards, start=1):
    r = n + 1
    ws.cell(r, idx["行类排序"], n)
    ws.cell(r, idx["卡片渲染"], "展示")
    ws.cell(r, idx["卡片排序"], n)
    ws.cell(r, idx["页面路径"], PAGE)
    ws.cell(r, idx["分类名称"], c["cat"])
    ws.cell(r, idx["卡片版式"], "1")
    # 跳转属性留空（无外链）
    ws.cell(r, idx["卡片标题"], c["title"])
    ws.cell(r, idx["卡片描述"], c["desc"])
    ws.cell(r, idx["卡片标签"], c["tags"])
    # 备注：板块④可见11单位注明，写在该板块卡片备注列
    if c["cat"] == CATS["D"][0]:
        ws.cell(r, idx["备注"], "按图片可见内容收录")

# 4) 配置 sheet 追加 4 分类字典
cfg = wb.worksheets[1]
existing = {str(cfg.cell(r, 5).value).strip() for r in range(1, cfg.max_row + 1) if cfg.cell(r, 5).value}
next_row = cfg.max_row + 1
for key in ["A", "B", "C", "D"]:
    cat = CATS[key][0]
    if cat not in existing:
        cfg.cell(next_row, 5, cat)
        next_row += 1
wb.save(DST)
print("写入 source.xlsx:", len(cards), "卡, 4 分类")

# 5) pages.unified.xlsx 追加行
pfile = os.path.join(ROOT, ".build", "build_homeplus", "pages.unified.xlsx")
pwb = openpyxl.load_workbook(pfile)
pws = pwb.active
ph = [c.value for c in pws[1]]
pidx = {v: i + 1 for i, v in enumerate(ph) if v}
r = pws.max_row + 1
row = {
    "页面排序": 22, "频道陈列": "陈列", "页面渲染": "展示", "页面路径": PAGE,
    "页面标题": "互联网新闻信息稿源单位名单索引 - 正协导航",
    "页面描述": "正协导航互联网新闻信息稿源单位名单索引：依据国家网信办公开名单，按中央新闻网站、中央新闻单位及其主管主办报刊网站、中央和国家机关群团组织等主管主办报刊网站、其他单位主管主办报刊网站四大板块收录稿源单位名称，纯索引展示。本站为独立第三方索引站，非官方发布，与所收录单位无隶属关系、无官方授权。",
    "关键词": "互联网新闻信息稿源单位名单索引,稿源单位,新闻网站,报刊网站,中央新闻单位,机关群团,国家网信办,正协导航",
    "频道导语": ("本专题依据国家网信办公布的《互联网新闻信息稿源单位名单》整理，按名单四大板块收录稿源单位名称，"
              "供检索查阅。名单所列单位含报纸、期刊、通讯社、广播电台、电视台、互联网站等。"
              + INTRO +
              " 本站为独立第三方索引站，非官方发布，与所收录单位无隶属关系、无官方授权；如需核验许可情况，请以国家网信办公开信息为准。"),
    "GA4统计": "加载", "百度统计": "加载", "导语模块": "展示", "广告位": "1,2",
    "导航名称": "互联网新闻信息稿源单位名单索引", "导航图标": "稿",
    "导航描述": "依据国家网信办公开名单按四大板块收录新闻网站与报刊网站稿源单位",
}
for k, v in row.items():
    pws.cell(r, pidx[k], v)
pwb.save(pfile)
print("pages 追加行", r, "排序22", PAGE)
