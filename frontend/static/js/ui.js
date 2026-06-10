/**

 * FraudLens — reusable UI state helpers (loading, alerts, empty, success)

 */

const FraudLensUI = (() => {

  let overlayEl = null;

  let toastContainer = null;



  function ensureOverlay() {

    if (overlayEl) return overlayEl;

    overlayEl = document.createElement('div');

    overlayEl.className = 'loading-overlay';

    overlayEl.setAttribute('role', 'status');

    overlayEl.setAttribute('aria-live', 'polite');

    overlayEl.innerHTML = `

      <div class="spinner-lg" aria-hidden="true"></div>

      <div class="loading-overlay-text">Loading…</div>

    `;

    document.body.appendChild(overlayEl);

    return overlayEl;

  }



  function ensureToastContainer() {

    if (toastContainer) return toastContainer;

    toastContainer = document.createElement('div');

    toastContainer.className = 'toast-container';

    toastContainer.setAttribute('aria-live', 'polite');

    document.body.appendChild(toastContainer);

    return toastContainer;

  }



  function showLoading(message = 'Loading…') {

    const el = ensureOverlay();

    const text = el.querySelector('.loading-overlay-text');

    if (text) text.textContent = message;

    el.classList.add('active');

  }



  function hideLoading() {

    if (overlayEl) overlayEl.classList.remove('active');

  }



  function showToast(message, type = 'info', duration = 4000) {

    const container = ensureToastContainer();

    const toast = document.createElement('div');

    toast.className = `toast toast-${type}`;

    const icons = { success: '✓', error: '✕', warning: '⚠', info: 'ℹ' };

    toast.innerHTML = `<span aria-hidden="true">${icons[type] || 'ℹ'}</span><span>${message}</span>`;

    container.appendChild(toast);

    setTimeout(() => {

      toast.style.opacity = '0';

      toast.style.transition = 'opacity .4s';

      setTimeout(() => toast.remove(), 400);

    }, duration);

  }



  function showAlert(container, message, type = 'error') {

    if (!container) return null;

    const alert = document.createElement('div');

    alert.className = `alert alert-${type}`;

    alert.setAttribute('role', 'alert');

    alert.textContent = message;

    container.prepend(alert);

    return alert;

  }



  function renderEmptyState(container, options = {}) {

    if (!container) return;

    const {

      icon = '📭',

      title = 'No data available',

      text = 'There is nothing to display yet.',

    } = options;

    container.innerHTML = `

      <div class="ui-empty">

        <div class="ui-empty-icon" aria-hidden="true">${icon}</div>

        <div class="ui-empty-title">${title}</div>

        <div class="ui-empty-text">${text}</div>

      </div>

    `;

  }



  return {

    showLoading,

    hideLoading,

    showToast,

    showAlert,

    renderEmptyState,

  };

})();



window.FraudLensUI = FraudLensUI;


