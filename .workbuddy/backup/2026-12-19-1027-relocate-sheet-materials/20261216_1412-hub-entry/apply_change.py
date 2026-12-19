# -*- coding: utf-8 -*-
"""
2026-12-16 14:12 改动：
1) media.xlsx 追加一张入口卡，指向稿源名单索引专题（站内 link + attr=本站）
2) pages.unified.xlsx 将稿源专题行「频道陈列」改为「不陈列」（仅从 hub 隐藏，页面照常生成）

用法：py -3 apply_change.py
"""
import os
from openpyxl import load_workbook

BASE = r"D:\Universal Space\zhengxie.info\.build\build_homeplus"
MEDIA = os.path.join(BASE, "cards-pages", "media.xlsx")
PAGES = os.path.join(BASE, "pages.unified.xlsx")

# ===== 1) media 追加入口卡 =====
wb = load_workbook(MEDIA)
ws = wb.worksheets[0]
hdr = [c.value for c in ws[1]]
idx = {name: i + 1 for i, name in enumerate(hdr)}

# 幂等：若已存在同名卡则跳过
titles = [ws.cell(row=r, column=idx["卡片标题"]).value for r in range(2, ws.max_row + 1)]
ENTRY_TITLE = "互联网新闻信息稿源单位名单索引"
if ENTRY_TITLE in titles:
    print("media: 入口卡已存在，跳过")
else:
    last = ws.max_row
    row = last + 1
    # 取现有最大排序作为基准
    orders = [ws.cell(row=r, column=idx["卡片排序"]).value or 0 for r in range(2, last + 1)]
    line_orders = [ws.cell(row=r, column=idx["行类排序"]).value or 0 for r in range(2, last + 1)]
    new_order = max(orders) + 1
    new_line_order = max(line_orders) + 1

    vals = {
        "备注": "专题入口卡，指向稿源名单索引专题；hub 已隐藏该专题，由此卡承接入口",
        "行类排序": new_line_order,
        "卡片渲染": "展示",
        "卡片排序": new_order,
        "页面路径": "topics/media",
        "分类名称": "专题索引",
        "卡片版式": "1",
        "跳转属性": "本站",
        "卡片标题": ENTRY_TITLE,
        "卡片描述": "依据国家网信办公开名单整理，按中央新闻网站、中央新闻单位及其主管主办报刊网站、中央和国家机关群团组织等主管主办报刊网站、其他单位主管主办报刊网站等板块收录 1440 个稿源单位，供检索查阅。本站为独立第三方索引站，非官方发布。",
        "卡片媒体": None,
        "卡片标签": "专题索引,稿源单位,网信办",
        "卡片编号": None,
        "链符01": "进入专题",
        "链接01": "https://zhengxie.info/topics/互联网新闻信息稿源单位名单索引/",
        "互链": None,
        "反链地址": None,
    }
    for name, v in vals.items():
        if name in idx:
            ws.cell(row=row, column=idx[name], value=v)
    wb.save(MEDIA)
    print(f"media: 已追加入口卡 row={row} 卡片排序={new_order} 分类=专题索引")

# ===== 2) pages: 稿源专题 频道陈列 -> 不陈列 =====
wb2 = load_workbook(PAGES)
ws2 = wb2.worksheets[0]
hdr2 = [c.value for c in ws2[1]]
idx2 = {name: i + 1 for i, name in enumerate(hdr2)}
changed = 0
for r in range(2, ws2.max_row + 1):
    dp = ws2.cell(row=r, column=idx2["页面路径"]).value or ""
    if str(dp).strip() == "topics/互联网新闻信息稿源单位名单索引":
        old = ws2.cell(row=r, column=idx2["频道陈列"]).value
        ws2.cell(row=r, column=idx2["频道陈列"], value="不陈列")
        render = ws2.cell(row=r, column=idx2["页面渲染"]).value
        print(f"pages row={r}: 频道陈列 {old!r} -> '不陈列'；页面渲染={render!r}（保持不变）")
        changed += 1
if changed != 1:
    raise SystemExit(f"预期匹配 1 行稿源专题，实际 {changed} 行，终止")
wb2.save(PAGES)
print("完成")
