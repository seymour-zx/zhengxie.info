# -*- coding: utf-8 -*-
"""
check_parity.py —— build_homeplus_old.py 与 build_homeplus.py 产物一致性校验（只读）
================================================================
用途：造物主手工调整 build_homeplus_old.py 后，校验两脚本生成的 HTML 是否逐字节一致。

口径（沿用 2026-12-05 20:05 先例）：
- 两脚本各自以 importlib 独立加载，在内存中重建全部页面；
- 对比：源码 md5 / pages 键顺序 / cards 逐行 / CSS_VER / JS_VER / 每页 HTML 逐字节；
- 附磁盘 docs/ 产物对照（仅供参考，不作为判定依据）；
- 差异时打印首处差异行号与上下文。

安全：全程只读——不写 docs/，不执行 git，不修改任何脚本或 xlsx。

用法：
    python ".build/01 task/check_parity.py"
退出码：0=全部一致；1=存在差异；2=脚本加载/重建失败。
"""
import os
import sys
import hashlib
import importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DOCS = os.path.join(REPO, "docs")
NEW = os.path.join(HERE, "build_homeplus.py")
OLD = os.path.join(HERE, "build_homeplus_old.py")


def md5_text(s):
    return hashlib.md5(s.encode("utf-8")).hexdigest()


def md5_file(p):
    with open(p, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def load_module(path, tag):
    """以独立模块名加载脚本；顶层 if __name__ == '__main__' 保护使其不自动执行 main()。"""
    spec = importlib.util.spec_from_file_location(f"_homeplus_{tag}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def rebuild(mod):
    """内存重建全部页面，返回 (pages, cards, {相对路径: html})，不落盘。"""
    pages = mod.load_pages()
    cards = mod.load_cards()
    built = {}
    for dp, page in pages.items():
        built[mod.output_path(dp)] = mod.build_page(dp, page, cards, pages)
    return pages, cards, built


def first_diff(a, b, ctx=3):
    """返回首个差异的行号与上下文行；仅行尾差异时给出尾部 repr。"""
    al, bl = a.splitlines(), b.splitlines()
    n = max(len(al), len(bl))
    idx = next((i for i in range(n)
                if (al[i] if i < len(al) else None) != (bl[i] if i < len(bl) else None)), None)
    if idx is None:
        return (None, "仅行尾/空白差异：OLD tail=" + repr(a[-40:]) + " NEW tail=" + repr(b[-40:]))
    lo, hi = max(0, idx - ctx), min(n, idx + ctx + 1)
    lines = []
    for j in range(lo, hi):
        x = al[j] if j < len(al) else "<无此行>"
        y = bl[j] if j < len(bl) else "<无此行>"
        if j == idx:
            lines.append(f"    >> L{j + 1}\n        OLD: {x}\n        NEW: {y}")
        else:
            lines.append(f"       L{j + 1} (上下文): {x}")
    return (idx + 1, "\n".join(lines))


def main():
    print("=" * 66)
    print("产物一致性校验：build_homeplus_old.py (OLD) vs build_homeplus.py (NEW)")
    print("=" * 66)

    src_old, src_new = md5_file(OLD), md5_file(NEW)
    print(f"[源码] OLD {os.path.getsize(OLD)}B md5={src_old}")
    print(f"[源码] NEW {os.path.getsize(NEW)}B md5={src_new}")
    print(f"[源码] {'相同' if src_old == src_new else '不同（造物主已改动 old）'}")
    print("-" * 66)

    try:
        m_old = load_module(OLD, "old")
        p_old, c_old, b_old = rebuild(m_old)
    except Exception as e:
        print(f"[致命] OLD 加载/重建失败：{type(e).__name__}: {e}")
        return 2
    try:
        m_new = load_module(NEW, "new")
        p_new, c_new, b_new = rebuild(m_new)
    except Exception as e:
        print(f"[致命] NEW 加载/重建失败：{type(e).__name__}: {e}")
        return 2

    print(f"[输入] pages OLD={len(p_old)} NEW={len(p_new)} 顺序{'相同' if list(p_old) == list(p_new) else '不同'}")
    print(f"[输入] cards OLD={len(c_old)} NEW={len(c_new)} 逐行{'相同' if c_old == c_new else '不同'}")
    print(f"[版本] CSS OLD={m_old.CSS_VER} NEW={m_new.CSS_VER} | JS OLD={m_old.JS_VER} NEW={m_new.JS_VER}")
    print("-" * 66)

    keys = sorted(set(b_old) | set(b_new))
    mismatch = []
    for k in keys:
        a, b = b_old.get(k), b_new.get(k)
        if a is None or b is None:
            mismatch.append(k)
            print(f"  [差异] {k}: 仅一方生成（OLD={'有' if a is not None else '无'} NEW={'有' if b is not None else '无'}）")
            continue
        same = a == b
        if not same:
            mismatch.append(k)
        disk = os.path.join(DOCS, *k.split("/"))
        disk_txt = None
        if os.path.exists(disk):
            with open(disk, "r", encoding="utf-8") as f:
                disk_txt = f.read()
        disk_s = ("—" if disk_txt is None else
                  ("与NEW一致" if disk_txt == b else
                   ("与OLD一致" if disk_txt == a else "与两者均不同")))
        print(f"  [{'一致' if same else '差异'}] {k}: "
              f"OLD {len(a)}字符 md5={md5_text(a)[:8]} | "
              f"NEW {len(b)}字符 md5={md5_text(b)[:8]} | 磁盘 {disk_s}")
        if not same:
            line, ctx = first_diff(a, b)
            print(f"    首处差异：{('行 ' + str(line)) if line else '仅行尾/空白'}")
            print(ctx)

    print("-" * 66)
    if not mismatch:
        print(f"结论：PASS —— {len(keys)}/{len(keys)} 页产物逐字节一致")
    else:
        print(f"结论：FAIL —— {len(mismatch)}/{len(keys)} 页产物存在差异：{', '.join(mismatch)}")
    return 0 if not mismatch else 1


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main())
