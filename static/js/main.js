/**
 * JAI MALHAR — Construction Site Management System
 * main.js  (clean — 5-module build)
 */

document.addEventListener('DOMContentLoaded', function () {

  // ── Sidebar toggle (mobile) ──────────────────────────────
  const sidebar        = document.getElementById('sidebar');
  const sidebarOverlay = document.getElementById('sidebarOverlay');
  const menuToggle     = document.getElementById('menuToggle');

  function openSidebar () {
    sidebar?.classList.add('open');
    sidebarOverlay?.classList.add('show');
    document.body.style.overflow = 'hidden';
  }
  function closeSidebar () {
    sidebar?.classList.remove('open');
    sidebarOverlay?.classList.remove('show');
    document.body.style.overflow = '';
  }

  menuToggle?.addEventListener('click', function () {
    sidebar?.classList.contains('open') ? closeSidebar() : openSidebar();
  });
  sidebarOverlay?.addEventListener('click', closeSidebar);
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeSidebar();
  });

  // ── User dropdown ────────────────────────────────────────
  const userBtn      = document.getElementById('userMenuBtn');
  const userDropdown = document.getElementById('userDropdown');

  userBtn?.addEventListener('click', function (e) {
    e.stopPropagation();
    userDropdown?.classList.toggle('show');
  });
  document.addEventListener('click', function () {
    userDropdown?.classList.remove('show');
  });

  // ── Toast auto-dismiss ───────────────────────────────────
  function initToasts () {
    document.querySelectorAll('.toast-item').forEach(function (toast) {
      const t = setTimeout(function () { dismissToast(toast); }, 4000);
      toast.querySelector('.toast-close')?.addEventListener('click', function () {
        clearTimeout(t);
        dismissToast(toast);
      });
    });
  }
  function dismissToast (toast) {
    toast.style.transition = 'all 0.3s ease';
    toast.style.transform  = 'translateX(120%)';
    toast.style.opacity    = '0';
    setTimeout(function () { toast.remove(); }, 300);
  }
  initToasts();

  // ── Password toggle ──────────────────────────────────────
  document.querySelectorAll('.password-toggle').forEach(function (btn) {
    btn.addEventListener('click', function () {
      const target = document.getElementById(btn.dataset.target || 'password-field');
      if (!target) return;
      target.type = target.type === 'password' ? 'text' : 'password';
      btn.innerHTML = target.type === 'password'
        ? '<i class="fas fa-eye"></i>'
        : '<i class="fas fa-eye-slash"></i>';
    });
  });

  // ── Confirm delete ───────────────────────────────────────
  document.querySelectorAll('[data-confirm]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      if (!confirm(el.dataset.confirm || 'Are you sure?')) {
        e.preventDefault();
        e.stopPropagation();
      }
    });
  });

  // ── Progress bar animation ───────────────────────────────
  document.querySelectorAll('.progress-bar-custom[data-width]').forEach(function (bar) {
    setTimeout(function () { bar.style.width = bar.dataset.width + '%'; }, 200);
  });

  // ── Show toast programmatically ──────────────────────────
  window.showToast = function (message, type = 'info') {
    const container = document.getElementById('toastContainer');
    if (!container) return;
    const icons = { success: 'fa-check-circle', error: 'fa-times-circle',
                    danger: 'fa-times-circle', warning: 'fa-exclamation-triangle',
                    info: 'fa-info-circle' };
    const toast = document.createElement('div');
    toast.className = `toast-item ${type}`;
    toast.innerHTML = `<i class="fas ${icons[type] || icons.info} toast-icon ${type}"></i>
      <span class="toast-body">${message}</span>
      <button class="toast-close"><i class="fas fa-times"></i></button>`;
    container.appendChild(toast);
    initToasts();
  };

  // ── CSRF helper ──────────────────────────────────────────
  window.getCsrfToken = function () {
    const el = document.querySelector('[name=csrfmiddlewaretoken]');
    return el ? el.value : '';
  };

});
