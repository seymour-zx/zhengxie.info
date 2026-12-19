# -*- coding: utf-8 -*-
"""精确清点公众号文字版.md 各板块实际条目数"""
import re

f = r"D:\Universal Space\zhengxie.info\.workbuddy\materials\sheet-materials\20261216_1237-wechat\公众号文字版.md"
text = open(f, encoding="utf-8").read()
lines = text.split("\n")

sec_re = re.compile(r"^## ([一二三四五六七])、(.+)$")
secs = {}
cur = None
for ln in lines:
    m = sec_re.match(ln)
    if m:
        cur = m.group(1)
        secs[cur] = {"title": m.group(2), "lines": []}
        continue
    if cur:
        secs[cur]["lines"].append(ln)

def split_items(s):
    return [x.strip() for x in s.split("、") if x.strip()]

total = 0
for k in ["一", "二", "三", "四", "五", "六", "七"]:
    s = secs[k]
    ls = s["lines"]
    num = sum(1 for ln in ls if re.match(r"^\d+\. ", ln))       # 1. xxx
    entity = sum(1 for ln in ls if re.match(r"^\*\*\d+\. ", ln))  # **1. xxx**
    # 板块二三四：**单位**：报刊、报刊
    inline = 0
    for ln in ls:
        m = re.match(r"^\*\*[^*]+\*\*：(.*)$", ln)
        if m and not re.match(r"^\*\*\d+\.", ln):
            inline += len(split_items(m.group(1)))
    # 板块七：**地方新闻网站（7）**：xxx、yyy
    local = 0
    for ln in ls:
        m = re.match(r"^\*\*地方新闻[^（]*（\d+）\*\*：(.*)$", ln)
        if m:
            local += len(split_items(m.group(1)))

    if k == "一":
        cnt, detail = num, f"编号{num}"
    elif k == "二":
        cnt, detail = num + inline, f"中央新闻单位{num} + 报刊网站{inline}"
    elif k in ("三", "四"):
        cnt, detail = inline, f"主管主办报刊网站{inline}"
    elif k in ("五", "六"):
        cnt, detail = entity, f"平台单位{entity}"
    else:
        cnt, detail = local, f"地方网站+单位{local}"
    print(f"{k} | {s['title'][:34]:<36} | {detail:<28} = {cnt}")
    total += cnt

print("-" * 90)
print("md 正文条目合计 =", total)
