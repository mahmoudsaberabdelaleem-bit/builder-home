/* المكتب الفني بالعربي — theme behaviour: dark mode, mobile menu, slider,
   instant search, list filters, "load more" reveals, sidebar tabs. No deps. */
(function () {
  'use strict';
  var root = document.documentElement;

  /* ---------------------------------------------------------- dark mode */
  try {
    if (localStorage.getItem('cm-theme') === 'dark') root.setAttribute('data-theme', 'dark');
  } catch (e) {}
  function syncDark() {
    var on = root.getAttribute('data-theme') === 'dark';
    var b = document.getElementById('cmDark');
    if (b) {
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.setAttribute('title', on ? 'الوضع النهاري' : 'الوضع الليلي');
    }
  }
  syncDark();
  document.addEventListener('click', function (e) {
    var t = e.target.closest ? e.target.closest('#cmDark') : null;
    if (!t) return;
    var on = root.getAttribute('data-theme') === 'dark';
    if (on) root.removeAttribute('data-theme');
    else root.setAttribute('data-theme', 'dark');
    try { localStorage.setItem('cm-theme', on ? 'light' : 'dark'); } catch (err) {}
    syncDark();
  });

  /* ------------------------------------------------------- today's date */
  var d = document.getElementById('cmDate');
  if (d) {
    try {
      d.textContent = new Intl.DateTimeFormat('ar-EG', {
        weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'
      }).format(new Date());
    } catch (e) { d.textContent = new Date().toISOString().slice(0, 10); }
  }

  /* ------------------------------------- Arabic-aware text normalisation */
  function norm(s) {
    return (s || '').toLowerCase()
      .replace(/[\u064B-\u0652\u0670\u0640]/g, '')   /* tashkeel + tatweel */
      .replace(/[أإآٱ]/g, 'ا')
      .replace(/ى/g, 'ي')
      .replace(/ئ/g, 'ي')
      .replace(/ؤ/g, 'و')
      .replace(/ة/g, 'ه')
      .replace(/[^\w\u0600-\u06FF ]+/g, ' ')
      .replace(/\s+/g, ' ')
      .trim();
  }
  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c];
    });
  }

  /* ------------------------------------------------------- mobile menu */
  var burger = document.getElementById('cmBurger');
  var menu = document.getElementById('cmMenu');
  if (burger && menu) {
    burger.addEventListener('click', function () {
      var open = menu.classList.toggle('open');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    menu.addEventListener('click', function (e) {
      var a = e.target.closest ? e.target.closest('.cm-item>a') : null;
      if (!a || !menu.classList.contains('open')) return;
      var item = a.parentNode;
      if (!item.querySelector('.cm-drop')) return;
      if (window.innerWidth > 860) return;
      e.preventDefault();
      item.classList.toggle('open');
    });
  }

  /* ----------------------------------- header search: instant results */
  var form = document.querySelector('.cm-search');
  if (form) {
    var input = form.querySelector('input[name="q"]');
    var indexUrl = form.getAttribute('data-index');
    var panel = document.createElement('div');
    panel.className = 'cm-results';
    panel.setAttribute('data-hidden', '1');
    form.appendChild(panel);
    var items = null, loading = false, base = null;

    function load() {
      if (items || loading || !indexUrl) return;
      loading = true;
      base = new URL(indexUrl, location.href);
      fetch(base.href)
        .then(function (r) { return r.json(); })
        .then(function (j) { items = j.items || []; loading = false; render(); })
        .catch(function () { loading = false; });
    }
    function render() {
      var q = norm(input.value);
      if (!q || !items) { panel.setAttribute('data-hidden', '1'); return; }
      var words = q.split(' ').filter(Boolean);
      var hits = items.filter(function (it) {
        var hay = norm(it.t + ' ' + (it.c || ''));
        return words.every(function (w) { return hay.indexOf(w) !== -1; });
      }).slice(0, 7);
      panel.innerHTML = hits.length
        ? hits.map(function (h) {
            return '<a href="' + new URL(h.u, base).href + '"><span>' + esc(h.t) + '</span><b>' + esc(h.k || '') + '</b></a>';
          }).join('')
        : '<p class="cm-empty">مفيش نتائج. جرّب كلمة أقصر.</p>';
      panel.removeAttribute('data-hidden');
    }
    input.addEventListener('focus', load);
    input.addEventListener('input', function () { load(); render(); });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { panel.setAttribute('data-hidden', '1'); input.blur(); }
    });
    document.addEventListener('click', function (e) {
      if (!form.contains(e.target)) panel.setAttribute('data-hidden', '1');
    });
  }

  /* ---------------------------------- list filters (articles / index) */
  function bindFilter(inputId, selector, countId, scopeSel) {
    var el = document.getElementById(inputId);
    if (!el) return;
    var scope = scopeSel ? document.querySelector(scopeSel) : document;
    var rows = scope ? scope.querySelectorAll(selector) : [];
    var out = countId ? document.getElementById(countId) : null;
    var apply = function () {
      var words = norm(el.value).split(' ').filter(Boolean);
      var shown = 0;
      rows.forEach(function (r) {
        var hay = norm(r.getAttribute('data-t') || r.textContent);
        var hit = words.every(function (w) { return hay.indexOf(w) !== -1; });
        if (hit) { r.removeAttribute('data-hidden'); shown++; } else { r.setAttribute('data-hidden', '1'); }
      });
      if (out) out.textContent = shown + ' نتيجة';
      if (words.length) {
        var more = document.querySelector('.cm-more');
        if (more) more.setAttribute('data-hidden', '1');
      }
    };
    el.addEventListener('input', apply);
    var params = new URLSearchParams(location.search);
    if (params.get('q')) { el.value = params.get('q'); apply(); }
  }
  bindFilter('cmListFilter', '#cmCards .cm-card', 'cmListCount', '#cmCards');
  bindFilter('cmIndexQ', '#cmIndexList li', 'cmIndexCount', '#cmIndexList');

  /* ------------------------------------------------ "load more" reveals */
  function revealMore(btn, selector, step, scope) {
    var box = scope || document;
    var items = box.querySelectorAll(selector);
    var shown = 0;
    for (var i = 0; i < items.length; i++) if (!items[i].hasAttribute('data-hidden')) shown++;
    var next = shown;
    for (var j = 0; j < items.length && next < shown + step; j++) {
      if (items[j].hasAttribute('data-hidden')) {
        items[j].removeAttribute('data-hidden');
        next++;
      }
    }
    if (box.querySelectorAll(selector + '[data-hidden]').length === 0) btn.setAttribute('data-hidden', '1');
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('.cm-more') : null;
    if (!b) return;
    var sel = b.getAttribute('data-target') || '.cm-card';
    var step = parseInt(b.getAttribute('data-step') || '6', 10);
    var scope = b.getAttribute('data-scope') ? document.querySelector(b.getAttribute('data-scope')) : null;
    revealMore(b, sel, step, scope);
  });

  /* home sections: 2 cards, then 4 more per click */
  document.querySelectorAll('.home-grid').forEach(function (g) {
    var kids = Array.prototype.slice.call(g.children);
    if (kids.length <= 2) return;
    kids.slice(2).forEach(function (k) { k.setAttribute('data-hidden', '1'); });
    var wrap = document.createElement('p');
    wrap.className = 'cm-more-wrap';
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'cm-more';
    b.textContent = 'إظهار المزيد';
    b.addEventListener('click', function () {
      var hid = g.querySelectorAll('[data-hidden]');
      for (var i = 0; i < Math.min(4, hid.length); i++) hid[i].removeAttribute('data-hidden');
      if (!g.querySelector('[data-hidden]')) wrap.remove();
    });
    wrap.appendChild(b);
    g.parentNode.insertBefore(wrap, g.nextSibling);
  });

  /* ------------------------------------------------------ sidebar tabs */
  document.addEventListener('click', function (e) {
    var t = e.target.closest ? e.target.closest('.cm-tabbtns button') : null;
    if (!t) return;
    var wrap = t.closest('.cm-tabs');
    if (!wrap) return;
    var name = t.getAttribute('data-tab');
    wrap.querySelectorAll('.cm-tabbtns button').forEach(function (x) {
      x.setAttribute('aria-selected', x === t ? 'true' : 'false');
    });
    wrap.querySelectorAll('.cm-tabpanel').forEach(function (p) {
      p.classList.toggle('on', p.getAttribute('data-panel') === name);
    });
  });

  /* --------------------------------------------------- slider arrows */
  document.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('[data-slider]') : null;
    if (!b) return;
    var sl = document.querySelector(b.getAttribute('data-slider'));
    if (!sl) return;
    var dir = b.getAttribute('data-dir') === 'next' ? 1 : -1;
    var card = sl.firstElementChild;
    var w = card ? card.getBoundingClientRect().width + 16 : sl.clientWidth * 0.5;
    var rtl = getComputedStyle(sl).direction === 'rtl';
    sl.scrollBy({ left: (rtl ? -dir : dir) * w, behavior: 'smooth' });
  });
})();
/* mobile: first tap opens a nav dropdown, second tap follows the link */
(function () {
  var mq = window.matchMedia('(max-width:900px)');
  document.addEventListener('click', function (e) {
    if (!mq.matches) return;
    var a = e.target.closest ? e.target.closest('.cm-item > a') : null;
    if (!a) return;
    var item = a.parentElement;
    if (!item.querySelector('.cm-drop')) return;
    if (!item.classList.contains('open')) {
      e.preventDefault();
      var open = document.querySelectorAll('.cm-item.open');
      for (var i = 0; i < open.length; i++) { if (open[i] !== item) open[i].classList.remove('open'); }
      item.classList.add('open');
      a.setAttribute('aria-expanded', 'true');
    }
  }, true);
})();
