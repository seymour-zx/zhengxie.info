# -*- coding: utf-8 -*-
"""把三批转录数据汇总为公众号转载用纯文字 Markdown（正文零链接）。

数据源（直接复用，不重新转录）：
- 20261216_104500/source_data.py  → 四大板块 238 条
- 20261216_1148-gov-platforms/gov_data.py → 政务发布平台 121 条
- 20261216_1201-local-news/local_data.py → 地方新闻 1084 条（转录 1084，已补齐3处漏抄）

输出：公众号文字版.md（正文无任何 http/https 链接、无 Markdown 链接语法）
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
MAT = os.path.join(ROOT, ".workbuddy", "materials", "sheet-materials")
sys.path.insert(0, os.path.join(MAT, "20261216_104500"))
sys.path.insert(0, os.path.join(MAT, "20261216_1148-gov-platforms"))
sys.path.insert(0, os.path.join(MAT, "20261216_1201-local-news"))

import source_data as sd
import gov_data as gd
import local_data as ld

OUT = os.path.join(os.path.dirname(__file__), "公众号文字版.md")


def main():
    L = []
    add = L.append

    add("# 互联网新闻信息稿源单位名单")
    add("")
    add("> 《互联网新闻信息稿源单位名单》仅明确列出稿源单位主体（报纸、期刊、通讯社、广播电台、电视台、互联网站）；"
        "稿源单位取得互联网新闻信息服务许可的公众账号、应用程序、网络直播等形式，以及中央和国家机关、"
        "群团组织等政务发布平台和省级政务发布平台，亦在名单范围内。稿源单位取得许可情况，可通过国家网信办"
        "官方网站的「全国网信政务办事大厅」—「互联网新闻信息服务单位许可信息」入口查询。")
    add("")

    # ---------- 第一至四板块 ----------
    add("## 一、中央新闻网站和重点理论网站（31家）")
    add("")
    for i, name in enumerate(sd.BLOCK_A, 1):
        add(f"{i}. {name}")
    add("")

    add("## 二、中央新闻单位及其主管主办报刊网站（19家单位、67家报刊网站）")
    add("")
    add("### （一）中央新闻单位（19家）")
    add("")
    for i, (org, _) in enumerate(sd.BLOCK_B, 1):
        add(f"{i}. {org}")
    add("")
    add("### （二）主管主办报刊网站（67家）")
    add("")
    for org, names in sd.BLOCK_B:
        if names:
            add(f"**{org}**：{'、'.join(names)}")
            add("")

    add("## 三、中央和国家机关、群团组织等主管主办报刊网站（54家单位、120家报刊网站）")
    add("")
    for org, names in sd.BLOCK_C:
        add(f"**{org}**：{'、'.join(names)}")
        add("")

    add("## 四、其他单位主管主办报刊网站（20家）")
    add("")
    for org, names in sd.BLOCK_D:
        add(f"**{org}**：{'、'.join(names)}")
        add("")

    # ---------- 政务发布平台 ----------
    add("## 五、中央和国家机关、群团组织等政务发布平台（90家）")
    add("")
    add("下表中「官方网站 / 官方微博 / 官方微信 / 应用程序」均为平台名称。")
    add("")
    for seq, name, site, weibo, wechat, app in gd.CENTRAL:
        add(f"**{seq}. {name}**")
        if site:
            add(f"- 官方网站：{site}")
        if weibo:
            add(f"- 官方微博：{weibo}")
        if wechat:
            add(f"- 官方微信：{wechat}")
        if app:
            add(f"- 应用程序：{app}")
        add("")

    add("## 六、省级政务发布平台（31家）")
    add("")
    for seq, name, site, weibo, wechat, app in gd.PROVINCE:
        add(f"**{seq}. {name}**")
        if site:
            add(f"- 官方网站：{site}")
        if weibo:
            add(f"- 官方微博：{weibo}")
        if wechat:
            add(f"- 官方微信：{wechat}")
        if app:
            add(f"- 应用程序：{app}")
        add("")

    # ---------- 地方新闻 ----------
    add("## 七、地方新闻网站和地方新闻单位（1084家）")
    add("")
    add("名单原图标注地方新闻网站 511 家、地方新闻单位 573 家；以下按截图可见内容逐条转录，"
        "实际收录 1084 家（网站 511 家、单位 573 家），按省份分组。")
    add("")
    for prov, sites, units in ld.PROVINCES:
        add(f"### {prov}")
        add("")
        add(f"**地方新闻网站（{len(sites)}）**：{'、'.join(sites)}")
        add("")
        add(f"**地方新闻单位（{len(units)}）**：{'、'.join(units)}")
        add("")

    add("---")
    add("")
    add("说明：本文依据国家网信办公布的《互联网新闻信息稿源单位名单》（截至2026年12月09日）整理，为方便阅读转为文字版。"
        "名单以国家网信办公开信息为准。本站为独立第三方索引站，非官方发布，与所收录单位无隶属关系、无官方授权。")
    add("")

    text = "\n".join(L)
    # 自检：正文不得出现任何超链接语法或网址
    bad = [x for x in ("http://", "https://", "](", "<a ") if x in text]
    if bad:
        raise SystemExit(f"[致命] 正文含链接标记：{bad}")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)

    n_a = len(sd.BLOCK_A)
    n_b = sum(len(x) for _, x in sd.BLOCK_B)
    n_c = sum(len(x) for _, x in sd.BLOCK_C)
    n_d = sum(len(x) for _, x in sd.BLOCK_D)
    n_g = len(gd.CENTRAL) + len(gd.PROVINCE)
    n_l = sum(len(s) + len(u) for _, s, u in ld.PROVINCES)
    print("写出:", OUT)
    print(f"条数：四大板块 {n_a+n_b+n_c+n_d}（{n_a}+{n_b}+{n_c}+{n_d}）"
          f"／政务平台 {n_g}／地方新闻 {n_l}／合计 {n_a+n_b+n_c+n_d+n_g+n_l}")
    print("字符数:", len(text), "字节数:", len(text.encode('utf-8')))


if __name__ == "__main__":
    main()
