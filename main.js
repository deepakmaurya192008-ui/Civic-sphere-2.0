// Small, beginner-friendly interactions for CivicSphere.
document.addEventListener('DOMContentLoaded', function () {
  // Mobile navigation
  const menuToggle = document.querySelector('[data-menu-toggle]');
  const navigation = document.querySelector('[data-nav]');
  if (menuToggle && navigation) {
    menuToggle.addEventListener('click', function () {
      const isOpen = navigation.classList.toggle('open');
      menuToggle.setAttribute('aria-expanded', String(isOpen));
      menuToggle.setAttribute('aria-label', isOpen ? 'Close navigation' : 'Open navigation');
    });
  }

  // Certificate search and filter
  const searchInput = document.querySelector('#certificate-search');
  const certificateCards = Array.from(document.querySelectorAll('[data-search]'));
  const emptyState = document.querySelector('#empty-state');
  if (searchInput && certificateCards.length) {
    searchInput.addEventListener('input', function () {
      const query = searchInput.value.trim().toLowerCase();
      let visibleCount = 0;
      certificateCards.forEach(function (card) {
        const matches = card.dataset.search.includes(query);
        card.hidden = !matches;
        if (matches) visibleCount += 1;
      });
      if (emptyState) emptyState.hidden = visibleCount !== 0;
    });
  }

  // Password visibility toggle on sign-in and registration pages
  const passwordToggle = document.querySelector('[data-password-toggle]');
  const passwordInput = document.querySelector('#password');
  if (passwordToggle && passwordInput) {
    passwordToggle.addEventListener('click', function () {
      const shouldShow = passwordInput.type === 'password';
      passwordInput.type = shouldShow ? 'text' : 'password';
      passwordToggle.textContent = shouldShow ? 'Hide' : 'Show';
      passwordToggle.setAttribute('aria-label', shouldShow ? 'Hide password' : 'Show password');
    });
  }

  // Dismiss feedback messages
  document.querySelectorAll('[data-dismiss]').forEach(function (button) {
    button.addEventListener('click', function () {
      const message = button.closest('.flash');
      if (message) message.remove();
    });
  });
});
