# -*- coding: utf-8 -*-
"""
build_ranking_cards.py —— 生成高校专题「大学排名榜单」入口卡源表
================================================================
输出：cards-pages/ranking.xlsx（页面路径 topics/university，卡片排序 2909+）

设计口径（造物主 2026-12-07 确认）：
- 一榜一卡，只索引官方发布入口，不搬运具体名次（名次逐年变动、涉授权）。
- 每张卡描述写清发布方、侧重、更新频率，并注明「名次以发布方官网最新年度为准」。
- 分类名称分三档：国际榜 / 国内榜 / 学科榜；排序接在现有 2908 张高校卡之后，
  使新分类按钮追加在分类滑道末尾，不扰动现有 8 个分类的顺序。
- 官方入口 URL 已逐条核实（2026-12-07）；QS / U.S.News / 软科因反爬返回 403/000，
  已用官方 sitemap 与官网排名页交叉验证路径真实存在。
"""
import os
import sys
from openpyxl import Workbook, load_workbook

BASE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(BASE, "cards-pages", "university.xlsx")
OUT = os.path.join(BASE, "cards-pages", "ranking.xlsx")
START_SORT = 2909

# (分类, 标题, 描述, 标签, 链接名, URL)
CARDS = [
    ("国际榜", "QS 世界大学排名",
     "英国 QS 公司发布，学术声誉与雇主声誉合计约占 45%，侧重国际化与就业竞争力，每年更新。名次以发布方官网最新年度为准。",
     "QS,声誉导向,就业导向", "官方榜单", "https://www.topuniversities.com/world-university-rankings"),
    ("国际榜", "QS 世界大学学科排名",
     "英国 QS 公司按学科发布的全球大学排名，覆盖人文社科、理工、医学等领域，适合按专业方向对比院校。名次以发布方官网最新年度为准。",
     "QS,学科排名,按专业", "官方榜单", "https://www.topuniversities.com/subject-rankings"),
    ("国际榜", "THE 世界大学排名",
     "英国《泰晤士高等教育》发布，教学、研究、论文引用权重各约占 30%，结构均衡，常用于综合对比。名次以发布方官网最新年度为准。",
     "THE,教学研究均衡,综合对比", "官方榜单", "https://www.timeshighereducation.com/world-university-rankings"),
    ("国际榜", "THE 世界大学学科排名",
     "英国《泰晤士高等教育》按学科发布的全球排名，覆盖 11 个学科领域，适合按专业方向对比院校。名次以发布方官网最新年度为准。",
     "THE,学科排名,按专业", "官方榜单", "https://www.timeshighereducation.com/world-university-rankings/by-subject"),
    ("国际榜", "U.S.News 全球大学排名",
     "美国《美国新闻与世界报道》发布，以研究声誉与论文影响力为核心，对美国院校的评价颗粒度最细。名次以发布方官网最新年度为准。",
     "U.S.News,科研导向,美国视角", "官方榜单", "https://www.usnews.com/education/best-global-universities/rankings"),
    ("国际榜", "软科世界大学学术排名 ARWU",
     "上海软科发布，以诺奖与菲尔兹奖得主、顶刊论文、高被引学者等客观数据评价，四大榜中唯一不做声誉调查。名次以发布方官网最新年度为准。",
     "ARWU,学术硬数据,科研导向", "官方榜单", "https://www.shanghairanking.cn/rankings/arwu/2026"),

    ("国内榜", "软科中国大学排名",
     "上海软科发布，采用数百项客观指标评价体系，国内认可度高，常用于高考志愿与考研择校参考。名次以发布方官网最新年度为准。",
     "软科,客观数据,高考择校", "官方榜单", "https://www.shanghairanking.cn/rankings/bcur/2026"),
    ("国内榜", "校友会中国大学排名",
     "艾瑞深校友会网发布，2003 年首发，12 个一级指标逾 900 项，侧重综合声望与办学底蕴。名次以发布方官网最新年度为准。",
     "校友会,综合声望,办学底蕴", "官方榜单", "http://cuaa.net/"),
    ("国内榜", "武书连中国大学排名",
     "武书连团队发布，1993 年首发，以人才培养与科研产出的总量为核心，综合性强校较占优。名次以发布方官网最新年度为准。",
     "武书连,规模总量,综合实力", "官方榜单", "https://www.wurank.net/"),
    ("国内榜", "金平果中国大学排名",
     "中国科教评价网（邱均平团队）发布，连续 23 年推出，学科与专业细分榜单较全。名次以发布方官网最新年度为准。",
     "金平果,学科细分,专业排名", "官方榜单", "http://www.nseac.com/"),
    ("国内榜", "教育部学科评估",
     "教育部学位与研究生教育发展中心组织的官方学科评估，不分名次只分档（A+ 至 C 类），约四至五年一轮。结果以发布方官网最新公布为准。",
     "教育部,官方评估,学科分档", "官方入口", "https://www.cdgdc.edu.cn/cde"),

    ("学科榜", "软科中国最好学科排名",
     "上海软科发布，覆盖 100 个一级学科及 5 个专业学位类别，以客观数据反映学科点实力。名次以发布方官网最新年度为准。",
     "软科,学科排名,按学科", "官方榜单", "https://www.shanghairanking.cn/rankings/bcsr/2026"),
    ("学科榜", "软科中国大学专业排名",
     "上海软科发布，覆盖 92 个专业类 800 多个本科专业，是目前规模最大的中国大学本科专业排名。名次以发布方官网最新年度为准。",
     "软科,专业排名,本科专业", "官方榜单", "https://www.shanghairanking.cn/rankings/bcmr/2026"),
    ("学科榜", "软科世界一流学科排名",
     "上海软科发布，覆盖理、工、生命科学、医学、社会科学五大领域 57 个学科，采用国际可比客观指标。名次以发布方官网最新年度为准。",
     "软科,世界学科,国际可比", "官方榜单", "https://www.shanghairanking.cn/rankings/gras/2026"),
    ("学科榜", "ESI 基本科学指标",
     "科睿唯安基于 Web of Science 引文数据建立的科研评价工具，按 22 个学科发布机构影响力排名，常用作学科前 1% 参考。数据以发布方官网最新为准。",
     "ESI,引文数据,学科前1%", "官方入口", "https://esi.clarivate.com/"),
]


def main():
    src_wb = load_workbook(TPL, read_only=True, data_only=True)
    header = list(next(src_wb.worksheets[0].iter_rows(values_only=True)))
    src_wb.close()
    idx = {name: i for i, name in enumerate(header)}

    wb = Workbook()
    ws = wb.active
    ws.title = "Sheet"
    ws.append(header)

    for n, (cat, title, desc, tags, lname, url) in enumerate(CARDS, start=START_SORT):
        row = [None] * len(header)

        def put(key, value):
            if key in idx:
                row[idx[key]] = value

        put("备注", "官方发布入口索引；具体名次以发布方官网最新年度为准。")
        put("卡片渲染", "展示")
        put("卡片排序", n)
        put("页面路径", "topics/university")
        put("分类名称", cat)
        put("卡片版式", 1)
        put("卡片标题", title)
        put("卡片描述", desc)
        put("卡片标签", tags)
        put("链符01", lname)
        put("链接01", url)
        ws.append(row)

    wb.save(OUT)
    print("生成 %s：%d 张卡，排序 %d–%d" % (OUT, len(CARDS), START_SORT, START_SORT + len(CARDS) - 1))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
