# -*- coding: utf-8 -*-
"""政务发布平台 85 张 · 真实 HTTP 核验（非编造）。
对候选域名发起真实请求，读取 <title>，据此判定是否为该单位官方网站。
反爬失败的留待 WebFetch 补验。结果写 gov_result.json。
"""
import urllib.request, ssl, re, json, concurrent.futures, time, os
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
HERE=os.path.dirname(os.path.abspath(__file__))

CAND={
 '中央组织部':(['https://www.12371.cn/'],['共产党员','组织部']),
 '中央宣传部':(['https://www.scio.gov.cn/'],['国务院新闻','新闻办公','宣传']),
 '中央统战部':(['https://www.zytzb.gov.cn/','https://www.tzb.gov.cn/'],['统战']),
 '中央对外联络部':(['https://www.idcpc.gov.cn/'],['联络部','中联部']),
 '中央社会工作部':(['https://www.zyshgzb.gov.cn/'],['社会工作']),
 '中央政法委':(['https://www.chinapeace.gov.cn/'],['长安','政法']),
 '中央网信办':(['https://www.cac.gov.cn/'],['网信','网络安全和信息化']),
 '中央台办':(['https://www.gwytb.gov.cn/'],['台湾事务','台办']),
 '中央党校（国家行政学院）':(['https://www.ccps.gov.cn/'],['党校','行政学院']),
 '中央党史和文献研究院':(['https://www.dswxyjy.org.cn/'],['党史','文献']),
 '国家发展改革委':(['https://www.ndrc.gov.cn/'],['发展和改革']),
 '科技部':(['https://www.most.gov.cn/'],['科学技术','科技部']),
 '国家民委':(['https://www.neac.gov.cn/'],['民族事务','民委']),
 '人力资源社会保障部':(['https://www.mohrss.gov.cn/'],['人力资源','社会保障']),
 '住房城乡建设部':(['https://www.mohurd.gov.cn/'],['住房','城乡建设']),
 '国家卫生健康委':(['https://www.nhc.gov.cn/'],['卫生健康','卫生计生']),
 '国务院国资委':(['http://www.sasac.gov.cn/','https://www.sasac.gov.cn/'],['国有资产','国资委']),
 '税务总局':(['https://www.chinatax.gov.cn/'],['税务']),
 '市场监管总局':(['https://www.samr.gov.cn/'],['市场监督管理','市场监管']),
 '金融监管总局':(['https://www.nfra.gov.cn/'],['金融监督管理','金融监管']),
 '中国证监会':(['http://www.csrc.gov.cn/','https://www.csrc.gov.cn/'],['证券监督管理','证监会']),
 '广电总局':(['https://www.nrta.gov.cn/'],['广播电视','广电']),
 '体育总局':(['https://www.sport.gov.cn/'],['体育']),
 '国家医保局':(['https://www.nhsa.gov.cn/'],['医疗保障','医保']),
 '国务院港澳办':(['http://www.hmo.gov.cn/'],['港澳']),
 '香港中联办':(['https://www.locpg.hk/','https://www.locpg.gov.cn/'],['香港','联络']),
 '澳门中联办':(['https://www.locpg.gov.cn/omo/','https://www.locpg.gov.cn/'],['澳门','联络']),
 '中国社科院':(['http://www.cass.cn/','https://www.cass.cn/'],['社会科学','社科院']),
 '国家粮食和储备局':(['http://www.lswz.gov.cn/','https://www.lswz.gov.cn/'],['粮食','物资储备']),
 '国家国防科工局':(['https://www.sastind.gov.cn/'],['国防科工','科技工业']),
 '国家移民局':(['https://www.nia.gov.cn/'],['移民']),
 '国家林草局':(['https://www.forestry.gov.cn/'],['林业','草原']),
 '中国民航局':(['https://www.caac.gov.cn/'],['民用航空','民航']),
 '国家中医药局':(['http://www.natcm.gov.cn/'],['中医药']),
 '国家疾控局':(['https://www.ndcpa.gov.cn/'],['疾病预防控制','疾控']),
 '国家矿山安监局':(['https://www.mem.gov.cn/'],['矿山','安全生产','应急管理']),
 '国家外汇局':(['https://www.safe.gov.cn/'],['外汇']),
 '国家药监局':(['https://www.nmpa.gov.cn/'],['药品监督管理','药监']),
 '全国政协办公厅':(['http://www.cppcc.gov.cn/'],['政协']),
 '全国总工会':(['https://www.acftu.org/','http://www.acftu.org/'],['总工会','工会']),
 '共青团中央':(['https://www.gqt.org.cn/'],['共青团','青年']),
 '全国妇联':(['https://www.cnwomen.com.cn/'],['妇女','妇联']),
 '中国文联':(['http://www.cflac.org.cn/'],['文学艺术','文联']),
 '中国科协':(['https://www.cast.org.cn/'],['科学技术协会','科协']),
 '中国记协':(['https://www.zgjx.cn/'],['记协','新闻工作者']),
 '全国工商联':(['https://www.acfic.org.cn/'],['工商业联合会','工商联']),
 '中华全国供销合作总社':(['https://www.chinacoop.gov.cn/'],['供销']),
 '中国国际进口博览会':(['https://www.ciie.org/'],['进口博览','进博会']),
 '世界互联网大会':(['https://www.wicinternet.org/'],['World Internet','世界互联网']),
 '中国网络社会组织联合会':(['https://www.cnsa.cn/'],['网络社会组织']),
 '中国国家铁路集团有限公司':(['https://www.china-railway.com.cn/'],['铁路']),
 '全国人大常委会办公厅':(['http://www.npc.gov.cn/'],['人大','全国人民代表大会']),
 '国务院办公厅':(['https://www.gov.cn/'],['中国政府网','人民政府']),
}
PROV={'北京':'beijing','天津':'tianjin','河北':'hebei','山西':'shanxi','内蒙古':'nmg','辽宁':'liaoning',
 '吉林':'jilin','黑龙江':'heilongjiang','上海':'shanghai','江苏':'jiangsu','浙江':'zhejiang','安徽':'ah',
 '福建':'fujian','江西':'jiangxi','山东':'shandong','河南':'henan','湖北':'hubei','湖南':'hunan','广东':'gd',
 '广西':'gxzf','海南':'hainan','重庆':'cq','四川':'sc','贵州':'guizhou','云南':'yn','西藏':'xizang',
 '陕西':'shaanxi','甘肃':'gansu','青海':'qinghai','宁夏':'nx','新疆':'xinjiang'}
for p,py in PROV.items():
    CAND[p]=([f'https://www.{py}.gov.cn/',f'http://www.{py}.gov.cn/'],['人民政府','省政府','市政府','自治区人民政府'])

HDR={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36',
     'Accept':'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
     'Accept-Language':'zh-CN,zh;q=0.9,en;q=0.8'}

def fetch(url):
    for attempt in range(2):
        try:
            req=urllib.request.Request(url,headers=HDR)
            r=urllib.request.urlopen(req,timeout=18,context=ctx)
            raw=r.read(8000)
            title=''
            for enc in ('utf-8','gb18030','gbk'):
                try:
                    d=raw.decode(enc,'ignore')
                    m=re.search(r'<title[^>]*>(.*?)</title>',d,re.S|re.I)
                    if m: title=m.group(1).strip(); break
                except: pass
            return url, r.status, title[:100]
        except Exception as e:
            if attempt==1: return url, None, type(e).__name__
            time.sleep(0.5)

tasks=[(name,u,kws) for name,(urls,kws) in CAND.items() for u in urls]
res={}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
    futs={ex.submit(fetch,u):(name,u,kws) for name,u,kws in tasks}
    for f in concurrent.futures.as_completed(futs):
        name,u,kws=futs[f]
        res.setdefault(name,[]).append(f.result())

ok={}; fail={}
for name in CAND:
    kws=CAND[name][1]
    cands=res.get(name,[])
    # https 优先
    good=[(u,t) for u,s,t in cands if s==200 and any(k in t for k in kws)]
    good.sort(key=lambda x:0 if x[0].startswith('https') else 1)
    if good: ok[name]=good[0]
    else: fail[name]=cands

json.dump({'ok':ok,'fail':fail},open(os.path.join(HERE,'gov_result.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('通过',len(ok),'/',len(CAND),'失败',len(fail))
print('--- 通过 ---')
for n,(u,t) in sorted(ok.items()): print(f'  {n} -> {u} | {t[:38]}')
print('--- 失败 ---')
for n in sorted(fail): print(f'  {n}: {[(u.split("//")[-1][:26],s,t[:18]) for u,s,t in fail[n]]}')
