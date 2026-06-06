(() => {
  const search = document.getElementById('searchInput');
  const riskFilter = document.getElementById('riskFilter');
  const statusFilter = document.getElementById('statusFilter');
  const rows = Array.from(document.querySelectorAll('tbody tr[data-risk]'));

  function filterRows() {
    const q = search.value.toLowerCase();
    const risk = riskFilter.value;
    const status = statusFilter.value;

    rows.forEach(row => {
      const text = row.textContent.toLowerCase();
      const rowRisk = row.dataset.risk;
      const rowStatus = row.dataset.status;

      const matchText = !q || text.includes(q);
      const matchRisk = !risk || rowRisk === risk;
      const matchStatus = !status || rowStatus === status;

      row.style.display = matchText && matchRisk && matchStatus ? '' : 'none';
    });
  }

  search?.addEventListener('input', filterRows);
  riskFilter?.addEventListener('change', filterRows);
  statusFilter?.addEventListener('change', filterRows);

  // Animate risk bars on load
  document.querySelectorAll('.risk-mini-fill').forEach(el => {
    const w = el.dataset.width;
    setTimeout(() => { el.style.width = w + '%'; }, 100);
  });
})();
