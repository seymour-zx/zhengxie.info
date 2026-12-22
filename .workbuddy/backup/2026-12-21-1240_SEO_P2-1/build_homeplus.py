# -*- coding: utf-8 -*-
"""
build_homeplus.py —— 页面生成器
================================================================
读 cards.unified.xlsx + pages.unified.xlsx → 生成全部导航产品页（首页/专题页/专题导航 hub）。

片段化拼装（D-16）：
- 页面 = 骨架 + 片段，绝大多数由 pages.unified.xlsx 字段驱动。
  结构性特例仅两处：首页（WebSite JSON-LD）与 topics hub（独立频道模板）；
  分派集中在 build_page / output_path，片段内部不做页面判断。
- 片段：head 元信息（自动）/ GA4（GA4统计=加载）/ 百度统计（百度统计=加载）/ 广告位（广告位）/ 搜索框（搜索框=展示）/ 导语（导语模块=展示+频道导语）/ 卡片区（页面路径）/ footer / 首次访问声明条

排序（2026-12-16 修订：双排序键）：
- 分类按钮 = 按「行类排序」升序后的序列里、分类名首次出现顺序（2026-12-16 造物主拍板，独立于卡片序列）
- 卡片 = 仅按「卡片排序」升序（type 不参与排序），渲染时相邻 type 变化处插 grid-break 分行；py 不自动编号
- 取值容错：两键均经 int_val，空/非数字归 0；分类与卡片各按自己的键，互不影响

真理值：xlsx 布尔列按字面值判定（如 卡片渲染/页面渲染/搜索框 == "展示"，GA4统计/百度统计 == "加载"）。

用法：
    python ".build/01 task/build_homeplus.py"
"""
import os
import re
import sys
import json
import ipaddress
import hashlib
import openpyxl


# 路径（脚本目录 .build/01 task/ → 上溯两级到仓库根 → docs 发布源 / xlsx 源数据同目录）
HERE = os.path.dirname(os.path.abspath(__file__))            # 脚本所在目录 .build/01 task/（xlsx 源数据同目录）
REPO = os.path.dirname(os.path.dirname(HERE))                # 仓库根（不随 GitHub Pages 发布）
BASE = os.path.join(REPO, "docs")                            # docs/（发布源）
XLSX = HERE                                                  # xlsx/ 已随脚本移入同目录
CARDS = os.path.join(XLSX, "cards.unified.xlsx")
PAGES = os.path.join(XLSX, "pages.unified.xlsx")

SITE_DOMAIN = "https://zhengxie.info"
BRAND = "正协导航"
SLOGAN = "让每一次寻找，都不止于找到"


# 必需列：脚本实际读取的列。缺任一列 → 构建终止；列存在但无值按原逻辑继续。
REQUIRED_CARDS = frozenset(
     ["卡片排序", "页面路径", "分类名称", "卡片版式", "卡片标题", "卡片描述",
      "卡片媒体", "卡片标签", "卡片渲染", "跳转属性"]
    + [f"链符{n:02d}" for n in range(1, 11)]
    + [f"链接{n:02d}" for n in range(1, 11)]
)
REQUIRED_PAGES = frozenset(
    ["页面路径", "页面标题", "页面描述", "关键词", "频道导语", "页面渲染",
     "导语模块", "广告位", "GA4统计", "百度统计", "搜索框",
     "导航名称", "导航图标", "导航描述", "频道陈列", "页面排序"]
)


# 【步骤 4】版本戳：asset_ver() + CSS_VER/JS_VER（DEC 拍板，保留）
# ─────────────────────────────────────────────────────────────
# 资源版本戳（内容 hash，防浏览器缓存不同步——2026-08-30 造物主拍板方案 A）
# ─────────────────────────────────────────────────────────────
def asset_ver(abs_path):
    """取文件内容 md5 前 8 位作版本号；文件不可读返回 '0'。"""
    try:
        with open(abs_path, "rb") as f:
            return hashlib.md5(f.read()).hexdigest()[:8]
    except OSError:
        return "0"


CSS_VER = asset_ver(os.path.join(BASE, "assets", "css", "style.css"))
JS_VER = asset_ver(os.path.join(BASE, "assets", "js", "main.js"))


# 【步骤 5】统计广告 ID 与脚本片段（唯一权威，2026-12-02 修正）
# ─────────────────────────────────────────────────────────────
# 片段库（广告编号 = 片段索引；新增需 AdSense 后台建单元拿 slot）
# ─────────────────────────────────────────────────────────────
# 统计/广告 ID 唯一数据源（改 ID 只动这里）
ADSENSE_CLIENT = "ca-pub-6434243103158481"
GA4_ID = "G-B880S4NQVK"
BAIDU_ID = "70e38224e5ebd850150b00a19835a25f"  # 唯一数据源；main.js 仅保留 _hmt 事件埋点，不含 ID

AD_SLOTS = {
    1: ('<aside class="ad ad--top" aria-label="广告">'
        '<p class="ad__label">广告</p>'
        '<ins class="adsbygoogle" style="display:block" '
        f'data-ad-client="{ADSENSE_CLIENT}" data-ad-slot="5952548493" '
        'data-ad-format="auto" data-full-width-responsive="true"></ins>'
        '<script>(adsbygoogle = window.adsbygoogle || []).push({});</script></aside>'),
    2: ('<aside class="ad ad--bottom" aria-label="广告">'
        '<p class="ad__label">广告</p>'
        '<ins class="adsbygoogle" style="display:block" '
        f'data-ad-client="{ADSENSE_CLIENT}" data-ad-slot="4856101005" '
        'data-ad-format="auto" data-full-width-responsive="true"></ins>'
        '<script>(adsbygoogle = window.adsbygoogle || []).push({});</script></aside>'),
}
AD_LOADER = (f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js'
             f'?client={ADSENSE_CLIENT}" crossorigin="anonymous"></script>')
GA4_SCRIPT = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>'
              '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}'
              f'gtag("js",new Date());gtag("config","{GA4_ID}");</script>')
BAIDU_SCRIPT = ('<script>var _hmt=_hmt||[];(function(){var hm=document.createElement("script");'
                f'hm.src="https://hm.baidu.com/hm.js?{BAIDU_ID}";'
                'var s=document.getElementsByTagName("script")[0];s.parentNode.insertBefore(hm,s);})();</script>')
FOUC = ('<script>(function(){try{var t=localStorage.getItem("zx_theme");'
        'if(t==="dark"){document.documentElement.setAttribute("data-theme","dark");}}catch(e){}})();</script>')

# 【步骤 6】HTML 模板常量【改写候选：外置为 .html 片段文件】
# ── 页面模板常量（结构固定，函数只负责装配数据）──────────────────
HEAD_TEMPLATE = """  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
  <meta http-equiv="Pragma" content="no-cache">
  <meta http-equiv="Expires" content="0">
  <meta name="description" content="{desc}">
  <meta name="keywords" content="{kws}">
  <meta name="author" content="{brand}">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="{canonical}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{domain}/assets/images/og-image.png">
  <meta property="og:site_name" content="{brand}">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{desc}">
  <meta name="theme-color" content="#9E1B22" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#1E1B1F" media="(prefers-color-scheme: dark)">
  <link rel="manifest" href="{rel}assets/json/manifest.json">
  <link rel="stylesheet" href="{rel}assets/css/style.css?v={css_ver}">
  <link rel="icon" type="image/svg+xml" href="{rel}assets/images/logo.svg">
  <link rel="apple-touch-icon" href="{rel}assets/images/logo.svg">
  {fouc}
  {pre}
  {ga4}
  {baidu}
  {ad_loader}
  <title>{title}</title>
"""

CATEGORY_NAV_TEMPLATE = """  <nav class="category-nav" aria-label="分类筛选">
    <div class="wrap category-nav__inner">
      <button type="button" class="category-nav__logo category-btn active" data-cat="all" aria-pressed="true" aria-label="全部">
        <span class="logo__brand" aria-hidden="true"><span>{brand_short}</span><span>导航</span></span>
        <span class="logo__all" aria-hidden="true">全部</span>
      </button>
      <ul class="category-nav__list track" id="category-bar">{items}
      </ul>
      <button type="button" class="category-nav__fav" id="fav-toggle" aria-pressed="false" aria-label="本地收藏">
        <span class="category-nav__fav-star" aria-hidden="true">☆</span>
        <span class="category-nav__fav-text" aria-hidden="true"><span>本地</span><span>收藏</span></span>
      </button>
    </div>
  </nav>
"""

SCROLL_BTNS_HTML = """  <!-- 滚动按钮组：4 个独立按钮，按滚动位置只显示 1 个 -->
  <div class="scroll-btns" id="scroll-btns">
    <button type="button" class="scroll-btn scroll-btn--up" data-target="up" aria-label="向上滚到分类容器下方">
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M12 4l-8 8h5v8h6v-8h5z" fill="currentColor"/>
      </svg>
    </button>
    <button type="button" class="scroll-btn scroll-btn--top" data-target="top" aria-label="到顶部">
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M3 2.5h18v2h-18z" fill="currentColor"/>
        <path d="M12 4l-8 8h5v8h6v-8h5z" fill="currentColor"/>
      </svg>
    </button>
    <button type="button" class="scroll-btn scroll-btn--down" data-target="down" aria-label="向下滚到分类容器下方">
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M12 20l-8-8h5v-8h6v8h5z" fill="currentColor"/>
      </svg>
    </button>
    <button type="button" class="scroll-btn scroll-btn--bottom" data-target="bottom" aria-label="到底部">
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M12 20l-8-8h5v-8h6v8h5z" fill="currentColor"/>
        <path d="M3 19.5h18v2h-18z" fill="currentColor"/>
      </svg>
    </button>
  </div>
"""

CONSENT_BAR_HTML = """  <div class="official-banner" id="consent-bar" role="note" aria-label="声明">
    <p class="official-banner__text">本站为独立第三方导航站，与任何官方机构无隶属关系、无官方授权；收录链接仅作索引聚合，不代表本站立场或担保。</p>
    <button type="button" class="official-banner__close" id="consent-close" aria-label="关闭">×</button>
  </div>
"""

THEME_TOGGLE_HTML = '''        <button type="button" class="theme-toggle" id="theme-toggle" aria-label="切换深色/浅色模式" aria-pressed="false">
          <svg class="theme-toggle__sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.2" y1="4.2" x2="5.6" y2="5.6"/><line x1="18.4" y1="18.4" x2="19.8" y2="19.8"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.2" y1="19.8" x2="5.6" y2="18.4"/><line x1="18.4" y1="5.6" x2="19.8" y2="4.2"/></svg>
          <svg class="theme-toggle__moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>
        </button>'''

FOOTER_TEMPLATE = """  <footer class="footer">
    <div class="footer__inner wrap">
      <p class="footer__copyright">© 2020-2026 {brand} · {slogan}</p>
      <nav class="footer__nav" aria-label="页脚导航">
        <a target="_self" href="{domain}/">首页</a>
        <a target="_self" href="{domain}/topics/">专题导航</a>
        <a target="_self" href="{domain}/articles/">文章随笔</a>
        <a target="_self" href="{domain}/tools/">实用工具</a>
        <a target="_self" href="{domain}/pages/overview/">网站全景</a>
        <a target="_self" href="{domain}/pages/guide/">使用指南</a>
        <a target="_self" href="{domain}/pages/submit/">收录申请</a>
        <a target="_self" href="{domain}/pages/about/">关于本站</a>
        <a target="_self" href="{domain}/pages/contact/">联系我们</a>
        <a target="_self" href="{domain}/pages/privacy/">隐私政策</a>
        <a target="_self" href="{domain}/pages/disclaimer/">免责声明</a>
        <a target="_self" href="{domain}/pages/sitemap/">站点地图</a>
        <a target="_self" href="{domain}/pages/changelog/">更新日志</a>
      </nav>
      <div class="footer__tools">
{tools}      </div>
    </div>
  </footer>
"""

PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
{head}</head>
<body>
  {sprite}
  <a href="#cards-container" class="skip-link">跳到主内容</a>
  {consent}
  <header class="hero">
    <h1 class="hero__logo">{brand}</h1>
    <{slogan_tag} class="hero__slogan">{slogan_text}</{slogan_tag}>
{search}{intro}  </header>
{ads_top}  <div class="sticky-top">
{nav}    <section class="site-search" aria-label="站内筛选">
      <div class="wrap">
        <input type="search" id="site-search-input" placeholder="在正协导航内筛选：标题 / 描述 / 分类 / 标签" autocomplete="off">
      </div>
    </section>
    <section class="result-count wrap" aria-label="筛选结果统计">
      <p class="result-count__text" id="result-count">共 {card_count} 张卡片</p>
    </section>
    <section class="filter-tags wrap" id="filter-tags" aria-label="筛选标签">
      <span class="filter-tags__hint" id="filter-tags-hint">当前筛选：</span>
      <div class="track filter-tags__track" id="filter-tags-track"></div>
      <button type="button" class="filter-tag__clear" id="filter-tag-clear" hidden>清除筛选</button>
    </section>
  </div>
  <main class="cards-container wrap" id="cards-container" aria-label="卡片列表">
{cards}  </main>
  <div class="empty-state" id="empty-state" hidden><p class="empty-state__text">没有找到匹配的结果，换个关键词或分类试试</p></div>
{ads_bottom}{footer}
{scroll_btns}
  <script src="{rel}assets/js/main.js?v={js_ver}"></script>
</body>
</html>
"""

# 首次访问声明条 JS 已收敛到 assets/js/main.js（单一真源，2026-08-31 造物主决议）。
# 不再内联进 HTML：消除与 main.js 的重复维护，并去除内联脚本的 CSP 隐患。
# 收敛后声明条逻辑仅由 main.js 顶部 IIFE 负责（详见 assets/js/main.js 第 13 节）。

# 【步骤 8】外链属性预设与域名列表（README 权威，保留）
# ─────────────────────────────────────────────────────────────
SAME_DOMAIN_ATTR = 'target="_self"'  # 本站：原地打开
SAME_FAMILY_ATTR = 'target="_blank" rel="noopener"'
MARKETING_ATTR = 'target="_blank" rel="sponsored noopener noreferrer nofollow"'
UGCCOMMENT_ATTR = 'target="_blank" rel="ugc noopener noreferrer nofollow"'
EXPOSED_ATTR = 'target="_blank" rel="noopener" referrerpolicy="origin"'  # 政务官方：公开来源、传递权重
DEFAULT_LINK_ATTR = 'target="_blank" rel="nofollow noopener noreferrer"'
STANDARD_ATTR = 'target="_blank" rel="nofollow noopener" referrerpolicy="origin"'

# 【DEC-003 · 2026-12-09】xlsx「跳转属性」列：中文档名 → 7 档属性；空值/非法值 → DEFAULT（不做域名判定）
LINK_ATTR_BY_NAME = {
    "本站": SAME_DOMAIN_ATTR,
    "关联域名": SAME_FAMILY_ATTR,
    "营销匿名": MARKETING_ATTR,
    "评论匿名": UGCCOMMENT_ATTR,
    "背书传权": EXPOSED_ATTR,
    "默认匿名": DEFAULT_LINK_ATTR,
    "给来源不传权重": STANDARD_ATTR,
}


# 【步骤 9】通用工具函数（val/int_val/esc/is_true/rel_prefix）
# ─────────────────────────────────────────────────────────────
# 通用工具
# ─────────────────────────────────────────────────────────────
def val(r, k, default=""):
    """取单元格值并去除首尾空白；缺失或空白返回 default。"""
    v = r.get(k)
    return default if v is None or v == "" else str(v).strip()


def int_val(r, k, default=0):
    try:
        return int(r.get(k) or default)
    except (ValueError, TypeError):
        return default


def esc(s):
    """HTML 转义：& < > " ' 五字符（P3 加固：补齐单引号，覆盖单引号属性场景）。"""
    s = str(s)
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;").replace("'", "&#x27;"))


def require_columns(header, required, path):
    """校验表头必需列：缺任一列即刻终止（打印缺失清单）。有列无值不检查。"""
    missing = [c for c in required if c not in header]
    if missing:
        sys.stderr.write(
            "\n[致命] xlsx 缺少必需列，构建已终止。\n"
            f"  文件: {path}\n"
            f"  缺失 {len(missing)} 列: {', '.join(sorted(missing))}\n"
            "  请补齐表头；列顺序可任意，值可为空。\n"
        )
        sys.exit(1)


# 【步骤 24-26】head 元信息与三态 JSON-LD（canonical_url/jsonld_script/render_head 为两脚本共用）
# ─────────────────────────────────────────────────────────────
# 片段生成
# ─────────────────────────────────────────────────────────────
def canonical_url(dp):
    """页面路径 → canonical URL（单一权威：主脚本与 hub 脚本共用）。"""
    return SITE_DOMAIN + ("/" if dp == "/" else "/" + dp + "/")


def jsonld_script(blocks):
    """JSON-LD 块统一渲染（安全：转义 `<` 防 `</script>` 闭合注入，JSON 语义不变）。

    单一权威：build_homeplus 与 build_hub_topics 均调用本函数，消除 head 拼装复刻。
    """
    return "".join(
        f'  <script type="application/ld+json">{b.replace("<", "\\u003c")}</script>\n'
        for b in blocks
    )


def render_head(title, desc, kws, canonical, rel, has_ad, ga4_on, baidu_on, jsonld):
    """head 拼装唯一实现（两脚本共用）：模板 + 预连接 + 统计/广告 loader + 安全 JSON-LD。"""
    pre = []
    if ga4_on:
        pre.append('<link rel="preconnect" href="https://www.googletagmanager.com">')
    if baidu_on:
        pre.append('<link rel="preconnect" href="https://hm.baidu.com">')
    if has_ad:
        pre.append('<link rel="preconnect" href="https://pagead2.googlesyndication.com">')
    head = HEAD_TEMPLATE.format(
        desc=esc(desc), kws=esc(kws), brand=BRAND, canonical=esc(canonical),
        title=esc(title), domain=SITE_DOMAIN, rel=rel, css_ver=CSS_VER,
        fouc=FOUC, pre=''.join(pre),
        ga4=GA4_SCRIPT if ga4_on else '',
        baidu=BAIDU_SCRIPT if baidu_on else '',
        ad_loader=AD_LOADER if has_ad else '',
    )
    return head + jsonld_script(jsonld)


def frag_head(page, dp, has_ad, rel=""):
    """head 元信息（自动生成：title/meta/OG/Twitter/JSON-LD/canonical 同源联动）"""
    title = val(page, "页面标题") or f"{BRAND} - {SLOGAN}"
    desc = val(page, "页面描述")
    kws = val(page, "关键词")
    canonical = canonical_url(dp)
    jsonld = build_jsonld(page, dp, canonical)
    return render_head(
        title, desc, kws, canonical, rel, has_ad,
        val(page, "GA4统计") == "加载", val(page, "百度统计") == "加载", jsonld,
    )


def build_jsonld(page, dp, canonical):
    """返回 JSON-LD 块列表（每块一个 <script>）。"""
    title = val(page, "页面标题") or BRAND
    desc = val(page, "页面描述")
    if dp == "/":
        return [json.dumps({
            "@context": "https://schema.org", "@type": "WebSite",
            "name": title, "url": canonical, "description": desc,
            "potentialAction": {"@type": "SearchAction",
                                "target": canonical + "?q={search_term_string}",
                                "query-input": "required name=search_term_string"},
        }, ensure_ascii=False)]
    # 专题页：WebPage + BreadcrumbList（面包屑：首页 › 专题导航 › 本专题）
    webpage_ld = json.dumps({"@context": "https://schema.org", "@type": "WebPage",
                             "name": title, "url": canonical, "description": desc,
                             "isPartOf": {"@type": "WebSite", "name": BRAND,
                                          "url": SITE_DOMAIN + "/"}}, ensure_ascii=False)
    topic_name = title.split(" - ")[0]
    bc = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList",
                     "itemListElement": [
                         {"@type": "ListItem", "position": 1, "name": "首页", "item": SITE_DOMAIN + "/"},
                         {"@type": "ListItem", "position": 2, "name": "专题导航", "item": SITE_DOMAIN + "/topics/"},
                         {"@type": "ListItem", "position": 3, "name": topic_name, "item": canonical},
                     ]}, ensure_ascii=False)
    return [webpage_ld, bc]


# 【步骤 17】frag_search_box【改写候选：21 个引擎外置 xlsx】
def frag_search_box():
    """集合搜索框：还原旧世界 engine 页结构（hero__search + hero__engines 主引擎 + hero__searchrow + track 更多引擎滑道）。
    main.js 用 [data-engine] 绑定 + #engine-input，类名必须匹配旧 CSS。"""
    main_engines = [
        ("baidu", "https://www.baidu.com/s?wd=", "百度", False),
        ("google", "https://www.google.com/search?q=", "Google", True),
        ("bing", "https://www.bing.com/search?q=", "必应", False),
    ]
    more_engines = [
        ("taobao", "https://s.taobao.com/search?q=", "淘宝"),
        ("jd", "https://search.jd.com/Search?keyword=", "京东"),
        ("pdd", "https://mobile.yangkeduo.com/search_result.html?search_key=", "拼多多"),
        ("zhihu", "https://www.zhihu.com/search?q=", "知乎"),
        ("baike", "https://baike.baidu.com/item/", "百度百科"),
        ("wiki", "https://zh.wikipedia.org/w/index.php?search=", "维基百科"),
        ("bilibili", "https://search.bilibili.com/all?keyword=", "B站"),
        ("douyin", "https://www.douyin.com/search/", "抖音"),
        ("github", "https://github.com/search?q=", "GitHub"),
        ("stackoverflow", "https://stackoverflow.com/search?q=", "Stack Overflow"),
        ("juejin", "https://juejin.cn/search?query=", "掘金"),
        ("weibo", "https://s.weibo.com/weibo?q=", "微博"),
        ("weixin", "https://weixin.sogou.com/weixin?type=2&query=", "微信搜一搜"),
        ("toutiao", "https://so.toutiao.com/search?keyword=", "头条搜索"),
        ("music163", "https://music.163.com/#/search/m/?s=", "网易云音乐"),
        ("youdao", "https://dict.youdao.com/search?q=", "有道翻译"),
        ("amap", "https://www.amap.com/search/?query=", "高德地图"),
        ("scholar", "https://scholar.google.com/scholar?q=", "Google Scholar"),
    ]
    main_html = "".join(
        f'<button type="button" data-engine="{k}" data-url="{esc(u)}"'
        f'{" class=\"active\"" if act else ""} aria-pressed="{"true" if act else "false"}">{esc(n)}</button>'
        for k, u, n, act in main_engines
    )
    more_html = "".join(
        f'<button type="button" data-engine="{k}" data-url="{esc(u)}" aria-pressed="false">{esc(n)}</button>'
        for k, u, n in more_engines
    )
    return f"""    <form class="hero__search" id="engine-search" action="#" role="search" aria-label="集合搜索">
      <div class="hero__engines" role="tablist" aria-label="主搜索引擎">
        {main_html}
      </div>
      <div class="hero__searchrow">
        <input type="search" id="engine-input" placeholder="输入关键词，搜索全网" autocomplete="off">
        <button type="submit">搜一下</button>
      </div>
      <div class="track hero__engines-track" role="tablist" aria-label="更多引擎">
        {more_html}
      </div>
    </form>
"""


# 【步骤 18】frag_intro：频道导语 开关
def frag_intro(page):
    enabled = val(page, "导语模块") == "展示"
    content = val(page, "频道导语")
    if enabled and content:
        return f'    <section class="channel-intro" aria-label="专题介绍">\n      <p class="channel-intro__desc">{esc(content)}</p>\n    </section>\n'
    return ""


# 【步骤 19】frag_ads：按 ad--bottom 拆顶/底
def frag_ads(slot_numbers):
    """按插槽 CSS 类拆分顶部/底部广告片段：含 ad--bottom 类 → 底部，其余 → 顶部。
    返回 (top_html, bottom_html)；无对应插槽时返回空串。
    修复：原实现把 slot 1/2 拼成一段只插在顶部，导致 ad--bottom 也跑到页面上部。"""
    top, bottom = [], []
    for n in slot_numbers:
        if n not in AD_SLOTS:
            continue
        frag = "  " + AD_SLOTS[n]
        (bottom if "ad--bottom" in AD_SLOTS[n] else top).append(frag)
    return ("\n".join(top) + "\n" if top else "",
            "\n".join(bottom) + "\n" if bottom else "")


# 【步骤 23】frag_category_nav：分类按钮滑道
def frag_category_nav(categories):
    """分类导航：还原旧世界结构——category-nav__inner + logo 双文字 + ul.category-nav__list.track 滑道（id=category-bar，main.js 依赖）+ 文本星标 fav。
    结构与旧世界 index.html 一致，main.js / style.css 继承自旧世界，类名必须匹配。"""
    btns = []
    for c in categories:
        btns.append(f'<li><h2><button type="button" class="category-btn" data-cat="{esc(c)}" aria-pressed="false">{esc(c)}</button></h2></li>')
    return CATEGORY_NAV_TEMPLATE.format(
        brand_short=esc(BRAND.split("导航")[0]),
        items="\n".join("        " + b for b in btns),
    )


# 【步骤 27】frag_scroll_btns：4 枚滚动按钮
def frag_scroll_btns():
    """滚动按钮组：4 个独立按钮（up/top/down/bottom），按滚动位置只显示 1 个。
    还原旧世界结构（id=scroll-btns，main.js 依赖 data-target 循环切换）。"""
    return SCROLL_BTNS_HTML


# 【步骤 27】frag_star_sprite：收藏星形 symbol
def frag_star_sprite():
    return ('<svg width="0" height="0" aria-hidden="true" focusable="false" '
            'style="position:absolute;width:0;height:0;overflow:hidden">'
            '<symbol id="zx-fav-star" viewBox="0 0 24 24">'
            '<path d="M12 17.27L18.18 21l-1.64-7.03L22 9.24l-7.19-.61L12 2 '
            '9.19 8.63 2 9.24l5.46 4.73L5.82 21z" fill="none" stroke="currentColor" '
            'stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/></symbol></svg>')


# 【步骤 31】parse_tags：英文逗号分隔、去空去重
def parse_tags(raw):
    """tags 用英文逗号分隔，去空去重，保持顺序"""
    seen = []
    for t in str(raw or "").split(","):
        t = t.strip()
        if t and t not in seen:
            seen.append(t)
    return seen


# 【步骤 32】collect_links【改写候选：循环 10 组，实际仅 link1~4 非空】
# 外链协议白名单（P0-02 安全）：仅放行 http/https/mailto/tel（存量 19 条业务链接），
# 拒绝 javascript:/data:/vbscript: 等可执行协议，防止 href 属性注入 XSS。
SAFE_LINK_SCHEMES = ("http", "https", "mailto", "tel")


def is_safe_link(url):
    """协议白名单判定：有 scheme 时必须在白名单内；无 scheme（相对路径）放行。"""
    s = (url or "").strip()
    m = re.match(r"^([A-Za-z][A-Za-z0-9+.-]*):", s)
    if not m:
        return True  # 相对路径，无协议头
    return m.group(1).lower() in SAFE_LINK_SCHEMES


def collect_links(c):
    """从 链符NN/链接NN 组读取链接（url 非空且协议安全才计入；name 缺省回退 url）。
    按 01→10 顺序，保证第 1 组优先作收藏 key / JSON-LD 首项。"""
    items = []
    for n in range(1, 11):
        name = val(c, f"链符{n:02d}")
        url = val(c, f"链接{n:02d}")
        if url and is_safe_link(url):
            items.append((name or url, url))
    return items


# 【步骤 30】is_url / first_char / is_color：media 与链接的校验工具
_DOMAIN_RE = re.compile(r"^(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$")


def _valid_ip(host):
    """严格 IP 校验（P3-R6）：拒绝 999.999.999.999 这类伪 IPv4。"""
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def is_url(s):
    """合规 URL：http/https + 合法主机（域名/IP/localhost）。不合规视为空 → 文字占位。"""
    s = (s or "").strip()
    if not s.startswith(("http://", "https://")):
        return False
    rest = s.split("://", 1)[1].split("/", 1)[0].split("?", 1)[0].split("#", 1)[0]
    host = rest.rsplit("@", 1)[-1].split(":")[0].strip("[]").lower()
    if host == "localhost" or _valid_ip(host):
        return True
    return bool(_DOMAIN_RE.match(host))


def first_char(title):
    """取标题首字符做文字 logo；英文首字母大写"""
    s = (title or "").strip()
    if not s:
        return "站"
    ch = s[0]
    return ch.upper() if ch.isascii() and ch.isalpha() else ch


_COLOR_RE = re.compile(
    r"^\s*("
    r"#[0-9a-fA-F]{3,8}"
    r"|rgba?\s*\([^)]*\)"
    r"|hsla?\s*\([^)]*\)"
    r"|transparent"
    r")\s*$"
)
_NAMED_COLORS = {
    "transparent", "black", "white", "red", "green", "blue", "yellow", "orange",
    "purple", "gray", "grey", "cyan", "magenta", "pink", "brown", "lime",
    "navy", "teal", "silver", "gold", "maroon", "olive", "aqua", "fuchsia",
}


def is_color(s):
    """判是否为 CSS 合法颜色值（#hex/rgb()/rgba()/hsl()/hsla()/transparent/常见颜色名）。"""
    s = (s or "").strip()
    if not s:
        return False
    m = _COLOR_RE.match(s)
    if not m:
        return s.lower() in _NAMED_COLORS
    grp = m.group(1)
    if grp.startswith("#") or grp == "transparent":
        return True
    # rgb/rgba/hsl/hsla：校验参数范围
    inner = grp[grp.find("(") + 1:grp.rfind(")")]
    parts = [p.strip() for p in inner.split(",") if p.strip() != ""]
    if len(parts) not in (3, 4):
        return False
    try:
        for i, p in enumerate(parts):
            if i == 3:  # alpha
                if not (0.0 <= float(p) <= 1.0):
                    return False
            elif p.endswith("%"):
                if not (0 <= int(p[:-1]) <= 100):
                    return False
            else:
                if grp.startswith("hsl"):
                    if not (0 <= int(p) <= 360):
                        return False
                elif not (0 <= int(p) <= 255):
                    return False
    except ValueError:
        return False
    return True


# 【步骤 33】link_attr：6 档外链属性（xlsx「跳转属性」列唯一权威）
# 【DEC-003 · 2026-12-09 修订】卡片链接不做域名自动判定：列值合法 → 对应档；空值/非法值 → DEFAULT。
def link_attr(override=""):
    """xlsx「跳转属性」列 → 6 档属性；空值/非法值一律 DEFAULT。"""
    return LINK_ATTR_BY_NAME.get((override or "").strip(), DEFAULT_LINK_ATTR)


# 【步骤 30】build_media（P2-R2：抽取公共图片片段，消除三处重复）
def _img_media(src, bg=""):
    """图片形态唯一实现：bg 非空时输出色衬底，否则纯图（字节输出与原模板一致）。"""
    style = f' style="background:{esc(bg)}"' if bg else ""
    return (f'<div class="card__media"{style}>'
            '<img class="card__media-img" src="{src}" alt="" '
            'loading="lazy" decoding="async" referrerpolicy="no-referrer" '
            'onerror="this.remove()"></div>').format(src=esc(src))


def build_media(media, title):
    """卡片图区：5 形态（与旧世界一致）——纯URL图 / URL+色衬底 / 纯色块 / 字符+色 / 标题首字兜底 fallback"""
    raw = (media or "").strip()
    head, tail = raw, ""
    if "," in raw:
        # 【2026-12-20 修复】仅当「最后一个逗号之后」是合法色值时才拆为 URL,色值；
        # 否则整串即 URL（百度图片 query 参数自带逗号，旧 partition 会把它截断导致裂图）。
        h, _, t = raw.rpartition(",")
        if is_color(t.strip()):
            head, tail = h.strip(), t.strip()
    if is_url(head) and not tail:
        return _img_media(head)
    if is_url(head) and tail and is_color(tail):
        return _img_media(head, tail)
    if is_url(head):
        return _img_media(head)  # 兜底：整串 URL（含未拆分的逗号参数）
    if is_color(head):
        return ('<div class="card__media card__media--color" '
                'style="background:{bg}"></div>').format(bg=esc(head))
    if tail and is_color(tail):
        return ('<div class="card__media" style="background:{bg}">'
                '<span class="card__media-fallback">{ch}</span></div>').format(bg=esc(tail), ch=esc(head))
    return ('<div class="card__media">'
            '<span class="card__media-fallback" aria-hidden="true">{fb}</span></div>').format(fb=esc(first_char(title)))


# 【2026-12-20 新增】build_carousel：电商轮播图（卡片版式 4/5 专用）
# 媒体单元格按中文逗号「，」拆成 N 个 URL → N 张图。
# 只按全角「，」拆：URL 自带的半角逗号参数（如百度 u=315987885,4050958705）不会被误拆。
# 无合法 URL → 降级 build_media（首字占位等原有 5 形态）；单个 URL → 轮播骨架但不出箭头/圆点（JS 亦按 count 隐藏控件）。
def build_carousel(media, title):
    """媒体单元格 → 轮播图 HTML：每张图 = 一个 slide + 一个圆点；无合法 URL → 降级 build_media。"""
    raw = (media or "").strip()
    # 只按全角「，」拆；半角逗号保留给 URL 自带参数（如百度 u=1,2）。
    parts = [p.strip() for p in raw.split("，") if p.strip()]
    urls = [p for p in parts if is_url(p)]
    if not urls:
        return build_media(media, title)   # 无合法图 → 首字占位等原有 5 形态兜底
    n = len(urls)
    slides = "".join(
        '<div class="carousel__slide">'
        '<img class="card__media-img" src="{src}" alt="" '
        'loading="lazy" decoding="async" referrerpolicy="no-referrer" '
        'onerror="this.remove()"></div>'
        .format(src=esc(u)) for u in urls
    )
    dots = "".join(
        '<button type="button" class="carousel__dot{active}" data-idx="{i}" '
        'aria-label="第{n}张"></button>'
        .format(active=" is-active" if i == 0 else "", i=i, n=i + 1)
        for i in range(n)
    )
    arrows = ""
    if n > 1:
        arrows = (
            '<button type="button" class="carousel__arrow carousel__arrow--prev" aria-label="上一张">‹</button>'
            '<button type="button" class="carousel__arrow carousel__arrow--next" aria-label="下一张">›</button>'
        )
    return (
        '<div class="card__media card__media--carousel" data-carousel data-count="{n}">'
        '<div class="carousel__track">{slides}</div>'
        '{arrows}'
        '<div class="carousel__dots">{dots}</div>'
        '</div>'
    ).format(n=n, slides=slides, arrows=arrows, dots=dots)


# 【步骤 31】build_tags：分类名固定第 1 个标签（铁律）
def build_tags(category, tags):
    """标签行：其余标签在前，分类名固定放末尾（去重）——按钮可点击筛选"""
    parts = []
    for t in tags:
        if t == category:
            continue
        parts.append(f'<button type="button" class="card__tag" '
                     f'data-tag="{esc(t)}">{esc(t)}</button>')
    parts.append(f'<button type="button" class="card__tag card__tag--cat" '
                 f'data-tag="{esc(category)}">{esc(category)}</button>')
    return '<div class="card__tags">' + "".join(parts) + "</div>"


# 【步骤 32】build_links：外链属性 + 箭头；无链接空占位
def build_links(links, override=""):
    """卡片外链：属性 = xlsx「跳转属性」列唯一决定（空值/非法值 → DEFAULT）+ 箭头；
    无链接 → 空 div 占位（与旧世界一致）。
    造物主拍板：无链接卡「空行占位就行」，不加任何提示文字（如暂无网址），备注列由造物主在 xlsx 自加。"""
    if not links:
        return '<div class="card__links"></div>'
    parts = []
    for name, url in links:
        attr = link_attr(override)
        parts.append(f'<a class="card__link" href="{esc(url)}" '
                     f'{attr}>{esc(name)}<span class="card__link-arrow" aria-hidden="true">↗</span></a>')
    return '<div class="card__links">' + "".join(parts) + "</div>"


# FAV_SVG：收藏按钮 SVG
FAV_SVG = '<svg aria-hidden="true" focusable="false"><use href="#zx-fav-star"></use></svg>'


# 【步骤 29】frag_card：单卡渲染（type 类/fav key）
def frag_card(c):
    """卡片渲染：对齐旧世界 build_card（type 类 / media 5 形态 / tags 按钮 / links 属性+箭头 / fav key 规则）
    无链接卡 = 空行占位（与旧世界一致，不加提示文字，造物主拍板）。"""
    t = val(c, "卡片标题")
    d = val(c, "卡片描述")
    cat = val(c, "分类名称")
    layout = val(c, "卡片版式", "1")
    cls = {"1": "card--t1", "2": "card--t2", "3": "card--t3",
           "4": "card--t4", "5": "card--t5"}.get(layout, "card--t2")
    # 版式 4/5 = t2/t3 的轮播改版：媒体区用电商轮播（中文逗号分隔多图）。
    if layout in ("4", "5"):
        media_html = build_carousel(val(c, "卡片媒体"), t)
    else:
        media_html = build_media(val(c, "卡片媒体"), t)
    tags_html = build_tags(cat, parse_tags(val(c, "卡片标签")))
    links = collect_links(c)
    links_html = build_links(links, val(c, "跳转属性"))
    # 收藏 key：有链接用首个 URL（最稳）；无链接回退 标题#卡片排序
    if links:
        fav_key = links[0][1]
    else:
        fav_key = f"{(t or cat or 'card')}#{val(c, '卡片排序')}"
    return (f'    <article class="card {cls}" data-cat="{esc(cat)}">'
            f'{media_html}'
            f'<h3 class="card__title">{esc(t)}</h3>'
            f'<button type="button" class="card__fav" data-key="{esc(fav_key)}" '
            f'aria-label="收藏/取消收藏" aria-pressed="false">{FAV_SVG}</button>'
            f'<p class="card__desc">{esc(d)}</p>'
            f'{tags_html}{links_html}'
            f'</article>\n')


# 【步骤 27】frag_consent_bar：第三方声明条
def frag_consent_bar():
    return CONSENT_BAR_HTML


# 【步骤 27】frag_footer：页脚 + 主题切换
def frag_footer(rel=""):
    return FOOTER_TEMPLATE.format(
        brand=BRAND, slogan=SLOGAN, domain=SITE_DOMAIN, tools=THEME_TOGGLE_HTML,
    )


# ===== C. 页面组装 =====
# ─────────────────────────────────────────────────────────────
# 页面组装
# ─────────────────────────────────────────────────────────────
# 【步骤 16】parse_ad_slots：逗号串 → 插槽号列表
def parse_ad_slots(page):
    """解析 广告位 字段（"1,3" 式逗号分隔），返回插槽号列表；空/缺失返回 []。"""
    raw = page.get("广告位")
    if not raw:
        return []
    slots = []
    for part in str(raw).split(","):
        p = part.strip()
        if p.isdigit():
            slots.append(int(p))
    return slots


# 【步骤 20】卡片过滤 + 排序【铁律：按指定键排序 + 卡片渲染=展示 过滤】
def _sorted_page_cards(cards, key="卡片排序"):
    """过滤 + 按 key 升序（默认卡片排序；分类顺序传"行类排序"）。
    2026-12-16 扩为双键：分类按行类排序、卡片按卡片排序，各取各键（type 不参与排序）。"""
    selected = [c for c in cards if val(c, "卡片渲染") == "展示"]
    selected.sort(key=lambda c: int_val(c, key, 0))
    return selected


def group_cards_by_page(cards):
    """一次遍历按 页面路径 分组，替代每页 O(页×卡) 全量扫描；组内口径不变（P2-R3）。"""
    groups = {}
    for c in _sorted_page_cards(cards):
        groups.setdefault(val(c, "页面路径"), []).append(c)
    return groups


# 【步骤 21】ordered_categories【铁律：首次出现顺序】
def ordered_categories(cards):
    """分类按钮顺序 = 本页卡片 分类名称 首次出现顺序。"""
    cats = []
    for c in cards:
        cat = val(c, "分类名称")
        if cat and cat not in cats:
            cats.append(cat)
    return cats


# 【步骤 22】render_cards【铁律：type 变化插 grid-break】
def render_cards(cards):
    """卡片区渲染：相邻 type（卡片版式）变化处插入 grid-break 强制换行（不同类型不共行）。
    type 不参与排序（2026-09-30 拍板修订，有意偏离旧世界"先 type 分组"模式）。"""
    parts = []
    prev_type = None
    for c in cards:
        t = val(c, "卡片版式", "1")
        if prev_type is not None and t != prev_type:
            parts.append('<div class="grid-break" aria-hidden="true"></div>')
        prev_type = t
        parts.append(frag_card(c))
    return "".join(parts)


# 【步骤 38a】output_path：/ → index.html；topics → topics/index.html
def output_path(dp):
    """页面路径 → 发布目录下的文件路径（结构性特例集中于此，其余一律 <dp>/index.html）。

    安全（P1-04）：拒绝绝对路径、`..` 穿越、反斜杠与空字节，防 xlsx 路径字段越权写入。
    """
    if dp == "/":
        return "index.html"
    if not dp or dp.startswith("/") or ".." in dp or "\\" in dp or "\x00" in dp:
        raise ValueError(f"[致命] 非法页面路径（拒绝构建）: {dp!r}")
    return dp + "/index.html"


def rel_prefix(dp):
    """相对路径前缀：根目录(''/ '/')→''，其余按层级深度补 '../'。
    本地 file:// 与 GitHub Pages 根/子路径均兼容，对齐旧世界相对路径规范。"""
    depth = 0 if dp in ("/", "") else len(dp.split("/"))
    return ("../" * depth) if depth else ""


# 【步骤 38a】write：makedirs + 落盘 + 日志
def write(path, content):
    """落盘到 BASE 内（P1-04 纵深防御：realpath 必须位于 BASE 之下）。"""
    abs_path = os.path.abspath(path)
    base_abs = os.path.abspath(BASE)
    if os.path.commonpath([base_abs, abs_path]) != base_abs:
        raise ValueError(f"[致命] 写入路径越出发布目录（拒绝构建）: {abs_path!r}")
    os.makedirs(os.path.dirname(abs_path), exist_ok=True)
    with open(abs_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  生成 {os.path.relpath(abs_path, BASE)} ({len(content)} 字节)")


# 【步骤 15】build_page：普通页装配；hub 特例提前返回
def build_page(dp, page, page_cards):
    """生成页面：分类按钮只显示本页分类（首次出现顺序）。
    铁律：enabled 空 = 不渲染。hub 页由 build_hub_topics.py 单独生成，本函数不再处理。
    page_cards 由 main 预分组传入（P2-R3），口径与 _sorted_page_cards 一致。"""
    rel = rel_prefix(dp)
    slot_numbers = parse_ad_slots(page)
    search_box = frag_search_box() if val(page, "搜索框") == "展示" else ""
    intro = frag_intro(page)
    ads_top, ads_bottom = frag_ads(slot_numbers)
    # 2026-12-16 双键：分类顺序按「行类排序」派生，卡片序列仍按「卡片排序」（page_cards 原序）
    page_cats = ordered_categories(_sorted_page_cards(page_cards, "行类排序"))
    cards_html = render_cards(page_cards)
    nav = frag_category_nav(page_cats)
    # P2-7：专题页在 hero 的 slogan 行输出带专题名的 h2（首页仍为 p，不破坏视觉骨架）
    if dp == "/":
        slogan_tag, slogan_text = "p", SLOGAN
    else:
        topic = val(page, "导航名称")
        if topic == "互联网新闻信息稿源单位名单索引":
            topic = "稿源单位索引"
        slogan_tag = "h2"
        slogan_text = f"{esc(topic)} · {SLOGAN}" if topic else SLOGAN
    return PAGE_TEMPLATE.format(
        head=frag_head(page, dp, bool(slot_numbers), rel),
        sprite=frag_star_sprite(), consent=frag_consent_bar(),
        brand=BRAND, slogan_tag=slogan_tag, slogan_text=slogan_text,
        search=search_box, intro=intro,
        ads_top=ads_top, nav=nav, card_count=len(page_cards), cards=cards_html,
        ads_bottom=ads_bottom, footer=frag_footer(rel), scroll_btns=frag_scroll_btns(),
        rel=rel, js_ver=JS_VER,
    )


# 【步骤 13】load_cards：卡片全量读入
def load_cards():
    header, rows = read_xlsx(CARDS)
    require_columns(header, REQUIRED_CARDS, CARDS)
    return rows


# 【步骤 14】read_xlsx：首 tab / 自动表头 / 列乱序容错
# ─────────────────────────────────────────────────────────────
# xlsx 读取（第一个 tab / 自动表头 / 列乱序 / 额外列安全）
# ─────────────────────────────────────────────────────────────
def read_xlsx(path):
    """读 xlsx 第一个 tab，自动识别表头行，返回 (header, rows)，rows 为 dict 列表。"""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        ws = wb.worksheets[0]
        it = ws.iter_rows(values_only=True)
        header = None
        rows = []
        for r in it:
            if not r or all(c is None for c in r):
                continue
            vals = ["" if v is None else v for v in r]
            # 自动识别表头行：含关键列名
            keys = [str(v).strip().lower() for v in vals if v != ""]
            if header is None:
                if any(k in ("卡片排序", "页面路径") for k in keys):
                    header = [str(v).strip() for v in vals]
                    continue
                continue
            if len(vals) < len(header):
                vals = vals + [""] * (len(header) - len(vals))
            rows.append({header[i]: vals[i] for i in range(len(header)) if header[i]})
    finally:
        wb.close()
    if header is None:
        sys.stderr.write(
            f"\n[致命] 未能在 {path} 中识别表头，构建已终止。\n"
            "  表头行须含「卡片排序」或「页面路径」。\n"
        )
        sys.exit(1)
    return header, rows


# 【步骤 12】load_pages：页面渲染=展示 过滤 → {页面路径: row}
def load_pages():
    """返回 {页面路径: row}；页面渲染 ≠ 展示 = 不生成该页。"""
    header, rows = read_xlsx(PAGES)
    require_columns(header, REQUIRED_PAGES, PAGES)
    pages = {}
    for r in rows:
        dp = str(r.get("页面路径") or "").strip()
        if dp and val(r, "页面渲染") == "展示":
            pages[dp] = r
    return pages


def main():
    print("=" * 50)
    print("zhengxie.info 拼装片段 - 网址导航样式 build_homeplus.py")
    pages = load_pages()
    cards = load_cards()
    print(f"卡片: {len(cards)} | 页面配置: {list(pages.keys())}")
    grouped = group_cards_by_page(cards)  # P2-R3：一次分组，替代每页全量扫描
    # 生成各页面（输出路径由 output_path 统一分派）
    for dp, page in pages.items():
        html = build_page(dp, page, grouped.get(dp, []))
        write(os.path.join(BASE, *output_path(dp).split("/")), html)
    print("=" * 50)
    print("生成完成。")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()