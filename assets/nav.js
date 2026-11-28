(function () {
  var nav = document.querySelector('.site-nav');
  if (!nav) return;

  var toggle = nav.querySelector('.site-nav-toggle');
  var links = nav.querySelector('.site-nav-links');

  if (toggle && links && !toggle.dataset.navBound) {
    toggle.dataset.navBound = '1';

    function closeMenu() {
      links.classList.remove('open');
      toggle.setAttribute('aria-expanded', 'false');
    }

    toggle.addEventListener('click', function () {
      var open = links.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });

    links.querySelectorAll('a').forEach(function (a) {
      a.addEventListener('click', closeMenu);
    });

    document.addEventListener('click', function (e) {
      if (links.classList.contains('open') && !nav.contains(e.target)) {
        closeMenu();
      }
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && links.classList.contains('open')) {
        closeMenu();
        toggle.focus();
      }
    });
  }

  // Highlight active link on inner pages (homepage uses section #hash observer)
  if (links && !nav.querySelector('.site-nav-links a[href^="#"]')) {
    var path = window.location.pathname.replace(/index\.html$/, '');
    var brand = nav.querySelector('.site-nav-brand');
    var homePath = '';
    if (brand && brand.getAttribute('href')) {
      try {
        homePath = new URL(brand.getAttribute('href'), window.location.href).pathname.replace(/index\.html$/, '');
      } catch (err) {}
    }

    var bestMatch = null;
    var bestScore = -1;
    links.querySelectorAll('a[href]').forEach(function (a) {
      var href = a.getAttribute('href');
      if (!href || href.charAt(0) === '#') return;
      try {
        var resolved = new URL(href, window.location.href).pathname.replace(/index\.html$/, '');
        if (resolved === homePath) {
          if (path === resolved && 10000 + resolved.length > bestScore) {
            bestScore = 10000 + resolved.length;
            bestMatch = a;
          }
          return;
        }
        if (path === resolved || (resolved.length > 1 && path.indexOf(resolved) === 0)) {
          var score = path === resolved ? 10000 + resolved.length : resolved.length;
          if (score > bestScore) {
            bestScore = score;
            bestMatch = a;
          }
        }
      } catch (err) {}
    });

    if (bestMatch) {
      bestMatch.classList.add('active');
      bestMatch.setAttribute('aria-current', 'page');
    }
  }
})();
