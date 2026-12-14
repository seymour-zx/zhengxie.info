# -*- coding: utf-8 -*-
"""从少数派 85167 / 85019 两篇正文提取站名，去重、过滤屏蔽词，产出结构化清单。
仅生成素材 JSON/CSV，不读写任何 xlsx。"""
import json, csv, os

OUT = os.path.dirname(os.path.abspath(__file__))

# 每篇按正文分组录入（保留原文写法）
S1 = {
 "AI": "AIGC导航|AI工具集|AI导航AI-DH|云导航AI导航|深度AI导航|飞猪ai导航|AMZ123 AI导航|2345 AI导航|AIHub|Futurepedia|优设AI导航|未来百科|AIAGC导航|AI工具箱|AI导航网|AI应用导航网站|AI网址导航|映技派|AIG123|AiToolHunt|AiNav|Hayo AI工具|GptDemo|EasyWithAI|翼图科技AI导航|AI导航猫|图钉AI导航|SaaS AI Tools|AI Depot|AI智式|AI大师|OpenAI666|工具达人AI导航|潮点AI导航|iForAI",
 "产品经理": "PMbaobao|PM265|PMNAV|云导航_产品经理导航|imspm超级产品经理|PM HOME|PMdaohang|产品经理视界|965互联网导航|产品和运营导航",
 "设计": "优设导航|搜图导航|Seeseed|设计狮|知末寰球导航|CND网址导航|界面设计导航|16设计师导航|设计导航|设计师导航|电商美工导航|千图网设计导航|包装设计师导航|D5室内设计导航|糖果创意导航|创造狮导航|灰大设计导航|搜图网|拜拜设计导航|68Design超级导航|设计网站导航|UI设计导航|Slidor PPT设计资源导航|图翼设计导航|大师兄设计导航|设计百宝箱",
 "运营新媒体": "考拉新媒体导航|广告人的网址导航|产品和运营导航|965互联网导航|新媒派|潮运营导航|自媒体家园|自媒体导航|深度新媒体导航|黑马自媒体导航|运营笔记导航|新榜新媒体导航|艾科自媒体导航|5号机场|莫凡电商运营导航|媒矿库自媒体导航|媒帮派导航|电商运营导航|EIMM运营导航|聚煊自媒体导航|易媒新媒体导航|运营喵导航|蜗牛派运营导航|互动酷运营导航|自媒体580|自媒体维基",
 "技术编程": "程序员宝盒|程序员盒子|程序员521|Web前端导航|前站导航|前端导航|程序员导航|渗透师导航|笨鸟编程导航|ZDZN开发者导航|站长导航|开发者导航|前端网址导航|小呆前端导航|IT大哥导航|程序员客栈导航",
 "法律": "OSLAW尽调|聚法导航|法律人的常用网站|云导航_法律人导航|法律时代导航|律师导航网|法老大 法律人的工具箱|法林导航|法总荟法律导航|法律导航网|法律网站导航",
 "财经": "雪球财经导航|凤凰网财经导航|AooGu股票财经导航|全球权威财经网站导航|UpSort财经导航|桥木云金融导航|123财经导航|理财顾问必备导航|汇经网|云掌财经导航|金融汇 金融网址导航",
 "电商跨境": "亚马逊卖家网址导航|234跨境导航|莫凡电商运营导航|M123跨境工具导航|DNY123东南亚跨境导航|出海365导航|AMZ580亚马逊导航|TKEVO跨境导航|小青蛙跨境导航|超享淘网|电商运营导航|TIK128海外运营导航|跨境盒子|淘宝客导航|电商导航 快导航网|卖家之家TikTok导航站|518大卖家网址导航|佰寻跨境|DIY10跨境卖家导航|跨境123导航|卖家导航123|电商目录amz亚马逊导航|DLZ123独立站导航|350卖家导航|AMZDH亚马逊导航",
 "学术": "大木虫学术导航|谷粉学术|学术网址导航|CNS学术导航|格桑花学术导航网|深度学术导航|学术导航 快导航网|爱学术导航|大木虫考研导航|科研网址导航|学术搜索",
 "综合其他": "360导航|Hao123|打假导航|大数据导航|番喜导航|学吧导航|沈工导航 工业自动化专业导航|简视频创作导航|阿酷导航|混剪侠 剪辑师导航|快导航网|外语导航|鸭先知导航|图欧学习资源导航|办公人导航|深度导航|天天导航|学习导航 快导航网|元宇宙导航 快导航网|龙轩导航|996导航|终极导航|驿站常用网址|笔点|碳导航|职场办公导航|Edui123|造价行业网址大全|英语网址导航|书法迷导航|Site114网站导航|师恩教育导航|磁力搜索神器|看国外网站大全|银行导航 银行家园网|奇心导航|苦心ios导航|全球海关网站|SBKKO导航|肥肥猫导航|呆呆蟹导航|COOL全能导航",
}
S2 = {
 "AI导航": "AIGC导航|AI工具集|AI导航AI-DH|AI云导航|深度AI导航|飞猪AI导航|AMZ123 AI导航|2345AI导航|AIHub|Futurepedia|AI网址导航|AI导航网|AIAGC导航|AI工具箱|AI应用导航网站",
 "AI对话": "ChatGPT官网|文心一言|文心一格|GPT4|Bard|Claude|Grok|免费ChatGPT|AI对话鸭|ChatAlls|字节豆包|百度AI伙伴|百川大模型|讯飞星火大模型|阿里通义|智谱清言|昆仑天工|360智脑|Poe|PI|Character.AI|Forefront|Jasper|小悟空",
 "AI写作": "小鱼AI写作|秘塔写作猫|火山写作|Notion AI|万彩AI|爱改写|DeepL Write|笔灵AI|copy.ai|有道写作|腾讯Effidit|星火内容运营大师|度加创作工具|创作王|Giiso智搜|讯飞智检|火龙果写作",
 "AI视频": "剪映|万兴喵影|腾讯智影|万兴播爆|一帧秒创|度加创作工具|即创|Runway|D-ID|快剪辑|Wonder Studio|Pika|Artflow|万彩微影|绘影字幕|Gencraft|Synthesys|Cutout.Pro|Colossyan|AVCLabs|Elai.io",
 "AI编程": "GitHub Copilot|cursor|Tabnine|v0.dev|MarsX|Fronty|Locofy|Deco|Imgcook|Quest AI|CodeGeeX|AskCodi|CodeArts Snap|iFlyCode|CodeFuse|Comate|通义灵码|ChatDev",
 "AI翻译": "百度翻译|DeepL翻译|象寄翻译|Google翻译|必应翻译|有道翻译|火山翻译|搜狗翻译|网易见外|阿里翻译|腾讯翻译君|腾讯交互翻译|讯飞智能翻译|爱词霸|金山快译|彩云小译",
 "图片背景移除": "一键抠图|remove.bg中文|清图|BgEraser|稿定抠图|PhotoRoom|PicWish|BGremover|Cutout.Pro抠图|Slazzer|Background Remover|顽兔抠图|GoProd|BgSub|Erase.bg|Removal.AI",
 "图片无损放大": "Img.Upscaler|Upscale.Media|Pixelhunter|Nero Image Upscaler|GoProd|Image Enlarger|Upscalepics|BigJPG",
}

# 文章原文给出的描述（去重后保留一条）
DESC = {
 "AIGC导航": "集国内外优秀AI人工智能工具的导航网站，收录文心一言、AI写作/图片/语音/视频/办公/营销等工具。",
 "AI工具集": "收录国内外数百个AI工具，涵盖写作、图像、视频、音频、编程、音乐、绘画、聊天及AI学习开发常用网站。",
 "PMbaobao": "人人都是产品经理网站旗下导航站，收录产品、运营、交互设计、行业资讯、数据分析、工具与国外优秀网站。",
 "PM265": "深受中国互联网产品经理喜爱的工具与网址导航站，收录产品经理常用网址、工具、资源与资料。",
 "云导航_产品经理导航": "产品经理常用导航站，收录产品资讯、社区、科技媒体、大佬博客、原型、需求管理、可视化、设计灵感等网址。",
 "搜图导航": "精选国内外设计行业网站，按高清图库、灵感创意、素材、教程、工具、字体、图标等十几类整理。",
 "设计狮": "设计网址导航，支持网址自定义，收集设计师常用的素材、软件、工具、高清图库与教程。",
 "考拉新媒体导航": "收录100+新媒体必备工具与200+干货，涵盖公众号排版、无版权图库、裂变增长、抖音数据分析等。",
 "广告人的网址导航": "聚合今日热榜、大数据分析、PPT模板、设计导航、营销策略大全的网址导航。",
 "程序员盒子": "面向初学者的编程工具资源社区，提供在线工具、技术博文、开发API接口与学习资料。",
 "Web前端导航": "腾讯Web前端团队 Alloy Team 的前端导航资源。",
 "OSLAW尽调": "案牍AutoDocs团队运营的法律开源社区（Open Source Law），提供法律开源平台与自动化工具。",
 "云导航_法律人导航": "法律人常用网址导航，收录法律法规、案例、文书、合同范本、知识产权、主体信息、政府机构等。",
 "法律人的常用网站": "幂律旗下汇集法律人常用网址的导航站。",
 "雪球财经导航": "雪球推出的财经网址导航，覆盖证券资讯、报刊杂志、新媒体、投资社区、宏观与行业数据工具。",
 "凤凰网财经导航": "凤凰网收集的财经网址导航。",
 "全球权威财经网站导航": "面向专业交易者的国内外财经网站导航，覆盖股票、证券、基金、理财、外汇、期货、信用卡等。",
 "亚马逊卖家网址导航": "AMZ123 亚马逊导航，服务中国跨境电商从业者的综合平台，提供跨境资讯、干货、工具、数据与服务。",
 "莫凡电商运营导航": "收录运营常用工具与优质资源，集网址、云导航、资源、资讯、热榜、问答于一体的电商运营导航。",
 "大木虫学术导航": "涵盖Google学术入口、文献下载入口、科研工具、专利标准、基金申请、期刊信息的科研导航。",
 "爱学术导航": "面向科研人员的科研与学术资源导航平台，提供科研网站导航与网址库。",
 "番喜导航": "高效便捷办公导航，收藏网址、链接直达、即用即走。",
 "打假导航": "面向打假人、执法者、进货人与消费者的查询导航，直通官方数据库核验商标、证书、编号、认证信息。",
 "沈工导航 工业自动化专业导航": "面向工业自动化、电气、工业互联网、智能工厂、数字工厂从业者的技术产品与服务导航。",
 "办公人导航": "分享优质网站与软件资源的办公生活导航，帮助节省时间、提高效率。",
}

# 永久屏蔽词（项目规则）：命中即剔除
BLOCK = ["代办", "代开", "加急", "包过", "贷款中介", "协助贷款", "下载器", "磁力搜索"]

def norm(s):
    return s.strip().replace("\u3000", " ")

# 汇总：key=站名原文；记录来源篇、行业分类（可能多个）、是否有原文描述
inv = {}
def add(src, cat, names):
    for n in names.split("|"):
        n = norm(n)
        if not n:
            continue
        if n not in inv:
            inv[n] = {"name": n, "cats": [], "src": [], "desc": DESC.get(n, "")}
        if cat not in inv[n]["cats"]:
            inv[n]["cats"].append(cat)
        if src not in inv[n]["src"]:
            inv[n]["src"].append(src)

for c, names in S1.items():
    add("85167", c, names)
for c, names in S2.items():
    add("85019", c, names)

records = []
blocked = []
for k, v in inv.items():
    hit = [w for w in BLOCK if w in k]
    v["blocked_by"] = hit
    if hit:
        blocked.append(v)
    else:
        records.append(v)

# 统一分类名称：映射到 nav.xlsx 可用的行业类；第二篇 AI 工具并入 AI 大类
CAT_MAP = {
 "AI":"AI", "AI导航":"AI", "AI对话":"AI工具", "AI写作":"AI工具", "AI视频":"AI工具",
 "AI编程":"AI工具", "AI翻译":"AI工具", "图片背景移除":"AI工具", "图片无损放大":"AI工具",
 "产品经理":"产品经理", "设计":"设计", "运营新媒体":"运营新媒体", "技术编程":"技术编程",
 "法律":"法律", "财经":"财经", "电商跨境":"电商跨境", "学术":"学术", "综合其他":"综合导航",
}
def primary_cat(v):
    # 优先取非"综合其他"的具体行业；AI 相关若同时命中，取 AI 大类
    cats = v["cats"]
    if "AI" in cats or any(c.startswith("AI") or c.startswith("图片") for c in cats):
        return "AI"
    for c in cats:
        if c in CAT_MAP and CAT_MAP[c] != "综合导航":
            return CAT_MAP[c]
    return "综合导航"

for i, v in enumerate(records, 1):
    v["id"] = i
    v["cat"] = primary_cat(v)
    v["tags"] = ["导航", v["cat"]] + ([v["src"][0]] if len(v["src"]) == 1 else ["85167", "85019"])

json.dump(records, open(os.path.join(OUT, "inventory.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
json.dump(blocked, open(os.path.join(OUT, "blocked.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

with open(os.path.join(OUT, "inventory.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "name", "cat", "tags", "src", "desc"])
    for v in records:
        w.writerow([v["id"], v["name"], v["cat"], "/".join(v["tags"]), "+".join(v["src"]), v["desc"]])

from collections import Counter
print("原始录入(去篇内重复前)：S1=%d S2=%d" % (
    sum(len(x.split("|")) for x in S1.values()), sum(len(x.split("|")) for x in S2.values())))
print("去重后(剔除屏蔽前)：", len(inv))
print("屏蔽剔除：", len(blocked), [b["name"] for b in blocked])
print("最终建卡：", len(records))
print("分类分布：", dict(Counter(v["cat"] for v in records)))
print("跨篇重复：", sum(1 for v in records if len(v["src"]) == 2))
print("有原文描述：", sum(1 for v in records if v["desc"]))
