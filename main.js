/**
 * Kashmir Authenticity Portal — Main JS
 * Global utilities shared across all pages.
 */

// Auto-fill verify code from URL query string (?code=KAP-XXXXX)
document.addEventListener('DOMContentLoaded', () => {
  const params = new URLSearchParams(window.location.search);
  const code = params.get('code');
  const codeInput = document.getElementById('auth-code');
  if (codeInput && code) {
    codeInput.value = code;
    // Trigger verification automatically if code is in URL
    if (typeof verifyProduct === 'function') {
      verifyProduct();
    }
  }
});
