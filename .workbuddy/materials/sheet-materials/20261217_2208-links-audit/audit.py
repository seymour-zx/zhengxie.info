# -*- coding: utf-8 -*-
"""只读核查：稿源页 524 张无链接卡，站内历史已核验映射还能命中多少。
不写任何项目文件、不碰 git。"""
import openpyxl, glob, os
from collections import Counter

CP = os.path.join('.build', 'build_homeplus', 'cards-pages')
CUR = os.path.join(CP, '互联网新闻信息稿源单位名单索引.xlsx')

# 1) 站内历史映射（排除稿源专题本身与两个 unified）
M = {}
for p in glob.glob(os.path.join(CP, '*.xlsx')):
    b = os.path.basename(p)
    if b in ('互联网新闻信息稿源单位名单索引.xlsx', 'cards.unified.xlsx', 'pages.unified.xlsx'):
        continue
    try:
        wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
    except Exception:
        continue
    for ws in wb.worksheets:
        hdr = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1), [])]
        if not hdr or '卡片标题' not in hdr or '链接01' not in hdr:
            continue
        ti, ui = hdr.index('卡片标题'), hdr.index('链接01')
        for r in ws.iter_rows(min_row=2, values_only=True):
            t = r[ti] if ti < len(r) else None
            u = r[ui] if ui < len(r) else None
            if t and u and isinstance(u, str) and u.startswith(('http://', 'https://')):
                M.setdefault(str(t).strip(), set()).add(u)
print('站内映射标题数', len(M))

# 2) 稿源页当前无链接卡
wb = openpyxl.load_workbook(CUR, read_only=True, data_only=True)
ws = wb['模板']
hdr = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1), [])]
ci, ti, ui, oi = (hdr.index(x) for x in ('分类名称', '卡片标题', '链接01', '卡片排序'))

def islink(v):
    return bool(v and isinstance(v, str) and v.startswith(('http://', 'https://')))

rows = list(ws.iter_rows(min_row=2, values_only=True))
no = [r for r in rows if not islink(r[ui])]
print('总卡', len(rows), '无链接', len(no))

hit = [r for r in no if str(r[ti]).strip() in M]
print('无链接中站内映射可命中', len(hit))
print('--- 命中按分类 ---')
for k, v in Counter(r[ci] for r in hit).most_common():
    print(v, k)
print('--- 命中样例(前25) ---')
for r in hit[:25]:
    urls = sorted(M[str(r[ti]).strip()])
    https = [u for u in urls if u.startswith('https')]
    print(r[oi], (r[ci] or '')[:14], '|', r[ti], '->', (https[0] if https else urls[0])[:64])
