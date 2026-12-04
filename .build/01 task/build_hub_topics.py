# -*- coding: utf-8 -*-
"""
build_hub_topics.py —— 专题导航 hub 生成器
================================================================
从 build_homeplus.py 拆出的 hub 专属职责（2026-12-04）。

职责：单独读取 pages.unified.xlsx 的 hub_* 四列 → 生成 topics/index.html。
主脚本 build_homeplus.py 不再生成 hub 页；两脚本产物并集 = 拆分前全量产物。

数据源：
- hub 频道卡（label/icon/desc/order/enabled）：pages.unified.xlsx 元信息表 hub_* 四列 + 既有列
- hub 页自身元数据（title/description/keywords/stat_ga4/stat_baidu）：本文件 HUB_META 常量
  （原存于 topics 行，该行已从 xlsx 删除，故固化于此）

复用主脚本公共资产（单一权威）：模板常量 / 工具函数 / 片段函数均 from build_homeplus import，
不在本文件重复定义。hub 专属的 head 生成因 JSON-LD 结构不同（CollectionPage），在本文件实现。

用法：
    python ".build/01 task/build_hub_topics.py"
"""

import os
import sys
import json

# ===== 复用主脚本公共资产（不重复定义） =====
from build_homeplus import (
    BASE, PAGES, SITE_DOMAIN, BRAND, SLOGAN,
    HEAD_TEMPLATE, FOUC, GA4_SCRIPT, BAIDU_SCRIPT, AD_LOADER, CSS_VER,
    val, is_true, int_val, esc, rel_prefix, read_xlsx, write, output_path,
    frag_star_sprite, frag_footer,
)


# ===== hub 专属模板（从 build_homeplus.py 逐字搬入） =====
HUB_PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
{head}</head>
<body>
  {sprite}
  <a href="#main-content" class="skip-link">跳到主内容</a>

  <header class="hero">
    <h1 class="hero__logo">{brand}</h1>
    <p class="hero__slogan">{slogan}</p>
  </header>

  <main class="wrap" id="main-content" style="padding: 48px 16px 60px; max-width: 960px;">
    <section style="text-align:center; margin-bottom: 40px;">
      <h2 style="font-family: var(--serif); font-size: 32px; color: var(--red); margin: 0 0 12px;">专题导航</h2>
      <p style="font-size: 15px; color: var(--text-sub); line-height: 1.8; max-width: 640px; margin: 0 auto;">
        正协导航按主题划分独立专题，每个专题汇集一类权威官方入口。以下为当前已上线的专题：
      </p>
    </section>

    <div class="channel-grid">
{cards}
    </div>

    <p style="font-size: 13px; color: var(--text-sub); text-align:center; margin-top: 36px; line-height: 1.8;">
      本站为独立第三方导航站，与任何官方机构无隶属关系。收录链接仅作索引聚合，不代表本站立场或担保。
    </p>
  </main>

{footer}
{theme_script}
</body>
</html>
"""

# 【步骤 37】HUB_THEME_SCRIPT【必要冗余：hub 不加载 main.js】
HUB_THEME_SCRIPT = """  <script>
    (function () {
      var themeToggle = document.getElementById('theme-toggle');
      if (!themeToggle) return;
      var isDark = document.documentElement.getAttribute('data-theme') === 'dark';
      themeToggle.setAttribute('aria-pressed', isDark ? 'true' : 'false');
      themeToggle.addEventListener('click', function () {
        var current = document.documentElement.getAttribute('data-theme') === 'dark';
        var next = current ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', next);
        try { localStorage.setItem('zx_theme', next); } catch (e) {}
        themeToggle.setAttribute('aria-pressed', next === 'dark' ? 'true' : 'false');
      });
    })();
  </script>"""

# hub 页自身元数据（原 topics 行，逐字固化；该行已从 xlsx 删除）
HUB_META = {
    "title": "专题导航 - 正协导航",
    "description": "正协导航全部专题导航：政务导航、搜索工具、政协专题等，一站直达各类导航。",
    "keywords": "专题导航,正协导航,政务导航,搜索工具,政协",
    "stat_ga4": "True",
    "stat_baidu": "True",
}


def load_hub_channels():
    """从 pages.unified.xlsx 读 hub 频道：hub_label 非空 + enabled 为真，按 order 升序。
    order 列不可省——xlsx 行序与原 TOPIC_CHANNELS 顺序不同（search/gov 倒置）。"""
    _, rows = read_xlsx(PAGES)
    channels = []
    for r in rows:
        label = val(r, "hub_label")
        if not label or not is_true(r, "enabled"):
            continue
        channels.append({
            "path": val(r, "dir_path"),
            "label": label,
            "icon": val(r, "hub_icon"),
            "desc": val(r, "hub_desc"),
            "order": int_val(r, "order", 999),
        })
    channels.sort(key=lambda c: c["order"])
    return channels


def build_hub_jsonld(canonical, channels):
    """hub 的 JSON-LD：CollectionPage + mainEntity ItemList + BreadcrumbList。
    从 build_homeplus.build_jsonld 的 topics 分支逐字搬入，ItemList 改由 channels 驱动。"""
    title = val(HUB_META, "title") or BRAND
    desc = val(HUB_META, "description")
    items = []
    pos = 1
    for ch in channels:
        items.append({"@type": "ListItem", "position": pos, "name": ch["label"],
                      "url": SITE_DOMAIN + ("/" if ch["path"] == "/" else "/" + ch["path"] + "/")})
        pos += 1
    hub_ld = json.dumps({
        "@context": "https://schema.org", "@type": "CollectionPage",
        "name": title, "url": canonical, "description": desc,
        "isPartOf": {"@type": "WebSite", "name": BRAND, "url": SITE_DOMAIN + "/"},
        "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": items},
    }, ensure_ascii=False)
    bc_hub = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList",
                         "itemListElement": [
                             {"@type": "ListItem", "position": 1, "name": "首页", "item": SITE_DOMAIN + "/"},
                             {"@type": "ListItem", "position": 2, "name": "专题导航", "item": canonical},
                         ]}, ensure_ascii=False)
    return [hub_ld, bc_hub]


def build_hub_head(dp, rel, channels):
    """hub 的 head：复刻 build_homeplus.frag_head，仅 JSON-LD 源换成 build_hub_jsonld。
    hub 页无广告位 → has_ad=False，AD_LOADER 与 pagead preconnect 均不输出。"""
    title = val(HUB_META, "title") or f"{BRAND} - {SLOGAN}"
    desc = val(HUB_META, "description")
    kws = val(HUB_META, "keywords")
    canonical = SITE_DOMAIN + ("/" if dp == "/" else "/" + dp + "/")
    jsonld = build_hub_jsonld(canonical, channels)
    ga4_on = is_true(HUB_META, "stat_ga4")
    baidu_on = is_true(HUB_META, "stat_baidu")
    pre = []
    if ga4_on:
        pre.append('<link rel="preconnect" href="https://www.googletagmanager.com">')
    if baidu_on:
        pre.append('<link rel="preconnect" href="https://hm.baidu.com">')
    head = HEAD_TEMPLATE.format(
        desc=esc(desc), kws=esc(kws), brand=BRAND, canonical=canonical,
        title=esc(title), domain=SITE_DOMAIN, rel=rel, css_ver=CSS_VER,
        fouc=FOUC, pre=''.join(pre),
        ga4=GA4_SCRIPT if ga4_on else '',
        baidu=BAIDU_SCRIPT if baidu_on else '',
        ad_loader='',
    )
    return head + "".join(f'  <script type="application/ld+json">{b}</script>\n' for b in jsonld)


def build_topics_hub(rel, channels):
    """专题导航 hub：完全还原旧世界频道导航页（channel-grid/channel-card + 独立 main）。"""
    dp = "topics"
    head = build_hub_head(dp, rel, channels)
    cards = []
    for ch in channels:
        d = ch["path"]
        url = SITE_DOMAIN + ("/" if d == "/" else "/" + d + "/")   # 页面导航内链 = 完整 URL（造物主拍板 B 方案）
        icon = ch["icon"]; label = ch["label"]; desc = ch["desc"]
        cards.append(f"""      <a class="channel-card" href="{url}">
        <div class="channel-card__icon" aria-hidden="true">{icon}</div>
        <h3 class="channel-card__title">{label}</h3>
        <p class="channel-card__desc">{desc}</p>
        <span class="channel-card__more">进入频道 →</span>
      </a>""")
    return HUB_PAGE_TEMPLATE.format(
        head=head, sprite=frag_star_sprite(), brand=BRAND, slogan=SLOGAN,
        cards=chr(10).join(cards), footer=frag_footer(rel), theme_script=HUB_THEME_SCRIPT,
    )


def main():
    print("=" * 50)
    print("miniworld build_hub_topics（专题导航 hub）")
    channels = load_hub_channels()
    print(f"频道: {[c['path'] for c in channels]}")
    html = build_topics_hub(rel_prefix("topics"), channels)
    write(os.path.join(BASE, *output_path("topics").split("/")), html)
    print("=" * 50)
    print("生成完成。")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
