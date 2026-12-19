# -*- coding: utf-8 -*-
"""
run_all.py —— 按顺序运行构建三步（一步失败即停，后续步骤不执行）

顺序与数据流：
    1. cards-pages/merge_cards.py  合并同目录 xlsx → cards.unified.xlsx
    2. build_homeplus.py           读 cards.unified.xlsx + pages.unified.xlsx → 生成全部导航产品页
    3. build_hub_topics.py         读 pages.unified.xlsx 的 hub_* → 生成 topics/index.html
                                   （复用 build_homeplus 的模块，故 cwd 设为同目录）

用法：
    python run_all.py
    python run_all.py --dry-run      # 只打印将执行的命令，不实际运行
"""
import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = [
    ("1/3 合并卡片", os.path.join(HERE, "cards-pages", "merge_cards.py")),
    ("2/3 生成页面", os.path.join(HERE, "build_homeplus.py")),
    ("3/3 生成专题 hub", os.path.join(HERE, "build_hub_topics.py")),
]


def main():
    ap = argparse.ArgumentParser(description="按顺序运行 merge → build → hub")
    ap.add_argument("--dry-run", action="store_true", help="只打印命令，不实际执行")
    args = ap.parse_args()

    env = os.environ.copy()
    env.setdefault("PYTHONIOENCODING", "utf-8")  # Windows 下中文输出不乱码

    for label, script in STEPS:
        cmd = [sys.executable, script]
        print("\n===== %s : %s =====" % (label, os.path.basename(script)), flush=True)
        print("  cwd: %s" % os.path.dirname(script), flush=True)
        print("  cmd: %s" % " ".join('"%s"' % c for c in cmd), flush=True)
        if args.dry_run:
            continue
        if not os.path.isfile(script):
            print("找不到脚本: %s" % script, file=sys.stderr)
            return 2
        try:
            rc = subprocess.run(cmd, cwd=os.path.dirname(script), env=env).returncode
        except KeyboardInterrupt:
            print("\n已中断（Ctrl+C）", file=sys.stderr)
            return 130
        if rc != 0:
            print("失败：%s 退出码 %d，后续步骤不再执行" % (os.path.basename(script), rc),
                  file=sys.stderr)
            return rc
        print("===== %s 完成 =====" % label, flush=True)

    if args.dry_run:
        print("\n[dry-run] 以上命令未实际执行")
    else:
        print("\n全部完成")
    return 0


if __name__ == "__main__":
    sys.exit(main())
