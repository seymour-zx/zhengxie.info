# -*- coding: utf-8 -*-
"""把 gov_result.json 中真实核验通过的政务平台链接写入 xlsx（只写无链接项）。
人工剔除误配：澳门中联办（标题实为香港中联办）。
"""
import os, json
import openpyxl
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
HERE=os.path.dirname(os.path.abspath(__file__))
CUR=os.path.join(ROOT,'.build','build_homeplus','cards-pages','互联网新闻信息稿源单位名单索引.xlsx')
data=json.load(open(os.path.join(HERE,'gov_result.json'),encoding='utf-8'))
ok=dict(data['ok'])
ok.pop('澳门中联办',None)  # 误配剔除：返回香港中联办页
BLOCKLIST={'澳门中联办'}
wb=openpyxl.load_workbook(CUR); ws=wb['模板']
hdr=[c.value for c in ws[1]]
C_T=hdr.index('卡片标题'); C_SYM=hdr.index('链符01'); C_JUMP=hdr.index('跳转属性'); C_URL=hdr.index('链接01')
n=0
for r in range(2,ws.max_row+1):
    t=ws.cell(r,C_T+1).value
    if not t: continue
    t=str(t).strip()
    if t in BLOCKLIST or t not in ok: continue
    if ws.cell(r,C_URL+1).value: continue  # 已有链接不覆盖
    url=ok[t][0]
    ws.cell(r,C_SYM+1).value='官网首页'
    ws.cell(r,C_URL+1).value=url
    ws.cell(r,C_JUMP+1).value='背书传权'
    n+=1
wb.save(CUR)
print('政务平台写入',n,'条（已剔除澳门中联办误配）')
