# -*- coding: utf-8 -*-
"""
img2webp.py —— 图片批量转 WebP 小工具（依赖 Pillow）

用法：
    python img2webp.py                      # 转换脚本所在目录（及子目录）下的图片
    python img2webp.py <目录或文件>          # 转换指定目录/文件
    python img2webp.py <路径> -q 85          # 指定质量（默认 80）
    python img2webp.py <路径> --out-dir DIR  # 输出到另一个目录（默认同名同目录）
    python img2webp.py <路径> --delete       # 转换成功后删除原图（默认保留）
    python img2webp.py <路径> --force        # 覆盖已存在的 .webp（默认跳过）
    python img2webp.py <路径> --no-recursive # 不递归子目录
    python img2webp.py <路径> --dry-run      # 只列出将要转换的文件，不写出

说明：
    - 支持 PNG / JPG / JPEG / BMP / TIFF / GIF（GIF 只取第一帧，WebP 动画需另用工具）
    - PNG 透明通道会保留；CMYK 自动转 RGB
    - 输出文件名与源文件同名，仅扩展名改为 .webp
    - 已存在的 .webp 默认跳过，避免误覆盖
"""
import argparse
import os
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit("缺少 Pillow，请先安装：python -m pip install Pillow")

EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".gif"}
HERE = os.path.dirname(os.path.abspath(__file__))


def collect(path, recursive):
    """返回待转换的图片绝对路径列表。"""
    if os.path.isfile(path):
        return [os.path.abspath(path)] if os.path.splitext(path)[1].lower() in EXTS else []
    found = []
    if recursive:
        for root, _dirs, files in os.walk(path):
            for fn in files:
                if os.path.splitext(fn)[1].lower() in EXTS:
                    found.append(os.path.join(root, fn))
    else:
        for fn in os.listdir(path):
            fp = os.path.join(path, fn)
            if os.path.isfile(fp) and os.path.splitext(fn)[1].lower() in EXTS:
                found.append(fp)
    return sorted(found)


def convert(src, dst, quality, force, delete, dry_run):
    """转换单个文件，返回 (状态, 原字节, 新字节)。"""
    if os.path.exists(dst) and not force:
        return "跳过（已存在）", 0, 0
    src_size = os.path.getsize(src)
    if dry_run:
        return "待转换", src_size, 0
    try:
        with Image.open(src) as im:
            if im.mode in ("CMYK", "LAB"):
                im = im.convert("RGB")
            elif im.mode == "P" and "transparency" in im.info:
                im = im.convert("RGBA")
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            im.save(dst, format="WEBP", quality=quality, method=6)
        dst_size = os.path.getsize(dst)
        if delete:
            os.remove(src)
        return "OK", src_size, dst_size
    except Exception as e:
        return "失败：%s" % str(e)[:60], src_size, 0


def human(n):
    if n < 1024:
        return "%d B" % n
    if n < 1024 * 1024:
        return "%.1f KB" % (n / 1024.0)
    return "%.2f MB" % (n / 1024.0 / 1024.0)


def main():
    ap = argparse.ArgumentParser(description="批量把图片转换为 WebP（Pillow）")
    ap.add_argument("path", nargs="?", default=HERE, help="目录或单个图片（默认：脚本所在目录）")
    ap.add_argument("-q", "--quality", type=int, default=80, help="WebP 质量 1-100，默认 80")
    ap.add_argument("--out-dir", default=None, help="输出目录（默认与源文件同目录）")
    ap.add_argument("--delete", action="store_true", help="转换成功后删除原图")
    ap.add_argument("--force", action="store_true", help="覆盖已存在的 .webp")
    ap.add_argument("--no-recursive", action="store_true", help="不递归子目录")
    ap.add_argument("--dry-run", action="store_true", help="只列出待转换文件")
    args = ap.parse_args()

    if not 1 <= args.quality <= 100:
        sys.exit("质量须在 1-100 之间")

    target = os.path.abspath(args.path)
    if not os.path.exists(target):
        sys.exit("路径不存在：%s" % target)

    files = collect(target, not args.no_recursive)
    if not files:
        print("没有找到可转换的图片（支持 %s）" % ", ".join(sorted(EXTS)))
        return 0

    print("找到 %d 张图片 | 质量 %d | 源：%s" % (len(files), args.quality, target))
    if args.out_dir:
        print("输出到：%s" % os.path.abspath(args.out_dir))
    print("-" * 72)

    ok = skipped = failed = 0
    total_before = total_after = 0
    for src in files:
        rel = os.path.relpath(src, target if os.path.isdir(target) else os.path.dirname(target))
        if args.out_dir:
            dst = os.path.join(os.path.abspath(args.out_dir), os.path.splitext(rel)[0] + ".webp")
        else:
            dst = os.path.splitext(src)[0] + ".webp"
        status, before, after = convert(src, dst, args.quality, args.force, args.delete, args.dry_run)
        if status == "OK":
            ok += 1
            total_before += before
            total_after += after
            pct = (1 - after / before) * 100 if before else 0
            print("  %-46s %8s -> %8s  (%+.0f%%)" % (rel, human(before), human(after), -pct))
        elif status == "跳过（已存在）":
            skipped += 1
            print("  %-46s 跳过（已存在 .webp）" % rel)
        elif status == "待转换":
            print("  %-46s 待转换 %s" % (rel, human(before)))
        else:
            failed += 1
            print("  %-46s %s" % (rel, status), file=sys.stderr)

    print("-" * 72)
    if args.dry_run:
        print("[dry-run] 以上文件未实际转换")
    else:
        saved = total_before - total_after
        print("完成：成功 %d | 跳过 %d | 失败 %d" % (ok, skipped, failed))
        if ok:
            print("体积：%s -> %s，节省 %s" % (human(total_before), human(total_after), human(saved)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
