(() => {
  const modal      = document.getElementById('sendModal');
  const openBtn    = document.getElementById('sendMoneyBtn');
  const closeBtn   = document.getElementById('modalClose');
  const cancelBtn  = document.getElementById('cancelBtn');
  const submitBtn  = document.getElementById('submitTransferBtn');

  function openModal()  { modal.style.display = 'flex'; document.getElementById('f_recipient').focus(); }
  function closeModal() { modal.style.display = 'none'; resetForm(); }

  openBtn?.addEventListener('click', openModal);
  closeBtn?.addEventListener('click', closeModal);
  cancelBtn?.addEventListener('click', closeModal);
  modal?.addEventListener('click', e => { if (e.target === modal) closeModal(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });

  function resetForm() {
    ['f_recipient','f_amount','f_ref'].forEach(id => { const el = document.getElementById(id); if (el) el.value = ''; });
    const t = document.getElementById('f_type');
    if (t) t.selectedIndex = 0;
  }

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
        setTimeout(() => window.location.reload(), 2200);
      } else {
        alert('Something went wrong. Please try again.');
      }
    } catch (err) {
      alert(`Error: ${err.message}`);
    } finally {
      submitBtn.disabled = false;
      submitBtn.innerHTML = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" style="margin-right:5px;vertical-align:-1px"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>Submit Transfer';
    }
  });

  function showSuccessBanner(data) {
    const banner = document.createElement('div');
    banner.style.cssText = `
      position:fixed;bottom:24px;left:50%;transform:translateX(-50%);
      background:#0f1a30;border:1px solid rgba(16,185,129,0.4);border-radius:12px;
      padding:14px 20px;display:flex;align-items:center;gap:12px;
      box-shadow:0 8px 32px rgba(0,0,0,0.5);z-index:2000;min-width:300px;
      animation:slideUp .3s ease;
    `;
    banner.innerHTML = `
      <div style="width:32px;height:32px;border-radius:50%;background:rgba(16,185,129,0.15);
                  display:flex;align-items:center;justify-content:center;flex-shrink:0">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
      </div>
      <div>
        <div style="font-weight:700;font-size:0.88rem;color:#fff">Transfer submitted</div>
        <div style="font-size:0.75rem;color:#9ca3af;margin-top:2px">
          £${parseFloat(data.amount).toFixed(2)} is under review (ref: ${data.id})
        </div>
      </div>
    `;
    document.body.appendChild(banner);
    setTimeout(() => banner.remove(), 3000);
  }
})();
