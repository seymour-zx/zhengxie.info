# -*- coding: utf-8 -*-
"""通用候选URL真实校验：对 {卡名:[候选URL...]} 发真实HTTP请求读<title>，
title 命中任一关键词才算通过。校验不通过绝不写入。
用法：python verify.py <candidates.json> <result.json>
candidates.json 格式: {"未来网": {"urls":["https://..."], "kw":["未来网"]}, ...}
"""
import urllib.request, ssl, re, json, sys, concurrent.futures, time, html

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
HDR = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}

def fetch(url):
    for attempt in range(1):
        try:
            req = urllib.request.Request(url, headers=HDR)
            r = urllib.request.urlopen(req, timeout=12, context=ctx)
            raw = r.read(20000)
            final = r.geturl()
            def cjk(s):
                return len(re.findall(r'[\u4e00-\u9fff]', s))
            best_title, best_score = '', -1
            for enc in ('utf-8', 'gb18030', 'gbk'):
                try:
                    d = raw.decode(enc, 'ignore')
                    m = re.search(r'<title[^>]*>(.*?)</title>', d, re.S | re.I)
                    if not m:
                        continue
                    t = html.unescape(re.sub(r'\s+', ' ', m.group(1))).strip()
                    sc = cjk(t)
                    if sc > best_score:
                        best_score, best_title = sc, t
                    if sc >= 4:
                        break
                except Exception:
                    pass
            return url, r.status, final, best_title[:120]
        except Exception as e:
            return url, None, '', type(e).__name__

def main():
    cands = json.load(open(sys.argv[1], encoding='utf-8'))
    tasks = [(name, u, cfg.get('kw', [])) for name, cfg in cands.items() for u in cfg['urls']]
    res = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(fetch, u): (name, u, kw) for name, u, kw in tasks}
        for f in concurrent.futures.as_completed(futs):
            name, u, kw = futs[f]
            res.setdefault(name, []).append(f.result())

    ok, fail = {}, {}
    for name, cfg in cands.items():
        kw = cfg.get('kw', [])
        rows = res.get(name, [])
        good = [(u, t, fin) for u, s, fin, t in rows if s == 200 and any(k in t for k in kw)]
        # https 优先，其次短 URL
        good.sort(key=lambda x: (0 if x[0].startswith('https') else 1, len(x[0])))
        if good:
            ok[name] = {'url': good[0][0], 'title': good[0][1], 'final': good[0][2]}
        else:
            fail[name] = [{'u': u, 's': s, 't': t, 'fin': fin} for u, s, fin, t in rows]

    json.dump({'ok': ok, 'fail': fail}, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'通过 {len(ok)}/{len(cands)}  失败 {len(fail)}')
    print('\n=== 通过 ===')
    for n, v in sorted(ok.items()):
        print(f'  {n} -> {v["url"]}  | {v["title"][:40]}')
    print('\n=== 失败(需WebSearch补) ===')
    for n in sorted(fail):
        brief = [(x['u'].split("//")[-1][:28], x['s'], x['t'][:16]) for x in fail[n]]
        print(f'  {n}: {brief}')

if __name__ == '__main__':
    main()
