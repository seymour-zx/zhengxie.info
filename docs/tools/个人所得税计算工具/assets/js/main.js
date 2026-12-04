/* ============================================================
 * 个人所得税计算工具 · 计算逻辑
 * 依据：现行综合所得个人所得税法（起征点 5000 元/月，7 级超额累进）
 * 数据口径：2026 年现行标准；专项附加扣除为 2023 年提高后的标准
 * 说明：本工具按"月度 / 年度"两种口径估算，仅供个人参考，非正式申报结果
 * ============================================================ */
(function () {
  'use strict';

  /* ---------- 税率表（全年应纳税所得额） ---------- */
  // cap: 该级上限（含）；rate: 税率；quick: 速算扣除数
  var ANNUAL_BRACKETS = [
    { cap: 36000,   rate: 0.03, quick: 0      },
    { cap: 144000,  rate: 0.10, quick: 2520   },
    { cap: 300000,  rate: 0.20, quick: 16920  },
    { cap: 420000,  rate: 0.25, quick: 31920  },
    { cap: 660000,  rate: 0.30, quick: 52920  },
    { cap: 960000,  rate: 0.35, quick: 85920  },
    { cap: Infinity, rate: 0.45, quick: 181920 }
  ];

  // 月度税率表 = 年度表 ÷ 12（速算扣除数同步换算）
  var MONTHLY_BRACKETS = [
    { cap: 3000,   rate: 0.03, quick: 0     },
    { cap: 12000,  rate: 0.10, quick: 210   },
    { cap: 25000,  rate: 0.20, quick: 1410  },
    { cap: 35000,  rate: 0.25, quick: 2660  },
    { cap: 55000,  rate: 0.30, quick: 4410  },
    { cap: 80000,  rate: 0.35, quick: 7160  },
    { cap: Infinity, rate: 0.45, quick: 15160 }
  ];

  var MONTHLY_THRESHOLD = 5000;   // 基本减除费用
  var ANNUAL_THRESHOLD = 60000;

  /* ---------- 工具函数 ---------- */
  function num(el) {
    if (!el) return 0;
    var v = parseFloat(el.value);
    return isFinite(v) && v > 0 ? v : 0;
  }
  function checked(name) {
    var el = document.querySelector('input[name="' + name + '"]:checked');
    return el ? el.value : '';
  }
  function getMode() {
    var active = document.querySelector('.mode-switch__btn[aria-pressed="true"]');
    return active ? active.dataset.mode : 'monthly';
  }
  function fmt(v) {
    return v.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }
  function pct(rate) { return (rate * 100).toFixed(0) + '%'; }

  function bracketIndex(taxable, brackets) {
    if (taxable <= 0) return -1;
    for (var i = 0; i < brackets.length; i++) {
      if (taxable <= brackets[i].cap) return i;
    }
    return brackets.length - 1;
  }

  function calcTax(taxable, brackets) {
    if (taxable <= 0) return { tax: 0, index: -1, rate: 0, quick: 0 };
    var idx = bracketIndex(taxable, brackets);
    var b = brackets[idx];
    return {
      tax: Math.max(0, taxable * b.rate - b.quick),
      index: idx,
      rate: b.rate,
      quick: b.quick
    };
  }

  /* ---------- 读取专项附加扣除（统一换算为"月"口径） ---------- */
  function readDeductions() {
    var d = {
      child: num(document.getElementById('childCount')) * 2000,       // 子女教育 2000/月/孩
      infant: num(document.getElementById('infantCount')) * 2000,     // 婴幼儿照护 2000/月/孩
      education: 0,       // 继续教育
      medical: 0,         // 大病医疗（年度据实，单列）
      housing: 0,         // 房贷利息 / 住房租金（互斥）
      elder: 0,           // 赡养老人
      details: []
    };

    var edu = checked('education');
    if (edu === 'degree') {
      d.education = 400; // 学历继续教育 400/月
    } else if (edu === 'cert') {
      d.education = 3600 / 12; // 职业资格 3600/年，折 300/月
    }
    if (d.education > 0) {
      d.details.push({ label: edu === 'degree' ? '继续教育（学历）' : '继续教育（职业资格）', value: d.education });
    }

    var house = checked('housing');
    if (house === 'loan') {
      d.housing = 1000;
    } else if (house === 'rent') {
      var rentSel = document.getElementById('rentLevel');
      d.housing = rentSel ? parseFloat(rentSel.value) || 0 : 0;
    }
    if (d.housing > 0) {
      d.details.push({ label: house === 'loan' ? '住房贷款利息' : '住房租金', value: d.housing });
    }

    var elder = checked('elder');
    if (elder === 'only') {
      d.elder = 3000; // 独生子女 3000/月
    } else if (elder === 'shared') {
      var share = num(document.getElementById('elderShare'));
      d.elder = Math.min(share, 1500); // 非独生子女分摊额每人 ≤1500/月
    }
    if (d.elder > 0) {
      d.details.push({ label: elder === 'only' ? '赡养老人（独生子女）' : '赡养老人（分摊）', value: d.elder });
    }

    if (d.child > 0) d.details.push({ label: '子女教育 × ' + num(document.getElementById('childCount')), value: d.child });
    if (d.infant > 0) d.details.push({ label: '婴幼儿照护 × ' + num(document.getElementById('infantCount')), value: d.infant });

    // 大病医疗：年度自付超 15000 部分，据实扣除，最高 80000/年
    var medicalInput = document.getElementById('medicalAmount');
    var medicalSelf = num(medicalInput);
    d.medical = medicalSelf > 15000 ? Math.min(medicalSelf - 15000, 80000) : 0;
    if (d.medical > 0) d.details.push({ label: '大病医疗（年度据实）', value: d.medical / 12, annualOnly: true });

    return d;
  }

  /* ---------- 主计算 ---------- */
  function calculate() {
    var mode = getMode();
    var isMonthly = mode === 'monthly';

    // 收入：月度输入月薪，年度输入年薪
    var incomeInput = document.getElementById('income');
    var income = num(incomeInput);
    var annualIncome = isMonthly ? income * 12 : income;

    // 五险一金个人缴纳
    var siInput = document.getElementById('social');
    var siMonthly = num(siInput);
    if (!isMonthly) siMonthly = siMonthly / 12; // 年度模式输入的是全年额
    var annualSi = siMonthly * 12;

    // 其他扣除（企业年金、商业健康险等）
    var otherInput = document.getElementById('other');
    var otherMonthly = num(otherInput);
    if (!isMonthly) otherMonthly = otherMonthly / 12;
    var annualOther = otherMonthly * 12;

    var d = readDeductions();

    // 月度专项附加扣除合计（不含大病医疗，其为年度据实项）
    var monthlySpecial = d.child + d.infant + d.education + d.housing + d.elder;
    var annualSpecial = monthlySpecial * 12 + d.medical;

    var taxable, result, brackets, threshold, columns;

    if (isMonthly) {
      taxable = Math.max(0, income - MONTHLY_THRESHOLD - siMonthly - otherMonthly - monthlySpecial);
      brackets = MONTHLY_BRACKETS;
      threshold = MONTHLY_THRESHOLD;
      result = calcTax(taxable, brackets);
      columns = {
        income: income,
        threshold: threshold,
        social: siMonthly,
        other: otherMonthly,
        special: monthlySpecial
      };
    } else {
      taxable = Math.max(0, annualIncome - ANNUAL_THRESHOLD - annualSi - annualOther - annualSpecial);
      brackets = ANNUAL_BRACKETS;
      threshold = ANNUAL_THRESHOLD;
      result = calcTax(taxable, brackets);
      columns = {
        income: annualIncome,
        threshold: threshold,
        social: annualSi,
        other: annualOther,
        special: annualSpecial
      };
    }

    var net = columns.income - columns.social - columns.other - result.tax;
    var burden = columns.income > 0 ? (result.tax / columns.income) * 100 : 0;
    var monthlyTax = isMonthly ? result.tax : result.tax / 12;
    var monthlyNet = isMonthly ? net : net / 12;

    render({
      mode: mode,
      isMonthly: isMonthly,
      taxable: taxable,
      result: result,
      brackets: brackets,
      columns: columns,
      net: net,
      burden: burden,
      monthlyTax: monthlyTax,
      monthlyNet: monthlyNet,
      deductions: d,
      monthlySpecial: monthlySpecial,
      annualSpecial: annualSpecial
    });
  }

  /* ---------- 渲染 ---------- */
  function render(m) {
    var periodWord = m.isMonthly ? '月' : '年';
    var unitWord = m.isMonthly ? '月薪' : '年收入';

    setText('resTax', fmt(m.result.tax));
    setText('resPeriod', periodWord);
    setText('resDesc', '按' + unitWord + '口径估算 · 应纳税所得额 ' + fmt(m.taxable) + ' 元');

    setText('statTaxable', fmt(m.taxable) + ' 元');
    setText('statRate', m.result.index < 0 ? '—' : pct(m.result.rate));
    setText('statQuick', m.result.index < 0 ? '—' : fmt(m.result.quick) + ' 元');
    setText('statBurden', m.burden.toFixed(2) + '%');

    setText('statNet', fmt(m.net) + ' 元');
    setText('statAvgTax', fmt(m.monthlyTax) + ' 元/月');
    setText('statAvgNet', fmt(m.monthlyNet) + ' 元/月');
    setText('statAnnualTax', fmt(m.isMonthly ? m.result.tax * 12 : m.result.tax) + ' 元/年');

    // 计算明细
    var rows = [
      { label: '税前' + unitWord, value: fmt(m.columns.income) + ' 元', cls: '' },
      { label: '减：基本减除费用（' + fmt(m.columns.threshold) + ' 元）', value: '−' + fmt(m.columns.threshold) + ' 元', cls: 'breakdown__row--minus' },
      { label: '减：五险一金个人缴纳', value: '−' + fmt(m.columns.social) + ' 元', cls: 'breakdown__row--minus' },
      { label: '减：其他扣除', value: '−' + fmt(m.columns.other) + ' 元', cls: 'breakdown__row--minus' },
      { label: '减：专项附加扣除合计', value: '−' + fmt(m.columns.special) + ' 元', cls: 'breakdown__row--minus' }
    ];
    if (m.result.index < 0) rows.push({ label: '应纳税所得额 ≤ 0，无需缴税', value: '0.00 元', cls: '' });
    else rows.push({ label: '应纳税所得额', value: fmt(m.taxable) + ' 元', cls: '' });
    rows.push({
      label: '应纳税额 = 应纳税所得额 × ' + pct(m.result.rate) + ' − 速算扣除数 ' + fmt(m.result.quick),
      value: fmt(m.result.tax) + ' 元',
      cls: 'breakdown__row--total'
    });
    rows.push({ label: '税后到手', value: fmt(m.net) + ' 元', cls: '' });

    var html = rows.map(function (r) {
      return '<div class="breakdown__row ' + r.cls + '"><span>' + r.label + '</span><span>' + r.value + '</span></div>';
    }).join('');
    document.getElementById('breakdownRows').innerHTML = html;

    // 大病医疗提示
    var medTip = document.getElementById('medicalTip');
    if (medTip) {
      medTip.hidden = !(m.deductions.medical > 0 && m.isMonthly);
    }

    renderRateTable(m.brackets, m.result.index, m.isMonthly);
  }

  function renderRateTable(brackets, activeIndex, isMonthly) {
    var tbody = document.getElementById('rateBody');
    var unit = isMonthly ? '全月' : '全年';
    var html = brackets.map(function (b, i) {
      var range;
      if (i === 0) range = '不超过 ' + fmt(b.cap) + ' 元';
      else if (b.cap === Infinity) {
        var prev = brackets[i - 1].cap;
        range = '超过 ' + fmt(prev) + ' 元';
      } else {
        range = '超过 ' + fmt(brackets[i - 1].cap) + ' 元至 ' + fmt(b.cap) + ' 元';
      }
      return '<tr class="' + (i === activeIndex ? 'is-active' : '') + '">' +
        '<td>' + (i + 1) + '</td>' +
        '<td>' + range + '</td>' +
        '<td>' + pct(b.rate) + '</td>' +
        '<td>' + fmt(b.quick) + '</td>' +
        '</tr>';
    }).join('');
    tbody.innerHTML = html;
    setText('rateUnit', unit);
    document.getElementById('rateCaption').textContent =
      isMonthly
        ? '月度税率表由年度综合所得税率表按 12 个月换算得出，速算扣除数同步换算。'
        : '本表为综合所得年度税率表，适用于年度汇算清缴口径。';
  }

  function setText(id, text) {
    var el = document.getElementById(id);
    if (el) el.textContent = text;
  }

  /* ---------- 事件绑定 ---------- */
  function bind() {
    var form = document.getElementById('calcForm');
    form.addEventListener('input', calculate);
    form.addEventListener('change', calculate);

    document.querySelectorAll('.mode-switch__btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var mode = btn.dataset.mode;
        setModeSelected(mode);
        updateModeLabels(mode === 'monthly');
        calculate();
      });
    });

    // 住房租金档位在选中"租金"时才可用
    var rentSel = document.getElementById('rentLevel');
    function syncRent() {
      if (!rentSel) return;
      var isRent = checked('housing') === 'rent';
      rentSel.disabled = !isRent;
      rentSel.closest('.inline-input').style.opacity = isRent ? '1' : '.5';
    }
    document.querySelectorAll('input[name="housing"]').forEach(function (el) {
      el.addEventListener('change', syncRent);
    });
    syncRent();

    // 赡养老人分摊额仅在选中分摊时可用
    var elderShare = document.getElementById('elderShare');
    function syncElder() {
      if (!elderShare) return;
      var isShared = checked('elder') === 'shared';
      elderShare.disabled = !isShared;
      elderShare.closest('.inline-input').style.opacity = isShared ? '1' : '.5';
    }
    document.querySelectorAll('input[name="elder"]').forEach(function (el) {
      el.addEventListener('change', syncElder);
    });
    syncElder();

    // 重置
    document.getElementById('resetBtn').addEventListener('click', function () {
      form.reset();
      setModeSelected('monthly');
      updateModeLabels(true);
      syncRent();
      syncElder();
      calculate();
      showToast('已恢复默认值');
    });

    // 复制结果
    document.getElementById('copyBtn').addEventListener('click', copyResult);
  }

  function setModeSelected(value) {
    document.querySelectorAll('.mode-switch__btn').forEach(function (btn) {
      btn.setAttribute('aria-pressed', btn.dataset.mode === value ? 'true' : 'false');
    });
  }

  function updateModeLabels(isMonthly) {
    document.getElementById('incomeLabel').textContent = isMonthly ? '月税前工资（含税）' : '全年税前收入（含税）';
    document.getElementById('socialLabel').textContent = isMonthly ? '五险一金 · 个人月缴额' : '五险一金 · 个人全年缴纳额';
    document.getElementById('otherLabel').textContent = isMonthly ? '其他扣除 · 每月金额' : '其他扣除 · 全年金额';
    document.getElementById('incomeUnit').textContent = isMonthly ? '元 / 月' : '元 / 年';
    document.getElementById('socialUnit').textContent = isMonthly ? '元 / 月' : '元 / 年';
    document.getElementById('otherUnit').textContent = isMonthly ? '元 / 月' : '元 / 年';
  }

  function copyResult() {
    var lines = [
      '个人所得税估算结果（' + (getMode() === 'yearly' ? '年度' : '月度') + '口径）',
      '————————————',
      document.getElementById('breakdownRows').innerText,
      '————————————',
      '仅供参考，非正式申报结果。'
    ];
    var text = lines.join('\n');
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(
        function () { showToast('结果已复制'); },
        function () { fallbackCopy(text); }
      );
    } else {
      fallbackCopy(text);
    }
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

  /* ---------- 主题切换（与站点一致，localStorage: zx_theme） ---------- */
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

  /* ---------- 启动 ---------- */
  document.addEventListener('DOMContentLoaded', function () {
    bindTheme();
    bind();
    calculate();
  });
})();
