(() => {
  // ── Send Money Modal ──────────────────────────────────────────────────────
  const modal     = document.getElementById('sendModal');
  const openBtn   = document.getElementById('sendMoneyBtn');
  const closeBtn  = document.getElementById('modalClose');
  const cancelBtn = document.getElementById('cancelBtn');
  const submitBtn = document.getElementById('submitTransferBtn');
  const amtInput  = document.getElementById('f_amount');
  const typeSelect = document.getElementById('f_type');
  const familyWarn = document.getElementById('familyWarning');
  const coolingHint = document.getElementById('coolingHint');

  const COOLING_LABELS = {
    bank_transfer:      '30 minutes (Bank Transfer)',
    card_payment:       '15 minutes (Card Payment)',
    international_wire: '2 hours (International Wire)',
    mobile_payment:     '30 minutes (Mobile Payment)',
    cryptocurrency:     '4 hours (Cryptocurrency)',
  };
  const FAMILY_THRESHOLD = 5000;

  function openModal()  { modal.style.display = 'flex'; document.getElementById('f_recipient')?.focus(); }
  function closeModal() { modal.style.display = 'none'; resetForm(); }

  openBtn?.addEventListener('click', openModal);
  closeBtn?.addEventListener('click', closeModal);
  cancelBtn?.addEventListener('click', closeModal);
  modal?.addEventListener('click', e => { if (e.target === modal) closeModal(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });

  function resetForm() {
    ['f_recipient', 'f_amount', 'f_ref'].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.value = '';
    });
    const t = document.getElementById('f_type');
    if (t) t.selectedIndex = 0;
    if (familyWarn) familyWarn.style.display = 'none';
    updateCoolingHint();
  }

  function updateCoolingHint() {
    const type = typeSelect?.value || 'bank_transfer';
    if (coolingHint) {
      coolingHint.innerHTML = `⏱ RBI cooling period for this transfer type: <strong style="color:var(--accent)">${COOLING_LABELS[type] || '30 minutes'}</strong>`;
    }
    const amt = parseFloat(amtInput?.value || '0');
    if (familyWarn) {
      familyWarn.style.display = amt >= FAMILY_THRESHOLD ? 'block' : 'none';
    }
  }

  typeSelect?.addEventListener('change', updateCoolingHint);
  amtInput?.addEventListener('input', updateCoolingHint);
  updateCoolingHint();

  submitBtn?.addEventListener('click', async () => {
    const recipient = document.getElementById('f_recipient').value.trim();
    const amount    = parseFloat(document.getElementById('f_amount').value);
    const type      = document.getElementById('f_type').value;
    const ref       = document.getElementById('f_ref').value.trim();

    if (!recipient) { alert('Please enter a recipient name.'); return; }
    if (!amount || amount <= 0) { alert('Please enter a valid amount greater than £0.'); return; }

    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner"></span> Submitting…';

    try {
      const res = await fetch('/api/user/transfer', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ recipient, amount, transfer_type: type, reference: ref }),
      });
      if (res.status === 401) { window.location.href = '/login'; return; }
      const data = await res.json();

      if (data.id) {
        closeModal();
        showSuccessBanner(data);
        setTimeout(() => window.location.reload(), 2500);
      } else {
        alert('Something went wrong. Please try again.');
      }
    } catch (err) {
      alert(`Error: ${err.message}`);
    } finally {
      submitBtn.disabled = false;
      submitBtn.innerHTML = `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" style="margin-right:5px;vertical-align:-1px"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>Submit Transfer`;
    }
  });

  function showSuccessBanner(data) {
    const needsFamily = data.requires_family_approval;
    const cooling = data.cooling_minutes;

    const banner = document.createElement('div');
    banner.style.cssText = `
      position:fixed;bottom:24px;left:50%;transform:translateX(-50%);
      background:#0a0a2e;border:1px solid rgba(0,212,200,0.35);border-radius:14px;
      padding:16px 22px;display:flex;align-items:flex-start;gap:14px;
      box-shadow:0 12px 40px rgba(0,0,0,0.6);z-index:2000;min-width:320px;max-width:440px;
      animation:slideUp .3s ease;
    `;
    banner.innerHTML = `
      <div style="width:34px;height:34px;border-radius:50%;background:rgba(0,212,200,0.15);
                  display:flex;align-items:center;justify-content:center;flex-shrink:0;margin-top:2px">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#00d4c8" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
      </div>
      <div style="flex:1">
        <div style="font-weight:700;font-size:0.88rem;color:var(--text);margin-bottom:4px">Transfer submitted — £${parseFloat(data.amount).toFixed(2)}</div>
        <div style="font-size:0.75rem;color:#6b7ab8">⏱ RBI cooling: ${cooling} min hold applied</div>
        ${needsFamily ? `<div style="font-size:0.75rem;color:#f5a623;margin-top:3px">🔐 Awaiting guardian approval</div>` : ''}
      </div>
    `;
    document.body.appendChild(banner);
    setTimeout(() => { banner.style.opacity = '0'; banner.style.transition = 'opacity .5s'; setTimeout(() => banner.remove(), 500); }, 4000);
  }

  // ── Family Approve / Reject ───────────────────────────────────────────────
  window.familyAction = async function(txnId, action) {
    const row = document.getElementById(`fam-row-${txnId}`);
    const btns = row?.querySelectorAll('button');
    if (btns) btns.forEach(b => { b.disabled = true; b.innerHTML = '<span class="spinner"></span>'; });

    try {
      const res = await fetch(`/api/family/${txnId}/${action}`, { method: 'POST' });
      if (res.status === 401) { window.location.href = '/login'; return; }
      const data = await res.json();
      if (data.success) {
        if (row) {
          const color = action === 'approve' ? 'rgba(16,185,129,0.12)' : 'rgba(239,68,68,0.12)';
          const label = action === 'approve' ? '✓ Approved' : '✕ Rejected';
          const textColor = action === 'approve' ? '#6ee7b7' : '#fca5a5';
          row.innerHTML = `
            <div style="display:flex;align-items:center;gap:10px;padding:4px 0">
              <span style="font-weight:700;font-size:0.85rem;color:${textColor}">${label}</span>
              <span style="font-size:0.75rem;color:var(--text-muted)">Transfer ${txnId}</span>
            </div>`;
          row.style.background = color;
          row.style.borderColor = action === 'approve' ? 'rgba(16,185,129,0.3)' : 'rgba(239,68,68,0.3)';
        }
        setTimeout(() => window.location.reload(), 1500);
      }
    } catch (err) {
      alert(`Error: ${err.message}`);
      if (btns) btns.forEach(b => b.disabled = false);
    }
  };

  // ── Cooling Countdown Timers ──────────────────────────────────────────────
  function updateTimers() {
    document.querySelectorAll('[data-cooling-until]').forEach(el => {
      const until = new Date(el.dataset.coolingUntil.replace(' ', 'T'));
      const now   = new Date();
      const secs  = Math.max(0, Math.floor((until - now) / 1000));
      const mins  = Math.floor(secs / 60);
      const s     = secs % 60;

      if (secs === 0) {
        el.textContent = '✓ Cooling complete';
        el.style.color = 'var(--green)';
      } else if (el.classList.contains('cooling-timer')) {
        el.textContent = `⏱ Cooling: ${mins}m ${s}s remaining`;
      } else {
        const prefix = el.textContent.includes('cooldown') ? '⏱' : '⏱ Cooling:';
        el.textContent = `${prefix} ${mins}m ${s}s left`;
      }
    });
  }

  updateTimers();
  setInterval(updateTimers, 1000);
})();
