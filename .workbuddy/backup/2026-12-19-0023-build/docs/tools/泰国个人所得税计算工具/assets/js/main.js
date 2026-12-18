/* ============================================================
 * 泰国个人所得税计算工具 · 计算逻辑
 * 依据：泰国税务局 2026 课税年度（BE 2569）综合所得累进税率
 * 关键差异：泰国按「超额累进逐级」计税，非速算扣除数法
 * 数据来源：kalberry / taxonimo / sailglobal / thaisalary 多源交叉（2026-12-04 核）
 * 说明：仅供估算参考，非正式申报结果
 * ============================================================ */
(function () {
  'use strict';

  /* ---------- 税率表（年度应纳税净所得，THB） ---------- */
  // from: 本档起点（不含）；to: 本档终点（含）；rate: 税率
  var BANDS = [
    { from: 0,        to: 150000,   rate: 0    },
    { from: 150000,   to: 300000,   rate: 0.05 },
    { from: 300000,   to: 500000,   rate: 0.10 },
    { from: 500000,   to: 750000,   rate: 0.15 },
    { from: 750000,   to: 1000000,  rate: 0.20 },
    { from: 1000000,  to: 2000000,  rate: 0.25 },
    { from: 2000000,  to: 5000000,  rate: 0.30 },
    { from: 5000000,  to: Infinity, rate: 0.35 }
  ];

  var SSO_RATE = 0.05;        // 雇员社保费率
  var SSO_BASE_CAP = 17500;   // 缴费基数上限（月）→ 月封顶 875

  /* ---------- 工具函数 ---------- */
  function num(id) {
    var el = document.getElementById(id);
    if (!el) return 0;
    var v = parseFloat(el.value);
    return isFinite(v) && v > 0 ? v : 0;
  }
  function isOn(id) {
    var el = document.getElementById(id);
    return !!(el && el.checked);
  }
  function fmt(v) {
    return v.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }
  function fmt0(v) {
    return Math.round(v).toLocaleString('zh-CN');
  }
  function pct(r) { return (r * 100).toFixed(0) + '%'; }
  function cap(v, limit) { return Math.min(v, limit); }

  /* ---------- 超额累进逐级计税 ---------- */
  function progressiveTax(income) {
    var total = 0;
    var rows = [];
    for (var i = 0; i < BANDS.length; i++) {
      var b = BANDS[i];
      var amountInBand = Math.max(0, Math.min(income, b.to) - b.from);
      var tax = amountInBand * b.rate;
      total += tax;
      rows.push({
        index: i,
        from: b.from,
        to: b.to,
        rate: b.rate,
        amount: amountInBand,
        tax: tax
      });
      if (income <= b.to) break;
    }
    return { total: total, rows: rows };
  }

  /* ---------- 读取全部输入 ---------- */
  function readInputs() {
    var monthlySalary = num('salary');
    var months = Math.max(1, Math.min(12, num('months') || 12));
    var bonus = num('bonus');
    var income = monthlySalary * months + bonus;

    // 1) 工资费用扣除：50%，上限 100,000/年
    var expense = cap(income * 0.5, 100000);

    // 2) 社保 SSO（雇员 5%，基数上限 17,500/月 → 月封顶 875）
    var ssoMonthly = isOn('ssoOn') ? Math.min(monthlySalary * SSO_RATE, SSO_BASE_CAP * SSO_RATE) : 0;
    var ssoAnnual = ssoMonthly * months;

    // 3) 免税额
    var allowances = [];
    var personal = isOn('personalOn') ? 60000 : 0;
    var spouse = isOn('spouseOn') ? 60000 : 0;
    var childCount = num('childCount');
    var childNew = Math.min(childCount, num('childNew'));   // 2018 年后出生数量
    var childAllowance = childCount * 30000 + Math.max(0, childNew - 1) * 30000;
    var parentCount = Math.min(num('parentCount'), 4);
    var parentAllowance = parentCount * 30000;
    var disabledCount = num('disabledCount');
    var disabledAllowance = disabledCount * 60000;
    if (personal) allowances.push({ label: '本人免税额', value: personal });
    if (spouse) allowances.push({ label: '配偶免税额（无收入）', value: spouse });
    if (childAllowance) allowances.push({ label: '子女免税额（' + childCount + ' 名，其中 2018 后出生 ' + childNew + ' 名）', value: childAllowance });
    if (parentAllowance) allowances.push({ label: '父母免税额（' + parentCount + ' 人）', value: parentAllowance });
    if (disabledAllowance) allowances.push({ label: '残障被抚养人（' + disabledCount + ' 人）', value: disabledAllowance });
    var allowanceTotal = personal + spouse + childAllowance + parentAllowance + disabledAllowance;

    // 4) 保险与房贷
    var lifeRaw = num('lifeIns');
    var healthRaw = num('healthIns');
    var life = cap(lifeRaw, 100000);
    var health = cap(healthRaw, 25000);
    // 人寿 + 健康合计 ≤ 100,000（健康优先，压缩人寿）
    if (life + health > 100000) life = Math.max(0, 100000 - health);
    var parentHealth = cap(num('parentHealth'), 15000);
    var mortgage = cap(num('mortgage'), 100000);
    var insurance = [];
    if (life) insurance.push({ label: '人寿保险', value: life });
    if (health) insurance.push({ label: '健康保险', value: health });
    if (parentHealth) insurance.push({ label: '父母健康保险', value: parentHealth });
    if (mortgage) insurance.push({ label: '住房贷款利息', value: mortgage });
    var insuranceTotal = life + health + parentHealth + mortgage;

    // 5) 退休与投资
    var pvd = cap(num('pvd'), income * 0.15);                       // 公积金：工资 15%
    var rmf = cap(num('rmf'), income * 0.30, 500000);               // RMF：收入 30%，≤500k
    var ssf = cap(num('ssf'), income * 0.30, 200000);               // SSF：收入 30%，≤200k
    var retirementCore = cap(pvd + rmf + ssf, 500000);              // 退休类合计 ≤500k
    var esg = cap(num('esg'), income * 0.30, 300000);               // 泰国 ESG 单独 ≤300k
    var other = num('other');                                        // 捐赠等其他扣除
    var investments = [];
    if (pvd) investments.push({ label: '公积金 PVD', value: pvd });
    if (rmf) investments.push({ label: 'RMF 养老基金', value: rmf });
    if (ssf) investments.push({ label: 'SSF 投资', value: ssf });
    if (esg) investments.push({ label: '泰国 ESG 基金', value: esg });
    if (other) investments.push({ label: '其他扣除（捐赠等）', value: other });
    var investmentTotal = retirementCore + esg + other;

    // 6) 应纳税净所得
    var taxable = Math.max(0, income - expense - ssoAnnual - allowanceTotal - insuranceTotal - investmentTotal);
    var taxResult = progressiveTax(taxable);

    // 7) 到手：工资单扣除 SSO + PVD + 个税（保险/投资为个人另付，不重复减）
    var net = income - ssoAnnual - pvd - taxResult.total;
    var monthsEffective = months;
    var burden = income > 0 ? (taxResult.total / income) * 100 : 0;

    return {
      monthlySalary: monthlySalary,
      months: months,
      bonus: bonus,
      income: income,
      expense: expense,
      ssoMonthly: ssoMonthly,
      ssoAnnual: ssoAnnual,
      allowances: allowances,
      allowanceTotal: allowanceTotal,
      insurance: insurance,
      insuranceTotal: insuranceTotal,
      pvd: pvd,
      investments: investments,
      investmentTotal: investmentTotal,
      taxable: taxable,
      tax: taxResult.total,
      taxRows: taxResult.rows,
      net: net,
      monthlyNet: net / monthsEffective,
      monthlyTax: taxResult.total / monthsEffective,
      burden: burden
    };
  }

  /* ---------- 渲染 ---------- */
  function render(r) {
    setText('resTax', fmt(r.tax));
    setText('resDesc', '年度应纳税净所得 ' + fmt(r.taxable) + ' THB · 已按超额累进逐级计税');

    setText('statIncome', fmt0(r.income) + ' THB');
    setText('statTaxable', fmt0(r.taxable) + ' THB');
    setText('statSso', fmt0(r.ssoAnnual) + ' THB');
    setText('statBurden', r.burden.toFixed(2) + '%');

    setText('statNet', fmt(r.net) + ' THB');
    setText('statMonthlyNet', fmt(r.monthlyNet) + ' THB/月');
    setText('statMonthlyTax', fmt(r.monthlyTax) + ' THB/月');
    setText('statExpense', fmt0(r.expense) + ' THB');

    // 计算明细
    var rows = [
      { label: '年度总收入（月薪 ' + fmt0(r.monthlySalary) + ' × ' + r.months + ' 月 + 奖金 ' + fmt0(r.bonus) + '）', value: fmt0(r.income) + ' THB', cls: '' },
      { label: '减：工资费用扣除（50%，上限 100,000）', value: '−' + fmt0(r.expense) + ' THB', cls: 'minus' },
      { label: '减：社保 SSO（雇员 5%，月封顶 875）', value: '−' + fmt0(r.ssoAnnual) + ' THB', cls: 'minus' }
    ];
    r.allowances.forEach(function (x) { rows.push({ label: '减：' + x.label, value: '−' + fmt0(x.value) + ' THB', cls: 'minus' }); });
    r.insurance.forEach(function (x) { rows.push({ label: '减：' + x.label, value: '−' + fmt0(x.value) + ' THB', cls: 'minus' }); });
    r.investments.forEach(function (x) { rows.push({ label: '减：' + x.label, value: '−' + fmt0(x.value) + ' THB', cls: 'minus' }); });
    rows.push({ label: '应纳税净所得', value: fmt0(r.taxable) + ' THB', cls: 'subtotal' });
    rows.push({ label: '应纳个人所得税（超额累进逐级求和）', value: fmt(r.tax) + ' THB', cls: 'total' });
    rows.push({ label: '税后到手（年收入 − SSO − 公积金 − 个税）', value: fmt(r.net) + ' THB', cls: 'net' });
    document.getElementById('breakdownRows').innerHTML = rows.map(function (x) {
      return '<div class="breakdown__row ' + x.cls + '"><span>' + x.label + '</span><span>' + x.value + '</span></div>';
    }).join('');

    // 分档税额明细
    var bandRows = r.taxRows.map(function (b) {
      var range;
      if (b.to === Infinity) range = '超过 ' + fmt0(b.from);
      else if (b.from === 0) range = '不超过 ' + fmt0(b.to);
      else range = fmt0(b.from) + ' – ' + fmt0(b.to);
      var active = b.amount > 0;
      return '<tr class="' + (active ? 'is-active' : '') + '">' +
        '<td>' + range + '</td>' +
        '<td>' + pct(b.rate) + '</td>' +
        '<td>' + fmt0(b.amount) + '</td>' +
        '<td>' + fmt(b.tax) + '</td>' +
        '</tr>';
    }).join('');
    document.getElementById('bandBody').innerHTML = bandRows;
  }

  function setText(id, text) {
    var el = document.getElementById(id);
    if (el) el.textContent = text;
  }

  /* ---------- 事件 ---------- */
  function bind() {
    var form = document.getElementById('calcForm');
    form.addEventListener('input', function () { render(readInputs()); });
    form.addEventListener('change', function () { render(readInputs()); });

    // 上限提示：随输入刷新
    function updateHints() {
      var salary = num('salary');
      var months = Math.max(1, Math.min(12, num('months') || 12));
      var income = salary * months + num('bonus');
      setText('hintPvd', '上限：工资 15% = ' + fmt0(income * 0.15) + ' THB');
      setText('hintRmf', '上限：收入 30% 且 ≤ 500,000（当前 ' + fmt0(Math.min(income * 0.30, 500000)) + '）');
      setText('hintSsf', '上限：收入 30% 且 ≤ 200,000（当前 ' + fmt0(Math.min(income * 0.30, 200000)) + '）');
      setText('hintEsg', '上限：收入 30% 且 ≤ 300,000（当前 ' + fmt0(Math.min(income * 0.30, 300000)) + '）');
      setText('hintSso', isOn('ssoOn') ? '按月工资 5% 计，封顶 ฿875/月（当前 ' + fmt0(Math.min(salary * 0.05, 875)) + ' THB/月）' : '已关闭，未计入社保扣除');
    }
    form.addEventListener('input', updateHints);
    form.addEventListener('change', updateHints);
    updateHints();

    document.getElementById('resetBtn').addEventListener('click', function () {
      form.reset();
      updateHints();
      render(readInputs());
      showToast('已恢复默认值');
    });

    document.getElementById('copyBtn').addEventListener('click', function () {
      var text = [
        '泰国个人所得税估算结果（2026 课税年度）',
        '————————————',
        document.getElementById('breakdownRows').innerText,
        '————————————',
        '分档税额：',
        document.getElementById('bandBody').innerText,
        '————————————',
        '仅供参考，非正式申报结果。'
      ].join('\n');
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(
          function () { showToast('结果已复制'); },
          function () { fallbackCopy(text); }
        );
      } else { fallbackCopy(text); }
    });

    bindTheme();
  }

  function fallbackCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); showToast('结果已复制'); }
    catch (e) { showToast('复制失败，请手动选择'); }
    document.body.removeChild(ta);
  }

  var toastTimer;
  function showToast(msg) {
    var toast = document.getElementById('toast');
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add('is-show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toast.classList.remove('is-show'); }, 2200);
  }

  function bindTheme() {
    var toggle = document.getElementById('theme-toggle');
    if (!toggle) return;
    var isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    toggle.setAttribute('aria-pressed', isDark ? 'true' : 'false');
    toggle.addEventListener('click', function () {
      var current = document.documentElement.getAttribute('data-theme') === 'dark';
      var next = current ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', next);
      try { localStorage.setItem('zx_theme', next); } catch (e) {}
      toggle.setAttribute('aria-pressed', next === 'dark' ? 'true' : 'false');
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    bind();
    render(readInputs());
  });
})();
