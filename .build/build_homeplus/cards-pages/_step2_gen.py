# -*- coding: utf-8 -*-
"""
_step2_gen.py —— 第②步数据生成（一次性脚本）
  1) female-star.xlsx -> star.xlsx：38 行页面路径改 topics/star；保留 5 张毕业卡补 #q 链接
  2) star.xlsx 追加 89 张 snh48 现役成员卡（统一中性口径 + 团体·SNH48 标签 + #q 链接）
  3) snh48.xlsx 追加「毕业成员」分类 5 张卡（原 star 5 位毕业生）
用法：
  python _step2_gen.py            # dry-run，仅打印统计与样本
  python _step2_gen.py --commit   # 真正写入
"""
import sys, os, copy
from urllib.parse import quote
from openpyxl import load_workbook, Workbook

HERE = os.path.dirname(os.path.abspath(__file__))
COMMIT = "--commit" in sys.argv

FS = os.path.join(HERE, "female-star.xlsx")
STAR = os.path.join(HERE, "star.xlsx")
SN = os.path.join(HERE, "snh48.xlsx")

GRADS = ["鞠婧祎", "李艺彤", "莫寒", "戴萌", "吴哲晗"]
SITE = "https://zhengxie.info/topics/snh48/#q="

def rows_of(path):
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = list(next(it))
    rows = [list(r) for r in it]
    wb.close()
    return hdr, rows

def qurl(name):
    return SITE + quote(name, safe="")

def blank_like(hdr, template):
    r = [None] * len(hdr)
    # 沿用模板的展示型默认字段
    defaults = {"备注": None, "行类排序": None, "卡片版式": None, "卡片媒体": None, "跳转属性": None}
    for k, v in defaults.items():
        if k in hdr: r[hdr.index(k)] = v
    r[hdr.index("卡片渲染")] = "展示"
    r[hdr.index("页面路径")] = "topics/star"
    return r

def setv(hdr, r, **kw):
    for k, v in kw.items():
        if k in hdr: r[hdr.index(k)] = v
        else: raise KeyError("列不存在: " + k)

def main():
    fh, fr = rows_of(FS)
    nh, nr = rows_of(SN)
    assert fh == nh, "female-star 与 snh48 表头不一致"

    # ---------- 1) star.xlsx：38 行路径改写 + 5 毕业卡补 #q 链接 ----------
    star_rows = []
    grad_src = {}
    for r in fr:
        rr = copy.copy(r)
        if r[fh.index("页面路径")] == "topics/female-star":
            rr[fh.index("页面路径")] = "topics/star"
        title = r[fh.index("卡片标题")]
        if title in GRADS:
            grad_src[title] = rr
            # 追加 #q 内部专题链接到第一个空的链接槽
            for i in range(1, 11):
                if rr[fh.index("链符%02d" % i)] in (None, ""):
                    setv(fh, rr, **{"链符%02d" % i: "SNH48 成员页",
                                    "链接%02d" % i: qurl(title)})
                    break
            else:
                raise RuntimeError("链接槽已满: " + title)
        star_rows.append(rr)
    missing = set(GRADS) - set(grad_src)
    assert not missing, "star 中未找到毕业卡: %s" % missing

    # ---------- 2) star.xlsx：追加 snh48 现役成员卡 ----------
    existing_titles = {r[fh.index("卡片标题")] for r in star_rows}
    active = []
    for r in nr:
        t = r[nh.index("卡片标题")]
        if not t or "更多" in str(t) or "索引" in str(t):
            continue  # 排除入口卡
        if t in existing_titles:
            continue
        active.append(r)
    max_seq = max(int(r[fh.index("卡片排序")]) for r in star_rows if str(r[fh.index("卡片排序")]).isdigit())
    new_seq = max_seq
    added = []
    for r in active:
        t = r[nh.index("卡片标题")]
        new_seq += 1
        desc = r[nh.index("卡片描述")] or ""
        # 统一中性口径：去掉「女子偶像组合」「（上海）」等性别/地域限定词
        desc = "SNH48 成员，官方资料页见链接。"
        rr = blank_like(fh, r)
        setv(fh, rr,
             卡片排序=new_seq, 卡片编号=new_seq,
             分类名称="偶像团体", 卡片标题=t, 卡片描述=desc,
             卡片标签="团体·SNH48",
             链符01="SNH48 成员页", 链接01=qurl(t),
             链符02="百度百科", 链接02="https://baike.baidu.com/item/" + quote(t, safe=""))
        star_rows.append(rr)
        added.append((new_seq, t, rr[fh.index("卡片标签")], rr[fh.index("链接01")]))

    # ---------- 3) snh48.xlsx：追加「毕业成员」分类 5 张卡 ----------
    sn_rows = [copy.copy(r) for r in nr]
    sn_max = max(int(r[nh.index("卡片排序")]) for r in sn_rows if str(r[nh.index("卡片排序")]).isdigit())
    # 找到 snh48 链接列格式作模板
    grad_added = []
    for i, name in enumerate(GRADS):
        seq = sn_max + 1 + i
        src = grad_src[name]
        rr = blank_like(nh, src)
        setv(nh, rr,
             页面路径="topics/snh48",  # 修复：毕业卡属 snh48 专题，非 star
             卡片排序=seq, 卡片编号=seq,
             分类名称="毕业成员", 卡片标题=name,
             卡片描述="SNH48 前成员（已毕业），官方资料页见链接。",
             卡片标签="SNH48,状态·已毕业",
             链符01=src[fh.index("链符01")], 链接01=src[fh.index("链接01")],
             链符02=src[fh.index("链符02")], 链接02=src[fh.index("链接02")],
             链符03="明星索引", 链接03="https://zhengxie.info/topics/star/")
        sn_rows.append(rr)
        grad_added.append((seq, name, rr[nh.index("分类名称")], rr[nh.index("卡片标签")]))

    # ---------- 打印 dry-run 统计 ----------
    print("=== DRY RUN ===" if not COMMIT else "=== COMMIT ===")
    print("star.xlsx: 原 %d 行 -> %d 行 (新增 %d)" % (len(fr), len(star_rows), len(added)))
    print("  分类分布:")
    from collections import Counter
    print("  ", dict(Counter(r[fh.index("分类名称")] for r in star_rows if r[fh.index("卡片标题")])))
    print("  页面路径取值:", set(r[fh.index("页面路径")] for r in star_rows))
    print("  毕业卡 #q 链接:")
    for r in star_rows:
        if r[fh.index("卡片标题")] in GRADS:
            links = [(r[fh.index("链符%02d" % i)], r[fh.index("链接%02d" % i)])
                     for i in range(1, 11) if r[fh.index("链接%02d" % i)]]
            print("   ", r[fh.index("卡片标题")], links)
    print("  新增卡前3:", added[:3])
    print("  新增卡后1:", added[-1:])
    print("snh48.xlsx: 原 %d 行 -> %d 行 (新增 %d)" % (len(nr), len(sn_rows), len(grad_added)))
    print("  毕业卡:", grad_added)
    print("  分类分布:", dict(Counter(r[nh.index("分类名称")] for r in sn_rows if r[nh.index("卡片标题")])))

    # 断言
    assert len(star_rows) == len(fr) + len(active)
    assert len(sn_rows) == len(nr) + len(GRADS)
    assert all(r[fh.index("页面路径")] == "topics/star" for r in star_rows)
    assert len({r[fh.index("卡片标题")] for r in star_rows}) == len([r for r in star_rows if r[fh.index("卡片标题")]])
    print("断言: 全部 PASS")

    if COMMIT:
        def save(hdr, rows, path):
            wb = Workbook(); ws = wb.active; ws.title = "Sheet"
            ws.append(hdr)
            for row in rows:
                ws.append([c if c is not None else None for c in row])
            wb.save(path)
        save(fh, star_rows, STAR)
        save(nh, sn_rows, SN)
        print("已写入:", STAR, SN)
    else:
        print("（dry-run，未写文件。加 --commit 真正写入）")

if __name__ == "__main__":
    main()
