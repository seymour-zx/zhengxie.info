# -*- coding: utf-8 -*-
"""
merge_cards.py —— 合并脚本【同目录】下所有 *.xlsx 为一张表

做且仅做一件事：
    读 <脚本所在目录> 下所有 *.xlsx
    合并到 <脚本所在目录>/../cards.unified.xlsx

表头定位（本次改造）：
    逐行扫描，找到含「行类排序」的那一行作为标题行；
    标题行以上的行全部忽略，从标题行的下一行开始读数据。
    各文件的「行类排序」列位置不一（有的第 1 列、有的第 2 列），
    故默认整行查找；若确实只认第一列，用 --header-col 1。

不关心 homeplus、不推导 dir_path、不区分频道。
用法：
    python merge_cards.py
    python merge_cards.py --src <源目录> --out <输出文件>
    python merge_cards.py --header-col 1        # 严格只在第一列找「行类排序」
"""
import argparse
import glob
import os
import sys

try:
    from openpyxl import Workbook, load_workbook
except ImportError:
    sys.stderr.write("缺少依赖 openpyxl，请先安装：pip install openpyxl\n")
    sys.exit(1)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SRC = SCRIPT_DIR
DEFAULT_OUT = os.path.join(SCRIPT_DIR, "..", "cards.unified.xlsx")
HEADER_MARKER = "行类排序"


def find_header(it, marker=HEADER_MARKER, header_col=0):
    """逐行扫描找表头：返回 (表头行, 被忽略行数)；找不到返回 (None, 扫描行数)。"""
    skipped = 0
    for row in it:
        cells = list(row)
        if header_col > 0:
            cell = cells[header_col - 1] if len(cells) >= header_col else None
            hit = cell is not None and marker in str(cell)
        else:
            hit = any(c is not None and marker in str(c) for c in cells)
        if hit:
            return cells, skipped
        skipped += 1
    return None, skipped


def main():
    ap = argparse.ArgumentParser(description="合并同目录下所有 xlsx 为 cards.unified.xlsx")
    ap.add_argument("--src", default=DEFAULT_SRC, help="源目录（*.xlsx 所在，默认脚本同目录）")
    ap.add_argument("--out", default=DEFAULT_OUT, help="输出合并文件（默认上一级 cards.unified.xlsx）")
    ap.add_argument("--marker", default=HEADER_MARKER, help="表头标记文字（默认：行类排序）")
    ap.add_argument("--header-col", type=int, default=0,
                    help="只在第 N 列找标记（1 起）；默认 0 = 整行查找")
    args = ap.parse_args()

    if not os.path.isdir(args.src):
        sys.stderr.write("源目录不存在: %s\n" % args.src)
        sys.exit(1)

    src_files = sorted(glob.glob(os.path.join(args.src, "*.xlsx")))
    # 排除输出文件自身，以及 Excel 打开文件时产生的 ~$ 锁文件
    src_files = [
        f for f in src_files
        if os.path.abspath(f) != os.path.abspath(args.out)
        and not os.path.basename(f).startswith("~$")
    ]
    if not src_files:
        sys.stderr.write("源目录 %s 下未找到 *.xlsx\n" % args.src)
        sys.exit(1)

    canonical_header = None
    all_rows = []
    skipped_files = []

    for f in src_files:
        wb = load_workbook(f, read_only=True, data_only=True)
        ws = wb.worksheets[0]  # 只取第一个 tab
        it = ws.iter_rows(values_only=True)
        header, skipped = find_header(it, args.marker, args.header_col)
        if header is None:
            wb.close()
            skipped_files.append(os.path.basename(f))
            print("  跳过 %-22s 未找到表头「%s」（扫描 %d 行）"
                  % (os.path.basename(f), args.marker, skipped))
            continue

        col_idx = {name: i for i, name in enumerate(header)}
        if canonical_header is None:
            canonical_header = list(header)

        n_rows = 0
        for r in it:  # 同一个迭代器：已推进到表头之后，从下一行起读数据
            r = list(r)
            row_dict = {name: (r[i] if i < len(r) else None) for name, i in col_idx.items()}
            all_rows.append([row_dict.get(name) for name in canonical_header])
            n_rows += 1
        wb.close()
        print("  读 %-22s 忽略上方 %d 行, 数据 %d 行"
              % (os.path.basename(f), skipped, n_rows))

    if canonical_header is None:
        sys.stderr.write("所有文件均未找到表头「%s」，未生成输出\n" % args.marker)
        sys.exit(1)

    wb_out = Workbook()
    ws_out = wb_out.active
    ws_out.title = "Sheet"
    ws_out.append(canonical_header)
    for row in all_rows:
        if len(row) < len(canonical_header):
            row = row + [None] * (len(canonical_header) - len(row))
        elif len(row) > len(canonical_header):
            row = row[:len(canonical_header)]
        ws_out.append(row)
    wb_out.save(args.out)

    print("合并完成 -> %s" % args.out)
    print("  共 %d 个源文件(跳过 %d), %d 行, %d 列"
          % (len(src_files), len(skipped_files), len(all_rows), len(canonical_header)))


if __name__ == "__main__":
    main()
