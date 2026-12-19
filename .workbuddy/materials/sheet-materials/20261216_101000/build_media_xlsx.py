# -*- coding: utf-8 -*-
"""生成 media.xlsx（媒体机构索引），基于 bank.xlsx 模板。2026-12-16"""
import openpyxl

SRC = r"D:/Universal Space/zhengxie.info/.build/build_homeplus/cards-pages/media.xlsx"
PAGE = "topics/media"
ATTR = "背书传权"
LAYOUT = "1"

# (分类, 卡片标题, 描述, 标签, 官网URL)
CATS = [
    ("报纸", [
        ("人民日报", "中国共产党中央委员会机关报，人民网为其主办新闻网站", "报纸,机关报", "https://www.people.com.cn/"),
        ("光明日报", "中共中央主办的知识性报纸，光明网为其主办新闻网站", "报纸,中央媒体", "https://www.gmw.cn/"),
        ("经济日报", "中共中央主办的经济类报纸，中国经济网为其主办新闻网站", "报纸,经济", "https://www.ce.cn/"),
        ("科技日报", "中国科技领域权威报纸，中国科技网为其官方网站", "报纸,科技", "https://www.stdaily.com/"),
        ("中国青年报", "共青团中央主办报纸，中青在线为其官方网站", "报纸,青年", "https://www.cyol.com/"),
        ("法治日报", "中国法治领域权威报纸，法制网为其官方网站", "报纸,法治", "https://www.legaldaily.com.cn/"),
        ("中国日报", "中国国家英文日报，China Daily 为其官方网站", "报纸,英文", "https://www.chinadaily.com.cn/"),
        ("农民日报", "中国农业领域权威报纸，中国农网为其官方网站", "报纸,农业", "https://www.farmer.com.cn/"),
        ("人民政协报", "全国政协机关报，人民政协网为其官方网站", "报纸,政协", "https://www.rmzxb.com.cn/"),
    ]),
    ("电视台", [
        ("中央电视台", "中国国家电视台，央视网为其官方网站", "电视台,国家级", "https://www.cctv.com/"),
        ("中国网络电视台", "央视网旗下网络电视平台", "电视台,网络电视", "https://www.cntv.cn/"),
        ("中国教育电视台", "教育部主管的专业电视台", "电视台,教育", "https://www.centv.cn/"),
        ("湖南卫视", "湖南广播电视台旗下卫星频道，芒果TV 为官方网络平台", "电视台,省级卫视", "https://www.mgtv.com/"),
        ("中国国际电视台", "中央广播电视总台旗下国际传播机构 CGTN", "电视台,国际", "https://www.cgtn.com/"),
    ]),
    ("广播电台", [
        ("中央广播电视总台", "央广网为其旗下中央重点新闻网站", "广播电台,国家级", "https://www.cnr.cn/"),
        ("国际在线", "中央广播电视总台旗下多语种网络平台", "广播电台,国际", "https://www.cri.cn/"),
        ("云听", "中央广播电视总台旗下音频客户端平台", "广播电台,音频", "https://www.radio.cn/"),
    ]),
    ("通讯社", [
        ("新华通讯社", "中国国家通讯社，新华网为其主办新闻网站", "通讯社,国家级", "https://www.news.cn/"),
        ("中国新闻社", "中国主要对外通讯社，中国新闻网为其官方网站", "通讯社,对外", "https://www.chinanews.com.cn/"),
        ("中国侨网", "中国新闻社主办的涉侨新闻网站", "通讯社,涉侨", "https://www.chinaqw.com/"),
    ]),
    ("新闻网站", [
        ("人民网", "人民日报社主办的新闻网站", "新闻网站,中央重点", "https://www.people.com.cn/"),
        ("新华网", "新华通讯社主办的新闻网站", "新闻网站,中央重点", "https://www.xinhuanet.com/"),
        ("中国网", "国务院新闻办公室领导的新闻网站", "新闻网站,中央重点", "https://www.china.com.cn/"),
        ("光明网", "光明日报社主办的新闻网站", "新闻网站,中央重点", "https://www.gmw.cn/"),
        ("中国军网", "解放军报社主办的军事新闻网站", "新闻网站,军事", "https://www.81.cn/"),
        ("中青在线", "中国青年报社主办的新闻网站", "新闻网站,青年", "https://www.cyol.com/"),
        ("参考消息网", "新华通讯社主办的参考消息报官方网站", "新闻网站,参考", "https://www.cankaoxiaoxi.com/"),
        ("环球时报", "人民日报社主管、环球时报社主办的英文新闻网站 Global Times", "新闻网站,国际", "https://www.globaltimes.cn/"),
        ("中国台湾网", "国务院台湾事务办公室主管的新闻网站", "新闻网站,涉台", "https://www.taiwan.cn/"),
    ]),
    ("期刊杂志", [
        ("求是", "中共中央机关刊，求是网为其官方网站", "期刊杂志,理论", "https://www.qstheory.cn/"),
        ("读者", "读者杂志社主办的综合文摘类月刊", "期刊杂志,文摘", "https://www.duzhe.com/"),
        ("财经", "《财经》杂志，财经网为其官方网站", "期刊杂志,财经", "https://www.caijing.com.cn/"),
        ("中国国家地理", "科普地理杂志，中国国家地理网为其官方网站", "期刊杂志,地理", "https://www.dili360.com/"),
        ("三联生活周刊", "生活·读书·新知三联书店主办的综合性周刊", "期刊杂志,综合", "https://www.lifeweek.com.cn/"),
        ("半月谈", "新华通讯社主办的时政期刊，半月谈网为其官方网站", "期刊杂志,时政", "https://www.banyuetan.org/"),
    ]),
]

wb = openpyxl.load_workbook(SRC)
ws = wb.worksheets[0]
# 清空模板数据行（保留表头）
if ws.max_row > 1:
    ws.delete_rows(2, ws.max_row - 1)

row_no = 2
card_seq = 1
for cat, cards in CATS:
    for title, desc, tags, url in cards:
        ws.cell(row_no, 2, row_no)         # 行类排序
        ws.cell(row_no, 3, "展示")          # 卡片渲染
        ws.cell(row_no, 4, card_seq)       # 卡片排序
        ws.cell(row_no, 5, PAGE)           # 页面路径
        ws.cell(row_no, 6, cat)            # 分类名称
        ws.cell(row_no, 7, LAYOUT)         # 卡片版式
        ws.cell(row_no, 8, ATTR)           # 跳转属性
        ws.cell(row_no, 9, title)          # 卡片标题
        ws.cell(row_no, 10, desc)          # 卡片描述
        ws.cell(row_no, 11, "")            # 卡片媒体（空→首字占位）
        ws.cell(row_no, 12, tags)          # 卡片标签
        ws.cell(row_no, 14, "官网首页")     # 链符01
        ws.cell(row_no, 15, url)           # 链接01
        row_no += 1
        card_seq += 1

# 配置 sheet：追加 6 个新分类到 E 列字典
cfg = wb.worksheets[1]
existing = {str(cfg.cell(r, 5).value).strip() for r in range(1, cfg.max_row + 1) if cfg.cell(r, 5).value}
next_row = cfg.max_row + 1
for cat, _ in CATS:
    if cat not in existing:
        cfg.cell(next_row, 5, cat)
        next_row += 1

wb.save(SRC)
print("写入完成：%d 张卡片，%d 分类" % (card_seq - 1, len(CATS)))
