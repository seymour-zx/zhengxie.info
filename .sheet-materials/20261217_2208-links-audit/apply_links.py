# -*- coding: utf-8 -*-
"""补链写入：从 final_map_all.json 读取已核验映射，只写当前无链接卡的 链接01，
跳转属性=背书传权，链符01=官网首页（电子报判定）。不覆盖已有链接。"""
import openpyxl, json, os
from urllib.parse import urlparse

CUR = os.path.join('.build', 'build_homeplus', 'cards-pages', '互联网新闻信息稿源单位名单索引.xlsx')
HERE = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(os.path.join(HERE, 'final_map_all.json'), encoding='utf-8'))

def is_epaper(url):
    p = urlparse(url).path.lower()
    return ('epaper' in url.lower()) or ('/paper' in p) or ('paperindex' in p) or ('/pc/layout' in p)

wb = openpyxl.load_workbook(CUR)
ws = wb['模板']
hdr = [c.value for c in ws[1]]
C_T, C_JUMP, C_SYM, C_URL = (hdr.index(x) for x in ('卡片标题', '跳转属性', '链符01', '链接01'))

def islink(v):
    return bool(v and isinstance(v, str) and v.startswith(('http://', 'https://')))

written, skipped, notfound = [], [], []
for r in range(2, ws.max_row + 1):
    title = ws.cell(r, C_T + 1).value
    if not title or str(title).strip() not in M:
        continue
    if islink(ws.cell(r, C_URL + 1).value):
        skipped.append(str(title).strip())
        continue
    url = M[str(title).strip()]
    ws.cell(r, C_URL + 1).value = url
    ws.cell(r, C_JUMP + 1).value = '背书传权'
    if not ws.cell(r, C_SYM + 1).value:
        ws.cell(r, C_SYM + 1).value = '电子报' if is_epaper(url) else '官网首页'
    written.append((r, str(title).strip(), url))

wb.save(CUR)
print('写入', len(written), '跳过(已有链)', len(skipped))
for r, t, u in written:
    print(f'  R{r} {t} -> {u}')
if skipped:
    print('--- 跳过(已有链接，未动) ---', skipped)
