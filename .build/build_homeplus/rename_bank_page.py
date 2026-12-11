# -*- coding: utf-8 -*-
"""DEC-009: bankcode → bank 文案重写（幂等）。
仅改 pages.unified.xlsx 中 页面路径=topics/bank 行的文案字段；
不动页面路径/排序/陈列/渲染/统计/搜索框/导语模块/广告位等开关。
"""
import openpyxl

PATH = "pages.unified.xlsx"
TARGET = "topics/bank"

NEW = {
    "页面标题": "银行索引 - 正协导航",
    "页面描述": (
        "正协导航银行索引：按国有大型商业银行、全国性股份制商业银行分类收录国内主要银行官方网站，"
        "每张卡片汇总该行官网首页与联行号查询等常用入口，方便查找银行信息与服务入口。"
        "本站为独立第三方索引站，与所收录银行无隶属关系、无官方授权，仅作链接聚合，不代表本站立场或担保。"
    ),
    "关键词": (
        "银行官网,银行索引,国有银行,股份制银行,商业银行,银行官网导航,"
        "联行号查询,开户行行号,CNAPS号,正协导航"
    ),
    "频道导语": (
        "本专题收录国内主要银行的官方网站，按国有大型商业银行、全国性股份制商业银行分类陈列，"
        "每张卡片汇总该行官网首页与联行号查询等常用入口，方便查找银行信息与服务入口。"
        "本站为独立第三方索引站，与所收录银行无隶属关系、无官方授权，仅作链接聚合，不代表本站立场或担保；"
        "链接失效或信息有误可通过「联系我们」反馈。"
    ),
    "导航名称": "银行索引",
    "导航图标": "银",
    "导航描述": "按性质收录主要银行官网，官网首页与联行号查询入口一站直达",
}

wb = openpyxl.load_workbook(PATH)
ws = wb.active
hdr = [c.value for c in ws[1]]
idx = {name: i for i, name in enumerate(hdr)}
path_i = idx["页面路径"]

found = 0
for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
    if str(row[path_i].value or "").strip() != TARGET:
        continue
    found += 1
    for col, val in NEW.items():
        ci = idx[col]
        cur = row[ci].value
        if cur != val:
            row[ci].value = val
            print(f"  改 [{col}]: {str(cur)[:30]!r} -> {str(val)[:30]!r}")

if found != 1:
    raise SystemExit(f"ERROR: 期望恰好 1 行 {TARGET}，实际 {found} 行，未保存。")

wb.save(PATH)
print(f"OK: {TARGET} 文案已同步（命中 {found} 行），文件已保存。")
