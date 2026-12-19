# -*- coding: utf-8 -*-
"""
2026-12-16 14:33：补 19 家中央新闻单位卡片，使稿源专题页 1440 -> 1459 张，
与公众号文字版正文 1459 条一致。

- 19 家插入板块二「中央新闻单位及其主管主办报刊网站」最前面（排序 32-50）
- 原排序 >= 32 的所有卡片：卡片排序/行类排序 全部 +19
- 链接仅复用站内已核验映射；无则留空（不编造）
- 页面渲染/频道陈列不变（专题页照常生成；hub 仍隐藏）
"""
import os
from openpyxl import load_workbook

SRC = r"D:\Universal Space\zhengxie.info\.build\build_homeplus\cards-pages\互联网新闻信息稿源单位名单索引.xlsx"

UNITS = [
    ("人民日报", "https://www.people.com.cn/", "人民日报社官网"),
    ("新华社", "https://www.news.cn/", "新华通讯社官网"),
    ("中央广播电视总台", "https://www.cnr.cn/", "央广网（总台旗下）"),
    ("求是杂志", "https://www.qstheory.cn/", "求是网"),
    ("解放军报", "http://www.81.cn/szb_223187/szblb/", "中国军网数字报版面"),
    ("光明日报", "https://www.gmw.cn/", "光明网"),
    ("经济日报", "https://www.ce.cn/", "中国经济网"),
    ("中国日报", "https://www.chinadaily.com.cn/", "中国日报网"),
    ("科技日报", "https://www.stdaily.com/", "中国科技网"),
    ("人民政协报", "https://www.rmzxb.com.cn/", "人民政协网"),
    ("中国纪检监察报", None, "站内无已核验链接，留空"),
    ("中国新闻社", "https://www.chinanews.com.cn/", "中国新闻网"),
    ("学习时报", None, "站内无已核验链接，留空"),
    ("工人日报", "https://www.workercn.cn/", "中工网"),
    ("中国青年报", "https://www.cyol.com/", "中青在线"),
    ("中国妇女报", "https://www.cnwomen.com.cn/", "中国妇女网"),
    ("农民日报", "https://www.farmer.com.cn/", "中国农网"),
    ("法治日报", "https://www.legaldaily.com.cn/", "法制网"),
    ("中国外文局", None, "站内无已核验链接，留空"),
]
CAT = "中央新闻单位及其主管主办报刊网站"
DESC = "中央新闻单位，国家网信办《互联网新闻信息稿源单位名单》所列稿源单位主体。本站为独立第三方索引站，非官方发布。"
PAGE = "topics/互联网新闻信息稿源单位名单索引"

wb = load_workbook(SRC)
ws = wb.worksheets[0]
hdr = [c.value for c in ws[1]]
idx = {n: i + 1 for i, n in enumerate(hdr)}

# 幂等：已存在任一单位卡则跳过整段
existing = {ws.cell(row=r, column=idx["卡片标题"]).value for r in range(2, ws.max_row + 1)}
if UNITS[0][0] in existing and UNITS[-1][0] in existing:
    print("19 家单位卡已存在，跳过")
    raise SystemExit(0)

# 1) 原排序 >=32 的行：卡片排序 +19、行类排序 +19（自下而上不影响）
moved = 0
for r in range(ws.max_row, 1, -1):
    ordv = ws.cell(row=r, column=idx["卡片排序"]).value or 0
    if ordv >= 32:
        ws.cell(row=r, column=idx["卡片排序"], value=ordv + 19)
        lv = ws.cell(row=r, column=idx["行类排序"]).value or 0
        ws.cell(row=r, column=idx["行类排序"], value=lv + 19)
        moved += 1
print(f"后移卡片数: {moved}")

# 2) 在物理行 33（原排序32所在行）插入 19 行
ws.insert_rows(33, 19)
base = 33
for j, (name, url, src_note) in enumerate(UNITS):
    r = base + j
    order = 32 + j
    note = f"中央新闻单位；官网来源：{src_note}"
    vals = {
        "备注": note,
        "行类排序": order,
        "卡片渲染": "展示",
        "卡片排序": order,
        "页面路径": PAGE,
        "分类名称": CAT,
        "卡片版式": "1",
        "跳转属性": "背书传权" if url else None,
        "卡片标题": name,
        "卡片描述": DESC,
        "卡片标签": "中央新闻单位,稿源单位",
        "链符01": "官网首页" if url else None,
        "链接01": url,
    }
    for n, v in vals.items():
        if n in idx:
            ws.cell(row=r, column=idx[n], value=v)

wb.save(SRC)
print(f"已插入 {len(UNITS)} 家中央新闻单位卡（排序 32-50），分类={CAT}")
print(f"有链接 {sum(1 for _,u,_ in UNITS if u)} / 留空 {sum(1 for _,u,_ in UNITS if not u)}")
