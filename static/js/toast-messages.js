(function () {
  const dataEl = document.getElementById('djangoMessagesJson');
  const container = document.getElementById('toastMessagesContainer');
  if (!dataEl || !container || typeof bootstrap === 'undefined') return;

  let messages;
  try {
    messages = JSON.parse(dataEl.textContent);
  } catch (e) {
    return;
  }

  if (!Array.isArray(messages) || !messages.length) return;

  const tagMap = { error: 'danger', debug: 'secondary' };
  const titles = {
    success: 'Success',
    danger: 'Error',
    warning: 'Warning',
    info: 'Info',
    secondary: 'Notice',
  };
  const icons = {
    success: 'fa-check-circle',
    danger: 'fa-exclamation-circle',
    warning: 'fa-exclamation-triangle',
    info: 'fa-info-circle',
    secondary: 'fa-bell',
  };

  function normalizeTag(tags) {
    const parts = (tags || 'info').split(' ').filter(Boolean);
    const primary = parts.find((tag) => tag !== 'debug') || 'info';
    return tagMap[primary] || primary;
  }

  messages.forEach(function (msg, index) {
    const type = normalizeTag(msg.tags);
    const toast = document.createElement('div');
    toast.className = 'toast rh-toast rh-toast--' + type;
    toast.setAttribute('role', 'alert');
    toast.setAttribute('aria-live', 'assertive');
    toast.setAttribute('aria-atomic', 'true');

    const title = titles[type] || 'Notice';
    const icon = icons[type] || icons.info;
    const text = document.createElement('div');
    text.textContent = msg.text || '';

    toast.innerHTML =
      '<div class="toast-header">' +
      '<i class="fas ' + icon + ' rh-toast__icon me-2"></i>' +
      '<strong class="me-auto">' + title + '</strong>' +
      '<button type="button" class="btn-close" data-bs-dismiss="toast" aria-label="Close"></button>' +
      '</div>';

    const body = document.createElement('div');
    body.className = 'toast-body';
    body.appendChild(text);
    toast.appendChild(body);

    container.appendChild(toast);

    const bsToast = new bootstrap.Toast(toast, { delay: 5000, autohide: true });
    window.setTimeout(function () {
      bsToast.show();
    }, index * 180);
  });
})();
