(() => {
  // ── Feature importance bars ───────────────────────────────────────────────
  const fiData = JSON.parse(document.getElementById('fi-data').textContent);
  const fiContainer = document.getElementById('fi-bars');

  const maxAbs = Math.max(...Object.values(fiData).map(Math.abs));

  Object.entries(fiData)
    .sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))
    .forEach(([key, val]) => {
      const pct   = (Math.abs(val) / maxAbs * 100).toFixed(1);
      const isPos = val >= 0;
      const label = key.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
      const sign  = isPos ? '+' : '';

      const row = document.createElement('div');
      row.className = 'fi-row slide-up';
      row.innerHTML = `
        <div class="fi-label" title="${label}">${label}</div>
        <div class="fi-bar-track">
          <div class="fi-bar-fill ${isPos ? 'fi-fill-pos' : 'fi-fill-neg'}"
               style="width:0%" data-target="${pct}"></div>
        </div>
        <div class="fi-val ${isPos ? 'pos' : 'neg'}">${sign}${val.toFixed(3)}</div>
      `;
      fiContainer.appendChild(row);
    });

  setTimeout(() => {
    document.querySelectorAll('.fi-bar-fill[data-target]').forEach(el => {
      el.style.width = el.dataset.target + '%';
      el.style.transition = 'width .65s cubic-bezier(.4,0,.2,1)';
    });
  }, 80);

  // ── Risk gauge ────────────────────────────────────────────────────────────
  const score = parseFloat(document.getElementById('gauge-score').dataset.score);
  const circumference = Math.PI * 80;
  const offset = circumference * (1 - score);

  const fill  = document.getElementById('gauge-fill');
  const label = document.getElementById('gauge-pct-label');
  const color = score >= 0.75 ? '#ef4444' : score >= 0.45 ? '#f59e0b' : '#10b981';
  fill.style.stroke = color;
  fill.style.strokeDasharray  = circumference;
  fill.style.strokeDashoffset = circumference;

  setTimeout(() => {
    fill.style.strokeDashoffset = offset;
    fill.style.transition = 'stroke-dashoffset .9s cubic-bezier(.4,0,.2,1)';
  }, 120);

  let start = 0;
  const target = Math.round(score * 100);
  const step = () => {
    start = Math.min(start + 2, target);
    label.textContent = start + '%';
    if (start < target) requestAnimationFrame(step);
  };
  setTimeout(step, 120);

  // ── Fraud rate bar ────────────────────────────────────────────────────────
  const fraudRate  = parseFloat(document.getElementById('fraud-rate-bar').dataset.rate);
  const fraudColor = fraudRate >= 0.6 ? '#ef4444' : fraudRate >= 0.35 ? '#f59e0b' : '#10b981';
  const fraudFill  = document.getElementById('fraud-rate-fill');
  fraudFill.style.background = fraudColor;
  setTimeout(() => {
    fraudFill.style.width = (fraudRate * 100) + '%';
    fraudFill.style.transition = 'width .7s ease';
  }, 200);

  // ── AI Explanation + RAG Sources ──────────────────────────────────────────
  const txnId        = document.getElementById('txn-id-data').dataset.id;
  const explainBtn   = document.getElementById('explainBtn');
  const explainArea  = document.getElementById('explainArea');
  const explainStatus = document.getElementById('explainStatus');
  const ragSources   = document.getElementById('ragSources');

  function renderMarkdown(text) {
    return text
      .replace(/\*\*(.+?)\*\*/g, '<h4>$1</h4>')
      .split('\n')
      .map(line => line.trim() ? `<p>${line}</p>` : '')
      .join('');
  }

  const CATEGORY_COLORS = {
    'Case Study':            { bg: 'rgba(0,212,200,0.08)',   color: '#00d4c8', border: 'rgba(0,212,200,0.2)' },
    'Pattern Guide':         { bg: 'rgba(139,92,246,0.08)',  color: '#8b5cf6', border: 'rgba(139,92,246,0.2)' },
    'Investigation Playbook':{ bg: 'rgba(245,158,11,0.08)',  color: '#f59e0b', border: 'rgba(245,158,11,0.2)' },
    'Regulatory Guidance':   { bg: 'rgba(239,68,68,0.08)',   color: '#ef4444', border: 'rgba(239,68,68,0.2)' },
  };

  function renderRagSources(docs, query) {
    if (!ragSources || !docs || docs.length === 0) return;

    const items = docs.map(doc => {
      const c = CATEGORY_COLORS[doc.category] || CATEGORY_COLORS['Case Study'];
      const pct = Math.round(doc.similarity * 100);
      const outcomeHtml = doc.outcome
        ? `<span style="font-size:.66rem;padding:2px 7px;border-radius:10px;font-weight:700;
            background:${doc.outcome === 'fraud' ? 'rgba(239,68,68,0.12)' : 'rgba(16,185,129,0.12)'};
            color:${doc.outcome === 'fraud' ? '#fca5a5' : '#6ee7b7'};
            border:1px solid ${doc.outcome === 'fraud' ? 'rgba(239,68,68,0.25)' : 'rgba(16,185,129,0.25)'}">
            ${doc.outcome === 'fraud' ? '⚑ Fraud' : '✓ Legitimate'}</span>`
        : '';
      return `
        <div style="background:var(--bg);border:1px solid var(--border);border-radius:10px;
                    padding:.9rem 1rem;border-left:3px solid ${c.color}">
          <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:8px;margin-bottom:6px">
            <div style="font-size:.82rem;font-weight:700;color:var(--text);line-height:1.3">${doc.title}</div>
            ${outcomeHtml}
          </div>
          <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;flex-wrap:wrap">
            <span style="font-size:.65rem;padding:2px 8px;border-radius:10px;font-weight:700;
                         background:${c.bg};color:${c.color};border:1px solid ${c.border}">${doc.category}</span>
            ${(doc.tags || []).map(t =>
              `<span style="font-size:.62rem;padding:2px 6px;border-radius:10px;
                            background:rgba(0,0,0,0.05);color:var(--text-muted);
                            border:1px solid var(--border)">${t.replace(/_/g,' ')}</span>`
            ).join('')}
            <span style="font-size:.65rem;color:var(--text-muted);margin-left:auto">
              Relevance: <strong style="color:${c.color}">${pct}%</strong>
            </span>
          </div>
          <div style="height:3px;background:rgba(255,255,255,0.06);border-radius:2px;overflow:hidden;margin-bottom:8px">
            <div style="height:100%;width:${pct}%;background:${c.color};border-radius:2px;transition:width .6s ease"></div>
          </div>
          <div style="font-size:.78rem;color:var(--text-muted);line-height:1.6">${doc.excerpt}</div>
        </div>`;
    }).join('');

    ragSources.innerHTML = `
      <div style="border:1px solid rgba(0,212,200,0.15);border-radius:12px;
                  padding:1.1rem 1.3rem;background:rgba(0,212,200,0.02);margin-top:1rem">
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:.8rem;flex-wrap:wrap;gap:8px">
          <div style="display:flex;align-items:center;gap:8px">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#00d4c8" stroke-width="2">
              <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>
            </svg>
            <span style="font-size:.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.7px;color:#00d4c8">
              Knowledge Base Sources (RAG)
            </span>
            <span style="font-size:.65rem;padding:2px 8px;border-radius:10px;
                         background:rgba(0,212,200,0.1);color:#00d4c8;border:1px solid rgba(0,212,200,0.2)">
              ${docs.length} retrieved
            </span>
          </div>
          <span style="font-size:.68rem;color:var(--text-muted)">
            Query: <code style="color:var(--accent);font-size:.68rem">${(query || '').slice(0, 60)}…</code>
          </span>
        </div>
        <div style="display:flex;flex-direction:column;gap:8px">${items}</div>
        <div style="margin-top:.75rem;font-size:.68rem;color:var(--text-muted)">
          Retrieved via TF-IDF cosine similarity over ${25} knowledge-base documents.
          The AI explanation above is grounded in these sources.
        </div>
      </div>`;

    ragSources.classList.add('slide-up');
  }

  explainBtn?.addEventListener('click', async () => {
    explainBtn.disabled = true;
    explainBtn.innerHTML = '<span class="spinner"></span> Generating with RAG…';
    explainStatus.textContent = 'Retrieving knowledge-base context, then asking Groq…';
    explainArea.innerHTML = '';
    if (ragSources) ragSources.innerHTML = '';

    try {
      const res  = await fetch(`/api/explain/${txnId}`, { method: 'POST' });
      if (res.status === 401) { window.location.href = '/login'; return; }
      const data = await res.json();

      explainArea.classList.add('explain-box', 'slide-up');
      explainArea.innerHTML = renderMarkdown(data.explanation);
      explainStatus.textContent = data.error
        ? 'Error — see below.'
        : `Explanation by Groq · grounded in ${(data.retrieved_docs || []).length} knowledge-base sources`;

      explainBtn.textContent = '↺ Regenerate';
      explainBtn.disabled    = false;

      // Render retrieved knowledge-base sources
      renderRagSources(data.retrieved_docs || [], data.rag_query || '');

    } catch (err) {
      explainArea.classList.add('explain-box');
      explainArea.textContent = `Error: ${err.message}. Please refresh and try again.`;
      explainBtn.textContent = '↺ Retry';
      explainBtn.disabled    = false;
      explainStatus.textContent = '';
    }
  });

  // ── Decision buttons ──────────────────────────────────────────────────────
  document.querySelectorAll('.decision-btn').forEach(btn => {
    btn.addEventListener('click', async () => {
      const decision = btn.dataset.decision;
      document.querySelectorAll('.decision-btn').forEach(b => b.disabled = true);
      btn.innerHTML = '<span class="spinner"></span>';

      try {
        const res  = await fetch(`/api/transactions/${txnId}/decision`, {
          method:  'POST',
          headers: { 'Content-Type': 'application/json' },
          body:    JSON.stringify({ decision }),
        });
        const data = await res.json();
        if (data.success) showDecisionConfirmed(decision, data.decided_by);
      } catch {
        document.querySelectorAll('.decision-btn').forEach(b => b.disabled = false);
        btn.textContent = btn.dataset.label;
      }
    });
  });

  function showDecisionConfirmed(decision, by) {
    const labels = {
      legitimate: '✓ Marked as Legitimate',
      suspicious: '⚑ Flagged as Suspicious',
      escalate:   '↑ Escalated to Senior',
    };
    document.getElementById('decisionPanel').innerHTML = `
      <div class="decision-confirmed ${decision} slide-up">
        <div>
          <div style="font-weight:700">${labels[decision]}</div>
          <div class="decision-meta">Recorded by ${by}</div>
        </div>
      </div>`;
  }
})();
