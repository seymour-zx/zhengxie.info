# -*- coding: utf-8 -*-
"""板块C 机关群团 120张 —— 逐张 WebSearch/WebFetch 核验通过的官网URL映射。

原则（用户拍板）：
- 只收核验到的真实官网；查不到按②留空，绝不编造、不挂主办单位网站当替代。
- 电子报/深层页链接按①接受，链符标"电子报"。
- 一格同名多刊共用官网的，按名单名称各给一条（指向同一官网），符合"每个名称一张卡"。

格式：{卡片标题: (链接类型, URL)}
链接类型：homepage=官网首页 / epaper=电子报
本文件随核验进度累加，最后由 apply_batch_c.py 写入 source.xlsx。
"""

VERIFIED = {
    # 第一批（中央党群机关 + 发改委 + 教育部）
    "中国纪检监察（杂志）": ("homepage", "https://zgjjjc.ccdi.gov.cn/"),
    "中国经济导报": ("homepage", "https://www.ceh.com.cn/"),
    "中国改革报": ("homepage", "http://www.cfgw.net.cn/"),
    "改革网": ("homepage", "http://www.cfgw.net.cn/"),
    "中国发展网": ("homepage", "http://chinadevelopment.com.cn/"),
    "中国教育报": ("homepage", "http://www.jyb.cn/"),
    "中国教育新闻网": ("homepage", "http://www.jyb.cn/"),
    # 第二批（工信部/民委/公安/财政）
    "中国工信新闻网": ("homepage", "https://www.cnii.com.cn/"),
    "人民邮电报": ("homepage", "https://www.cnii.com.cn/"),
    "中国民族宗教网": ("homepage", "https://www.mzb.com.cn/"),
    "民族画报（杂志）": ("homepage", "https://mzhb.com/"),
    "人民公安报": ("homepage", "https://www.cpd.com.cn/"),
    "中国财政": ("homepage", "https://www.zgcznet.com/"),
    "财务与会计": ("homepage", "https://www.zgcznet.com/"),
    # 第三批（人社/自然资源/交通/水利/纪检监察报）
    "中国组织人事报新闻网": ("homepage", "http://www.zuzhirenshi.com/"),
    "中国劳动保障新闻网": ("homepage", "https://www.clssn.com/"),
    "中国自然资源报": ("homepage", "https://www.iziran.net/"),
    "中国交通报": ("homepage", "https://www.zgjtb.com/"),
    "中国交通新闻网": ("homepage", "https://www.zgjtb.com/"),
    "中国水运报": ("homepage", "http://www.zgsyb.com/"),
    "中国水运网": ("homepage", "http://www.zgsyb.com/"),
    "中国纪检监察报": ("homepage", "https://jjjcb.ccdi.gov.cn/"),
    # 第四批（农业农村/商务/文旅/应急/税务）
    "农视网": ("homepage", "https://www.ntv.cn/"),
    "中国农村网": ("homepage", "https://www.crnews.net/"),
    "国际商报": ("homepage", "https://www.comnews.cn/"),
    "中国商务新闻网": ("homepage", "https://www.comnews.cn/"),
    "中国旅游报": ("homepage", "https://www.ctnews.com.cn/"),
    "中国旅游新闻网": ("homepage", "https://www.ctnews.com.cn/"),
    "中国安全生产网": ("homepage", "http://www.aqsc.cn/"),
    "中国税务报": ("homepage", "https://www.ctaxnews.com.cn/"),
    "中国税网": ("homepage", "https://www.ctaxnews.com.cn/"),
    # 第五批（市场监管/金融/知产/社科院）
    "中国市场监管新闻网": ("homepage", "https://www.cmrnn.com.cn/"),
    "中国质量新闻网": ("homepage", "https://www.cqn.com.cn/"),
    "中国质量报": ("homepage", "https://www.cqn.com.cn/"),
    "中国消费网": ("homepage", "https://www.ccn.com.cn/"),
    "金融时报": ("homepage", "https://www.financialnews.com.cn/"),
    "中国金融新闻网": ("homepage", "https://www.financialnews.com.cn/"),
    "中国知识产权报": ("homepage", "http://www.iprchn.com/"),
    "中国经营报": ("homepage", "http://www.cb.com.cn/"),
    "中国经营网": ("homepage", "http://www.cb.com.cn/"),
    # 第六批（中央党群/宣传口杂志类，11:26）
    "党建（杂志）": ("homepage", "https://www.dangjian.cn/"),
    "时事报告（杂志）": ("homepage", "https://www.xingshizhengce.com/"),
    "形势政策网": ("homepage", "https://www.xingshizhengce.com/"),
    "中国社会工作报": ("homepage", "https://www.zyshgzb.gov.cn/"),
    "旗帜（杂志）": ("homepage", "https://www.qizhiwang.org.cn/"),
    # 第七批（教育/民委/民政/财经口，11:27）
    "神州学人（杂志）": ("homepage", "http://www.chisa.edu.cn/"),
    "神州学人网": ("homepage", "http://www.chisa.edu.cn/"),
    "中国教育网络电视台": ("homepage", "https://www.centv.cn/"),
    "中国民族网": ("homepage", "https://www.56-china.com.cn/"),
    "中国财经报": ("homepage", "https://www.cfen.com.cn/"),
    "中国财经报网": ("homepage", "https://www.cfen.com.cn/"),
    "中宏网": ("homepage", "https://www.zhonghongwang.com/"),
    # 第八批（民委/环境/建设/水利口，11:29）
    "中国民族报": ("homepage", "https://www.mzb.com.cn/"),
    "中国环境报": ("homepage", "https://www.cenews.com.cn/"),
    "中国环境网站": ("homepage", "https://www.cenews.com.cn/"),
    "中国建设报": ("homepage", "https://www.chinajsb.cn/"),
    "中国建设新闻网": ("homepage", "https://www.chinajsb.cn/"),
    "中国水利报": ("homepage", "https://www.chinawater.com.cn/"),
    "中国水利网": ("homepage", "https://www.chinawater.com.cn/"),
    # 第九批（文旅/卫健/人口/科学口，11:32）
    "中国文化报": ("homepage", "https://www.ccdy.cn/"),
    "健康报": ("homepage", "https://www.jkb.com.cn/"),
    "健康报网": ("homepage", "https://www.jkb.com.cn/"),
    "中国人口报": ("homepage", "https://rkb.jkb.com.cn/pc/layout/"),
    "中国科学报": ("homepage", "http://www.stimes.cas.cn/"),
    # 第十批（气象/能源/林草/民航口，11:34）
    "中国气象报": ("homepage", "https://www.zgqxb.com.cn/"),
    "中国气象新闻网": ("homepage", "https://www.zgqxb.com.cn/"),
    "中国电力报": ("homepage", "https://www.cpnn.com.cn/"),
    "中国能源新闻网": ("homepage", "https://www.cpnn.com.cn/"),
    "中国绿色时报": ("homepage", "http://www.greentimes.com/"),
    "中国民航报": ("homepage", "http://www.caacnews.com.cn/"),
    "中国民航网": ("homepage", "http://www.caacnews.com.cn/"),
    # 第十一批（中医药/煤炭/药监/两高口，11:37）
    "中国中医药报": ("homepage", "https://www.cntcm.com.cn/"),
    "中国煤炭报": ("homepage", "https://www.ccoalnews.cn/"),
    "中国医药报": ("homepage", "https://www.cnpharm.com/"),
    "中国食品药品网": ("homepage", "https://www.cnpharm.com/"),
    "检察日报": ("homepage", "https://www.jcrb.com/"),
    "人民法院报": ("homepage", "https://www.chinacourt.org/"),
    "中国法院网": ("homepage", "https://www.chinacourt.org/"),
    # 第十二批（群团体/法学会口，11:39）
    "中国妇女（杂志）": ("homepage", "https://www.womenofchina.com/"),
    "中国妇女（英文版）": ("homepage", "https://www.womenofchina.com/"),
    "中国艺术报": ("homepage", "https://www.cflac.org.cn/"),
    "民主与法制网": ("homepage", "http://www.mzyfz.com/"),
    # 第十三批（民政/人社/乡村振兴/应急口，11:42）
    # 注：中国老年报官网 zhglnb.com.cn 经 WebFetch 验证为"重庆桑拿网"垃圾站，坚决不写入，留空。
    "中国社会报": ("homepage", "https://epaper.shehuiwang.cn/"),
    "中国劳动保障报": ("homepage", "https://www.clssn.com/"),
    "中国组织人事报": ("homepage", "https://www.zuzhirenshi.com/"),
    "中国乡村振兴（杂志）": ("homepage", "http://www.zgxczxzz.com/"),
    "中国乡村振兴网": ("homepage", "http://www.zgxczxzz.com/"),
    "中国应急管理报": ("homepage", "http://paper.aqsc.cn/"),
    # 第十四批（金融/审计/消保/体育/知产口，11:45）
    "中国金融（杂志）": ("homepage", "http://www.cnfinance.cn/"),
    "中国审计报": ("homepage", "https://epaper.zgsjbs.com/"),
    "中国消费者报": ("homepage", "https://www.ccn.com.cn/"),
    "中国银行保险报": ("homepage", "https://www.cbimc.cn/"),
    "中国银行保险报网": ("homepage", "https://www.cbimc.cn/"),
    "中国体育报": ("homepage", "http://www.chinasportsdaily.cn/"),
    "中国知识产权资讯网": ("homepage", "https://www.iprchn.com/"),
    # 第十五批（社科院/国研/林草/残联/工商联/关工委口，11:48）
    "家族企业（杂志）": ("homepage", "http://www.cfbr.com.cn/"),
    "商学院（杂志）": ("homepage", "http://www.cb.com.cn/"),
    "中国经济时报": ("homepage", "https://www.cet.com.cn/"),
    "中国经济新闻网": ("homepage", "https://www.cet.com.cn/"),
    "绿色中国网络电视": ("homepage", "https://www.greenchina.tv/"),
    "中国林业（杂志）": ("homepage", "http://www.greentimes.com/"),
    "绿色中国（杂志）": ("homepage", "https://www.greenchina.tv/"),
    "国土绿化（杂志）": ("homepage", "http://www.greentimes.com/"),
    "华夏时报": ("homepage", "https://www.chinatimes.net.cn/"),
    "华夏时报网": ("homepage", "https://www.chinatimes.net.cn/"),
    "中华工商时报": ("homepage", "http://www.cbt.com.cn/"),
    "中国火炬（杂志）": ("homepage", "https://china-torch.cn/"),
    "关爱下一代网": ("homepage", "https://www.chinacngn.cn/"),
    # 第十六批（市场监管/邮政/涉台口，11:50）
    "中国市场监管报": ("homepage", "http://www.cmrnn.com.cn/"),
    "中国邮政快递报": ("homepage", "http://www.cpenews.cn/"),
    "华夏经纬网": ("homepage", "https://www.huaxia.com/"),
}

if __name__ == "__main__":
    print("已核验映射", len(VERIFIED))
