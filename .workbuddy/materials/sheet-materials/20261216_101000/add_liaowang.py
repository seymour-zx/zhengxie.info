# -*- coding: utf-8 -*-
"""补《瞭望》：新华社瞭望周刊社官网 https://lw.news.cn/ 加入 media.xlsx 期刊杂志分类。"""
import openpyxl

p = ".build/build_homeplus/cards-pages/media.xlsx"
wb = openpyxl.load_workbook(p, data_only=True)
ws = wb.worksheets[0]
h = [c.value for c in ws[1]]
idx = {v: i + 1 for i, v in enumerate(h) if v}

# 以最后一行(半月谈)为模板，逐列复制后改关键字段，保证字段完整一致
src = ws.max_row
new = src + 1
for c in range(1, ws.max_column + 1):
    ws.cell(new, c).value = ws.cell(src, c).value

changes = {
    "行类排序": new,
    "卡片排序": ws.cell(src, idx["卡片排序"]).value + 1,
    "卡片标题": "瞭望",
    "卡片描述": "新华通讯社主管主办的时政新闻周刊，瞭望周刊社官方网站",
    "卡片标签": "期刊杂志,时政",
    "链符01": "官网首页",
    "链接01": "https://lw.news.cn/",
}
for k, v in changes.items():
    ws.cell(new, idx[k]).value = v

wb.save(p)
print("新增行", new, changes)
