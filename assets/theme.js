/* المكتب الفني بالعربي — theme behaviour: dark mode, mobile menu, slider,
   "load more" reveals, sidebar tabs, site-index search. ~3KB, no dependencies. */
(function () {
  'use strict';
  var root = document.documentElement;

  /* ---- dark mode (persisted, respects first visit = light) ---- */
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

  /* ---- today's date in the top bar ---- */
  var d = document.getElementById('cmDate');
  if (d) {
    try {
      d.textContent = new Intl.DateTimeFormat('ar-EG', {
        weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'
      }).format(new Date());
    } catch (e) { d.textContent = new Date().toISOString().slice(0, 10); }
  }

  /* ---- mobile menu ---- */
  var burger = document.getElementById('cmBurger');
  var menu = document.getElementById('cmMenu');
  if (burger && menu) {
    burger.addEventListener('click', function () {
      var open = menu.classList.toggle('open');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    /* on small screens a tap on a parent item opens its dropdown instead of navigating */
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

  /* ---- "load more" reveals (articles listing + home sections) ---- */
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
    if (box.querySelectorAll(selector + '[data-hidden]').length === 0) {
      btn.setAttribute('data-hidden', '1');
    }
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('.cm-more') : null;
    if (!b) return;
    var sel = b.getAttribute('data-target') || '.cm-card';
    var step = parseInt(b.getAttribute('data-step') || '6', 10);
    var scope = b.getAttribute('data-scope') ? document.querySelector(b.getAttribute('data-scope')) : null;
    revealMore(b, sel, step, scope);
  });


  /* ---- home sections: show 2 cards, reveal 4 more per click ---- */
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

  /* ---- sidebar tabs ---- */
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

  /* ---- slider arrows ---- */
  document.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('[data-slider]') : null;
    if (!b) return;
    var sl = document.querySelector(b.getAttribute('data-slider'));
    if (!sl) return;
    var dir = b.getAttribute('data-dir') === 'next' ? 1 : -1;
    var card = sl.firstElementChild;
    var w = card ? card.getBoundingClientRect().width + 16 : sl.clientWidth * 0.5;
    /* RTL: next moves toward the left */
    sl.scrollBy({ left: dir * w, behavior: 'smooth' });
  });

  /* ---- site index filter (?q=) ---- */
  var qi = document.getElementById('cmIndexQ');
  if (qi) {
    var params = new URLSearchParams(location.search);
    var initial = params.get('q') || '';
    if (initial) qi.value = initial;
    var rows = document.querySelectorAll('#cmIndexList li');
    var filter = function () {
      var v = qi.value.trim().toLowerCase();
      var shown = 0;
      rows.forEach(function (li) {
        var hit = !v || li.textContent.toLowerCase().indexOf(v) !== -1;
        li.toggleAttribute('data-hidden', !hit);
        if (hit) shown++;
      });
      var out = document.getElementById('cmIndexCount');
      if (out) out.textContent = shown + ' نتيجة';
    };
    qi.addEventListener('input', filter);
    filter();
  }
})();
