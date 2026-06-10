(() => {
  const rows = Array.from(document.querySelectorAll('tbody tr[data-risk]'));
  let activeTab = document.body.dataset.activeTab || 'all';

  // ── SORTING (timestamp) ──────────────────────────────────────────────────
  const sortSelect = document.getElementById('sortOrder');

  function parseTimestampFromRow(row) {
    const ts = row.dataset.timestamp || row.querySelector('.timestamp')?.textContent || '';
    try { return new Date(ts.replace(' ', 'T')).getTime() || 0; } catch (e) { return 0; }
  }

  function sortRowsByTimestamp(order = 'desc') {
    const tbody = document.querySelector('tbody');
    if (order === 'priority') {
      // Feature #07: Alert Priority Intelligence — sort by risk × amount
      rows.sort((a, b) => {
        const riskA = parseFloat(a.querySelector('.risk-mini-val')?.textContent) || 0;
        const riskB = parseFloat(b.querySelector('.risk-mini-val')?.textContent) || 0;
        const amtA = parseFloat(a.querySelector('.amount')?.textContent?.replace(/[^0-9.]/g,'')) || 0;
        const amtB = parseFloat(b.querySelector('.amount')?.textContent?.replace(/[^0-9.]/g,'')) || 0;
        return (riskB * amtB) - (riskA * amtA);
      });
    } else {
      rows.sort((a, b) => {
        const ta = parseTimestampFromRow(a);
        const tb = parseTimestampFromRow(b);
        return order === 'asc' ? ta - tb : tb - ta;
      });
    }
    rows.forEach(r => tbody.appendChild(r));
  }

  // Format timestamp displays to locale string for readability
  function formatTimestamps() {
    document.querySelectorAll('tbody tr[data-timestamp]').forEach(row => {
      const ts = row.dataset.timestamp;
      if (!ts) return;
      try {
        const d = new Date(ts.replace(' ', 'T'));
        const el = row.querySelector('.timestamp');
        if (el) el.textContent = d.toLocaleString();
      } catch (e) { /* ignore */ }
    });
  }

  // default to most recent first
  sortRowsByTimestamp('desc');
  formatTimestamps();

  sortSelect?.addEventListener('change', () => {
    sortRowsByTimestamp(sortSelect.value || 'desc');
    filterRows();
  });

  // ── DELETE TRANSACTION ──────────────────────────────────────────────────
  window.deleteTransaction = async function(txnId, btn) {
    if (!confirm(`Delete transaction ${txnId}? This cannot be undone.`)) return;
    btn.disabled = true; btn.textContent = 'Deleting...';
    try {
      const res = await fetch(`/api/transactions/${txnId}`, {
        method: 'DELETE',
        credentials: 'same-origin',
        headers: { 'Accept': 'application/json' },
      });
      if (!res.ok) {
        let msg = `Delete failed (status ${res.status})`;
        try {
          const j = await res.json();
          msg = j.detail || j.message || msg;
        } catch (e) {
          try { const txt = await res.text(); if (txt) msg = txt; } catch(e){}
        }
        throw new Error(msg);
      }
      const row = btn.closest('tr');
      if (row) row.remove();
      // refresh stats (best-effort)
      try {
        const sres = await fetch('/api/stats');
        if (sres.ok) {
          const s = await sres.json();
          const map = [['cntTotal','total'], ['cntHigh','high'], ['cntPending','pending'], ['cntCustomer','customer'], ['tabTotal','total'], ['tabHigh','high'], ['tabPending','pending'], ['tabCustomer','customer']];
          map.forEach(([id, key]) => { const el = document.getElementById(id); if (el) el.textContent = s[key]; });
        }
      } catch(e){}
      filterRows();
    } catch (err) {
      if (window.FraudLensUI) FraudLensUI.showToast(err.message || 'Delete failed', 'error');
      else alert(err.message || 'Delete failed');
      btn.disabled = false; btn.textContent = 'Delete';
    }
  };

  // ── NAV TABS ──────────────────────────────────────────────────────────────
  const navTabs  = document.querySelectorAll('.nav-tab');
  const tableTitleEl = document.getElementById('tableTitle');

  const TAB_TITLES = {
    all:      'All Flagged Transactions',
    high:     'High Risk Transactions',
    pending:  'Pending Review',
    customer: 'Customer Transfers',
    decided:  'Decided Transactions',
  };

  navTabs.forEach(tab => {
    tab.addEventListener('click', () => {
      navTabs.forEach(t => t.classList.remove('active'));
      tab.classList.add('active');
      activeTab = tab.dataset.filter;
      if (tableTitleEl) tableTitleEl.textContent = TAB_TITLES[activeTab] || 'Transactions';

      // Reset search/risk/status dropdowns when switching tabs
      const search = document.getElementById('searchInput');
      const riskF  = document.getElementById('riskFilter');
      const statF  = document.getElementById('statusFilter');
      if (search) search.value = '';
      if (riskF)  riskF.value  = '';
      if (statF)  statF.value  = '';

      filterRows();
    });
  });

  // ── FILTERING ─────────────────────────────────────────────────────────────
  const search       = document.getElementById('searchInput');
  const riskFilter   = document.getElementById('riskFilter');
  const statusFilter = document.getElementById('statusFilter');
  const emptyState   = document.getElementById('emptyState');

  function filterRows() {
    const q      = (search?.value || '').toLowerCase();
    const risk   = riskFilter?.value  || '';
    const status = statusFilter?.value || '';

    let visible = 0;
    rows.forEach(row => {
      const matchTab = matchesTab(row, activeTab);
      const matchText   = !q      || row.textContent.toLowerCase().includes(q);
      const matchRisk   = !risk   || row.dataset.risk   === risk;
      const matchStatus = !status || row.dataset.status.startsWith(status);
      const show = matchTab && matchText && matchRisk && matchStatus;
      row.style.display = show ? '' : 'none';
      if (show) visible++;
    });
    if (emptyState) emptyState.style.display = visible === 0 ? 'block' : 'none';
  }

  function matchesTab(row, tab) {
    switch (tab) {
      case 'all':      return true;
      case 'high':     return row.dataset.risk === 'high';
      case 'pending':  return row.dataset.status === 'pending';
      case 'customer': return row.dataset.source === 'customer';
      case 'decided':  return row.dataset.status !== 'pending';
      default:         return true;
    }
  }

  search?.addEventListener('input', filterRows);
  riskFilter?.addEventListener('change', filterRows);
  statusFilter?.addEventListener('change', filterRows);

  window.filterRows = filterRows;
  window._currentFilter = activeTab;

  // Animate risk bars on load
  document.querySelectorAll('.risk-mini-fill').forEach(el => {
    const w = el.dataset.width;
    setTimeout(() => { el.style.width = w + '%'; }, 120);
  });

  // ── MODAL OPEN / CLOSE ────────────────────────────────────────────────────
  const modal     = document.getElementById('simModal');
  const openBtn   = document.getElementById('openSimBtn');
  const closeBtn  = document.getElementById('closeModal');
  const cancelBtn = document.getElementById('cancelModal');

  function openModal()  { modal.style.display = 'flex'; document.body.style.overflow = 'hidden'; }
  function closeModal() { modal.style.display = 'none';  document.body.style.overflow = ''; }

  openBtn?.addEventListener('click', openModal);
  closeBtn?.addEventListener('click', closeModal);
  cancelBtn?.addEventListener('click', closeModal);
  modal?.addEventListener('click', e => { if (e.target === modal) closeModal(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });

  // ── COUNTRY RISK SLIDER ───────────────────────────────────────────────────
  const crSlider = document.getElementById('crSlider');
  const crLabel  = document.getElementById('crLabel');
  crSlider?.addEventListener('input', () => {
    crLabel.textContent = parseFloat(crSlider.value).toFixed(2);
  });

  // ── QUICK-FILL PRESETS ────────────────────────────────────────────────────
  const PRESETS = {
    high: {
      cardholder: 'Alex Novak', amount: 8500, merchant: 'CryptoSwift Exchange',
      merchant_type: 'cryptocurrency', account_age_days: 14, device_age_days: 0,
      credit_score: 590, time_of_day: 3, num_transactions_1h: 12,
      distance_from_home_km: 4200, country_risk_score: 0.82, is_new_beneficiary: true,
    },
    medium: {
      cardholder: 'Jamie Reyes', amount: 1800, merchant: 'LuxeWatch Boutique',
      merchant_type: 'luxury_retail', account_age_days: 90, device_age_days: 7,
      credit_score: 680, time_of_day: 22, num_transactions_1h: 4,
      distance_from_home_km: 850, country_risk_score: 0.42, is_new_beneficiary: false,
    },
    low: {
      cardholder: 'Maria Santos', amount: 120, merchant: 'City Grocery Store',
      merchant_type: 'grocery', account_age_days: 1200, device_age_days: 500,
      credit_score: 780, time_of_day: 11, num_transactions_1h: 1,
      distance_from_home_km: 3, country_risk_score: 0.08, is_new_beneficiary: false,
    },
  };

  function fillForm(preset) {
    const form = document.getElementById('simForm');
    const p    = PRESETS[preset];
    Object.entries(p).forEach(([key, val]) => {
      const el = form.elements[key];
      if (!el) return;
      if (el.type === 'checkbox') el.checked = val;
      else if (el.type === 'range') {
        el.value = val;
        if (crLabel) crLabel.textContent = parseFloat(val).toFixed(2);
      } else {
        el.value = val;
      }
    });
  }

  document.querySelectorAll('.preset-btn').forEach(btn => {
    btn.addEventListener('click', () => fillForm(btn.dataset.preset));
  });

  // ── FORM SUBMIT → POST /api/transactions ──────────────────────────────────
  const form      = document.getElementById('simForm');
  const submitBtn = document.getElementById('simSubmitBtn');
  const errBox    = document.getElementById('simError');

  form?.addEventListener('submit', async e => {
    e.preventDefault();
    errBox.style.display = 'none';
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner"></span> Running model…';

    const data = {
      cardholder:            form.elements.cardholder.value.trim(),
      amount:                parseFloat(form.elements.amount.value),
      merchant:              form.elements.merchant.value.trim(),
      merchant_type:         form.elements.merchant_type.value,
      account_age_days:      parseInt(form.elements.account_age_days.value  || 365),
      device_age_days:       parseInt(form.elements.device_age_days.value   || 180),
      credit_score:          parseInt(form.elements.credit_score.value      || 700),
      time_of_day:           parseInt(form.elements.time_of_day.value       || 12),
      num_transactions_1h:   parseInt(form.elements.num_transactions_1h.value || 1),
      distance_from_home_km: parseFloat(form.elements.distance_from_home_km.value || 0),
      country_risk_score:    parseFloat(form.elements.country_risk_score.value),
      is_new_beneficiary:    form.elements.is_new_beneficiary.checked,
    };

    try {
      const res  = await fetch('/api/transactions', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify(data),
      });
      const json = await res.json();
      if (!res.ok) throw new Error(json.detail || 'Server error');
      window.location = `/transaction/${json.id}`;
    } catch (err) {
      errBox.textContent  = err.message;
      errBox.style.display = 'block';
      submitBtn.disabled  = false;
      submitBtn.textContent = '⚡ Run Fraud Model';
    }
  });
})();

// Poll server for live stats and update counts
(async function pollStats(){
  async function fetchStats(){
    try{
      const res = await fetch('/api/stats');
      if (!res.ok) return null;
      return await res.json();
    }catch(e){ return null; }
  }

  function applyStats(s){
    if (!s) return;
    const map = [
      ['cntTotal','total'], ['cntHigh','high'], ['cntPending','pending'], ['cntCustomer','customer'],
      ['tabTotal','total'], ['tabHigh','high'], ['tabPending','pending'], ['tabCustomer','customer'],
    ];
    map.forEach(([id, key]) => {
      const el = document.getElementById(id);
      if (el) el.textContent = s[key];
    });
    // update stat cards
    const statTotal = document.querySelector('.stat-value.blue'); if (statTotal) statTotal.textContent = s.total;
    const statHigh  = document.querySelector('.stat-value.red');  if (statHigh)  statHigh.textContent  = s.high;
    const statPending = document.querySelector('.stats-grid .stat-value[style]');
    // best-effort update for pending/medium by position
    const statVals = document.querySelectorAll('.stats-grid .stat-value');
    if (statVals && statVals.length >= 4){
      statVals[2].textContent = s.medium;
      statVals[3].textContent = s.pending;
    }
  }

  // initial fetch
  const init = await fetchStats(); applyStats(init);
  setInterval(async ()=>{ const s = await fetchStats(); applyStats(s); }, 5000);
})();

// ── Feature #09: Fraud Pattern Tip Feed ──────────────────────────────────────
(async function loadPatternFeed() {
  try {
    const res = await fetch('/api/pattern-feed');
    if (!res.ok) return;
    const data = await res.json();
    const feedEl = document.getElementById('feedContent');
    if (!feedEl) return;

    const chips = data.feed
      .filter(p => p.pending > 0)
      .slice(0, 5)
      .map(p => {
        const color = p.pending >= 3 ? '#ef4444' : p.pending >= 2 ? '#f59e0b' : '#00d4c8';
        return `<span style="display:inline-flex;align-items:center;gap:4px;padding:3px 10px;border-radius:12px;background:rgba(0,0,0,0.05);border:1px solid ${color}30;color:${color};font-weight:700;font-size:.72rem">● ${p.pattern} <span style="opacity:.7">${p.pending}</span></span>`;
      });

    if (chips.length) {
      feedEl.innerHTML = chips.join(' ') +
        (data.high_risk_pending > 0 ? ` <span style="margin-left:8px;color:#ef4444;font-weight:700">🔴 ${data.high_risk_pending} high-risk pending</span>` : '');
    } else {
      feedEl.innerHTML = '<span style="color:var(--green)">\u2713 No pending alerts — all patterns clear</span>';
    }
  } catch (e) {
    const feedEl = document.getElementById('feedContent');
    if (feedEl) feedEl.textContent = 'Feed unavailable';
  }
})();
