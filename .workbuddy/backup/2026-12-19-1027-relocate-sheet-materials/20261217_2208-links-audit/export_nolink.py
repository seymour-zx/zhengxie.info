# -*- coding: utf-8 -*-
"""导出稿源页 524 张无链接卡清单（只读），按分类分组，供逐张核验工作底稿。"""
import openpyxl, os, json

CUR = os.path.join('.build', 'build_homeplus', 'cards-pages', '互联网新闻信息稿源单位名单索引.xlsx')
HERE = os.path.dirname(os.path.abspath(__file__))
wb = openpyxl.load_workbook(CUR, read_only=True, data_only=True)
ws = wb['模板']
hdr = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1), [])]
oi, ci, ti, di, ui = (hdr.index(x) for x in ('卡片排序', '分类名称', '卡片标题', '卡片描述', '链接01'))

def islink(v):
    return bool(v and isinstance(v, str) and v.startswith(('http://', 'https://')))

no = []
for r in ws.iter_rows(min_row=2, values_only=True):
    if not islink(r[ui]):
        no.append({'seq': r[oi], 'cat': r[ci], 'title': r[ti], 'desc': r[di]})

json.dump(no, open(os.path.join(HERE, 'nolink524.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

from collections import defaultdict
g = defaultdict(list)
for r in no:
    g[r['cat']].append(r)
for cat, items in sorted(g.items(), key=lambda x: -len(x[1])):
    print(f'\n===== {cat} ({len(items)}) =====')
    for r in items:
        print(f"  {r['seq']}\t{r['title']}\t{(r['desc'] or '')[:60]}")
