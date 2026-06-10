/**
 * FraudLens — shared platform UI (collapsibles, tabs, evidence cards)
 */
const FraudLensPlatform = (() => {
  function initCollapsibles() {
    document.querySelectorAll('.platform-section-toggle').forEach(btn => {
      btn.addEventListener('click', () => {
        const section = btn.closest('.platform-section');
        const expanded = btn.getAttribute('aria-expanded') === 'true';
        btn.setAttribute('aria-expanded', String(!expanded));
        section?.classList.toggle('collapsed', expanded);
      });
    });
  }

  function initEvidenceTabs(container) {
    const root = container || document;
    root.querySelectorAll('[data-evidence-tabs]').forEach(wrap => {
      const tabs = wrap.querySelectorAll('.evidence-tab');
      const panels = wrap.querySelectorAll('.evidence-tab-panel');
      tabs.forEach(tab => {
        tab.addEventListener('click', () => {
          const id = tab.dataset.tab;
          tabs.forEach(t => { t.classList.remove('active'); t.setAttribute('aria-selected', 'false'); });
          panels.forEach(p => p.classList.remove('active'));
          tab.classList.add('active');
          tab.setAttribute('aria-selected', 'true');
          const panel = wrap.querySelector(`[data-panel="${id}"]`);
          if (panel) panel.classList.add('active');
        });
      });
    });
  }

  function initEvidenceCards(container) {
    const root = container || document;
    root.querySelectorAll('.evidence-card-header').forEach(header => {
      header.addEventListener('click', () => {
        header.closest('.evidence-card')?.classList.toggle('expanded');
      });
      header.addEventListener('keydown', e => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          header.closest('.evidence-card')?.classList.toggle('expanded');
        }
      });
    });
  }

  function initKbCategoryTabs() {
    const tabs = document.querySelectorAll('.kb-cat-tab');
    const catFilter = document.getElementById('encyCatFilter');
    if (!tabs.length) return;
    tabs.forEach(tab => {
      tab.addEventListener('click', () => {
        tabs.forEach(t => t.classList.remove('active'));
        tab.classList.add('active');
        const cat = tab.dataset.category || '';
        if (catFilter) {
          catFilter.value = cat;
          catFilter.dispatchEvent(new Event('change'));
        }
      });
    });
  }

  function showProcessing(id, message) {
    const el = document.getElementById(id);
    if (!el) return;
    el.innerHTML = `<span class="spinner" aria-hidden="true"></span><span>${message}</span>`;
    el.classList.add('active');
    el.setAttribute('role', 'status');
  }

  function hideProcessing(id) {
    const el = document.getElementById(id);
    if (el) el.classList.remove('active');
  }

  function renderEvidenceCard({ title, type, score, summary, category }) {
    const scoreHtml = score != null
      ? `<span class="evidence-score">${Math.round(score * 100)}% match</span>` : '';
    return `
      <div class="evidence-card" tabindex="0">
        <div class="evidence-card-header" role="button" aria-expanded="false" tabindex="0">
          <div>
            <div class="evidence-card-title">${title}</div>
            <div class="evidence-card-meta">
              <span>${type || 'Document'}</span>
              ${category ? `<span>· ${category}</span>` : ''}
              ${scoreHtml}
            </div>
          </div>
          <span aria-hidden="true" style="color:var(--text-muted);font-size:.75rem">▼</span>
        </div>
        <div class="evidence-card-body">${summary || 'Evidence summary will appear when retrieval completes.'}</div>
      </div>`;
  }

  function init() {
    initCollapsibles();
    initEvidenceTabs();
    initEvidenceCards();
    initKbCategoryTabs();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

  return { init, showProcessing, hideProcessing, renderEvidenceCard, initEvidenceCards };
})();

window.FraudLensPlatform = FraudLensPlatform;
