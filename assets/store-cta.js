/* زر المتجر جوه الحاسبة: يظهر بعد ما المستخدم يخلص أول حساب */
(function () {
  var out = document.getElementById('out');
  var cta = document.getElementById('store-cta');
  if (!out || !cta) return;
  function reveal() {
    if (cta.hidden && out.textContent.replace(/\s+/g, '').length > 10) {
      cta.hidden = false;
    }
  }
  if (window.MutationObserver) {
    new MutationObserver(reveal).observe(out, { childList: true, subtree: true, characterData: true });
  }
  var go = document.getElementById('go');
  if (go) go.addEventListener('click', function () { setTimeout(reveal, 50); });
})();
