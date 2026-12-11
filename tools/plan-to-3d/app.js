/* من صورة البلان لمجسّم ثلاثي الأبعاد — أداة داخل المتصفح، بدون سيرفر وبدون رفع. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var FT = 0.3048;
  var S = {
    img: null, iw: 0, ih: 0,
    ppm: 0,                       // بكسل لكل متر بعد المعايرة
    view: { s: 1, ox: 0, oy: 0 },
    mode: 'pan',
    walls: [],                    // {x1,y1,x2,y2,t} الإحداثيات ببكسل الصورة، t سماكة بالبكسل
    floor: [],                    // {x,y}
    det: [],                      // اقتراحات آلية
    calib: null,                  // {x1,y1,x2,y2}
    pending: null,                // أول نقطة للرسم
    cursor: null,
    drag: null,
    sample: false
  };
  var plan = $('plan'), pctx = plan.getContext('2d');
  var dpr = Math.min(2, window.devicePixelRatio || 1);
  var cssW = 900, cssH = 620;

  function fmt(n, d) {
    if (!isFinite(n)) return '—';
    return n.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
  }
  function status(t) { var el = $('status'); if (el) el.textContent = t; }
  function dist(a, b) { return Math.hypot(b.x - a.x, b.y - a.y); }

  /* ---------- حجم اللوحة ---------- */
  function sizePlan() {
    var wrap = plan.parentElement;
    cssW = Math.max(320, wrap.clientWidth);
    var aspect = S.iw ? (S.ih / S.iw) : 0.69;
    cssH = Math.round(Math.min(Math.max(cssW * aspect, 240), 620));
    plan.style.height = cssH + 'px';
    plan.width = Math.round(cssW * dpr);
    plan.height = Math.round(cssH * dpr);
    draw();
  }
  function fitView() {
    if (!S.iw) { S.view = { s: 1, ox: 0, oy: 0 }; return; }
    var s = Math.min(cssW / S.iw, cssH / S.ih) * 0.97;
    S.view = { s: s, ox: (cssW - S.iw * s) / 2, oy: (cssH - S.ih * s) / 2 };
  }
  function toImg(ev) {
    var r = plan.getBoundingClientRect();
    var sx = (ev.clientX - r.left), sy = (ev.clientY - r.top);
    return { x: (sx - S.view.ox) / S.view.s, y: (sy - S.view.oy) / S.view.s };
  }

  /* ---------- الرسم ---------- */
  function wallQuad(w) {
    var dx = w.x2 - w.x1, dy = w.y2 - w.y1, L = Math.hypot(dx, dy) || 1;
    var nx = -dy / L * w.t / 2, ny = dx / L * w.t / 2;
    return [
      [w.x1 + nx, w.y1 + ny], [w.x2 + nx, w.y2 + ny],
      [w.x2 - nx, w.y2 - ny], [w.x1 - nx, w.y1 - ny]
    ];
  }
  function draw() {
    pctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    pctx.clearRect(0, 0, cssW, cssH);
    pctx.fillStyle = '#0d0d0d';
    pctx.fillRect(0, 0, cssW, cssH);
    if (!S.img) {
      pctx.fillStyle = '#7d7a72';
      pctx.font = '15px Cairo, sans-serif';
      pctx.textAlign = 'center';
      pctx.fillText('اختار صورة بلان أو جرّب المثال عشان تبدأ', cssW / 2, cssH / 2);
      return;
    }
    pctx.save();
    pctx.translate(S.view.ox, S.view.oy);
    pctx.scale(S.view.s, S.view.s);
    pctx.imageSmoothingQuality = 'high';
    pctx.drawImage(S.img, 0, 0);
    var px = 1 / S.view.s;

    // الأرضية
    if (S.floor.length > 1) {
      pctx.beginPath();
      S.floor.forEach(function (p, i) { i ? pctx.lineTo(p.x, p.y) : pctx.moveTo(p.x, p.y); });
      if (S.floor.length > 2) pctx.closePath();
      pctx.fillStyle = 'rgba(122,162,255,.18)';
      pctx.strokeStyle = '#7aa2ff';
      pctx.lineWidth = 2 * px;
      if (S.floor.length > 2) pctx.fill();
      pctx.stroke();
    }
    // الاقتراحات
    pctx.lineWidth = Math.max(1.2, 2.5 * px);
    pctx.strokeStyle = 'rgba(56,214,196,.85)';
    pctx.beginPath();
    S.det.forEach(function (w) { pctx.moveTo(w.x1, w.y1); pctx.lineTo(w.x2, w.y2); });
    pctx.stroke();
    // الحوائط
    S.walls.forEach(function (w) {
      var q = wallQuad(w);
      pctx.beginPath();
      pctx.moveTo(q[0][0], q[0][1]);
      for (var i = 1; i < 4; i++) pctx.lineTo(q[i][0], q[i][1]);
      pctx.closePath();
      pctx.fillStyle = 'rgba(255,210,74,.55)';
      pctx.fill();
      pctx.strokeStyle = '#ffd24a';
      pctx.lineWidth = Math.max(1, 1.6 * px);
      pctx.stroke();
    });
    // خط المعايرة
    if (S.calib) {
      pctx.beginPath();
      pctx.moveTo(S.calib.x1, S.calib.y1);
      pctx.lineTo(S.calib.x2, S.calib.y2);
      pctx.strokeStyle = '#ff6b6b';
      pctx.lineWidth = Math.max(1.5, 3 * px);
      pctx.stroke();
      [S.calib, { x: S.calib.x1, y: S.calib.y1 }, { x: S.calib.x2, y: S.calib.y2 }].forEach(function (p) {
        pctx.beginPath();
        pctx.arc(p.x, p.y, Math.max(3, 6 * px), 0, 6.284);
        pctx.fillStyle = '#ff6b6b';
        pctx.fill();
      });
    }
    // نقطة معلّقة وخط مطاطي
    if (S.pending) {
      pctx.beginPath();
      pctx.arc(S.pending.x, S.pending.y, Math.max(3, 5 * px), 0, 6.284);
      pctx.fillStyle = '#ffd24a';
      pctx.fill();
      if (S.cursor) {
        pctx.beginPath();
        pctx.moveTo(S.pending.x, S.pending.y);
        pctx.lineTo(S.cursor.x, S.cursor.y);
        pctx.setLineDash([6 * px, 4 * px]);
        pctx.strokeStyle = '#ffd24a';
        pctx.lineWidth = Math.max(1, 1.5 * px);
        pctx.stroke();
        pctx.setLineDash([]);
      }
    }
    pctx.restore();
  }

  /* ---------- تحميل الصورة ---------- */
  function loadImageSrc(src, name, isSample) {
    var img = new Image();
    img.onload = function () {
      S.img = img; S.iw = img.naturalWidth; S.ih = img.naturalHeight;
      S.walls = []; S.det = []; S.floor = []; S.calib = null; S.pending = null;
      S.ppm = 0; S.sample = !!isSample;
      $('fileName').textContent = name;
      $('imgInfo').textContent = 'الصورة: ' + S.iw + ' × ' + S.ih + ' بكسل. الصورة بتفضل على جهازك.';
      $('calibInfo').value = 'مش معاير';
      sizePlan(); fitView(); draw(); updateMetrics();
      if (isSample) {
        // مسطرة الرسم المطبوعة على البلان المثال: من 0 لـ 80 قدم
        S.calib = { x1: SAMPLE.x1, y1: SAMPLE.y1, x2: SAMPLE.x2, y2: SAMPLE.y2 };
        $('calibUnit').value = 'ft';
        $('calibValue').value = SAMPLE.feet;
        applyCalib(true);
        setMode('wall');
        runDetect();
        if (S.det.length) {
          S.det.forEach(function (w) { S.walls.push({ x1: w.x1, y1: w.y1, x2: w.x2, y2: w.y2, t: w.t }); });
          S.det = [];
          draw(); updateMetrics(); build3D();
        }
        status('المثال معاير على مسطرة الرسم المطبوعة (0 لـ 80 قدم = ' + fmt(SAMPLE.feet * FT, 2) + ' م)، والحوائط المقترحة متضافة. عدّل أو امسح زي ما تحب.');
      } else {
        setMode('calib');
        status('الصورة جاهزة. دوس على أول وآخر نقطة على بُعد معروف على البلان، واكتب الطول الحقيقي.');
      }
    };
    img.onerror = function () { status('مش قادر أفتح الصورة دي. جرّب PNG أو JPG.'); };
    img.src = src;
  }

  function readFile(f) {
    if (!f) return;
    if (!/^image\//.test(f.type)) { status('الملف لازم يكون صورة (PNG أو JPG أو WEBP).'); return; }
    if (f.size > 30 * 1024 * 1024) { status('الصورة كبيرة أكتر من 30 ميجا.'); return; }
    var u = URL.createObjectURL(f);
    loadImageSrc(u, f.name + ' — ' + Math.max(1, Math.round(f.size / 1024)) + ' ك.ب', false);
  }

  /* ---------- المعايرة ---------- */
  function calibMeters() {
    var v = parseFloat($('calibValue').value);
    if (!isFinite(v) || v <= 0) return 0;
    return $('calibUnit').value === 'ft' ? v * FT : v;
  }
  function applyCalib(silent) {
    if (!S.calib) return;
    var m = calibMeters();
    var px = dist({ x: S.calib.x1, y: S.calib.y1 }, { x: S.calib.x2, y: S.calib.y2 });
    if (!(m > 0) || !(px > 1)) {
      if (!silent) status('اكتب الطول الحقيقي لخط المعايرة الأول (متر أو قدم).');
      return;
    }
    S.ppm = px / m;
    $('calibInfo').value = 'معاير: ' + fmt(S.ppm, 1) + ' بكسل/م';
    updateMetrics(); build3D();
    if (!silent) status('تمت المعايرة على ' + fmt(m, 2) + ' م. كل الأرقام بقت بالمتر.');
  }

  /* ---------- الأوضاع ---------- */
  var MODES = {
    pan: 'وضع «تحريك الصورة»: اسحب بإصبعك أو بالماوس، وبعجلة الماوس بتزوّم.',
    calib: 'وضع «معايرة»: دوس على أول نقطة وآخر نقطة على بُعد معروف، بعدين اكتب الطول الحقيقي.',
    wall: 'وضع «رسم حوائط»: دوس على أول الحائط وآخره. السماكة من الخانة فوق.',
    floor: 'وضع «أرضية»: دوس على أركان الأرضية واحد ورا التاني، والمضلّع بيتقفل لوحده من ٣ نقط.',
    erase: 'وضع «مسح»: دوس على أي حائط عشان تشيله.'
  };
  function setMode(m) {
    S.mode = m; S.pending = null; S.cursor = null;
    Array.prototype.forEach.call(document.querySelectorAll('.p3d-mode'), function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-mode') === m ? 'true' : 'false');
    });
    plan.style.cursor = m === 'pan' ? 'grab' : 'crosshair';
    $('modeHint').textContent = MODES[m] || '';
    draw();
  }

  /* ---------- عمليات الحوائط ---------- */
  function thicknessPx() {
    var cm = parseFloat($('wallT').value) || 0;
    if (!S.ppm) return Math.max(2, cm);
    return Math.max(1, cm / 100 * S.ppm);
  }
  function addWall(x1, y1, x2, y2, tpx) {
    if (Math.hypot(x2 - x1, y2 - y1) < 3) return;
    S.walls.push({ x1: x1, y1: y1, x2: x2, y2: y2, t: tpx || thicknessPx() });
    draw(); updateMetrics(); build3D();
  }
  function snapPoint(p) {
    var tol = 12 / (S.view.s || 1), best = null, bd = tol;
    S.walls.forEach(function (w) {
      [[w.x1, w.y1], [w.x2, w.y2]].forEach(function (q) {
        var d = Math.hypot(p.x - q[0], p.y - q[1]);
        if (d < bd) { bd = d; best = { x: q[0], y: q[1] }; }
      });
    });
    if (best) return best;
    if (!$('ortho').checked || !S.pending) return p;
    var dx = Math.abs(p.x - S.pending.x), dy = Math.abs(p.y - S.pending.y);
    return dx >= dy ? { x: p.x, y: S.pending.y } : { x: S.pending.x, y: p.y };
  }
  function eraseAt(p) {
    var best = -1, bd = 14 / S.view.s;
    S.walls.forEach(function (w, i) {
      var dx = w.x2 - w.x1, dy = w.y2 - w.y1, L2 = dx * dx + dy * dy || 1;
      var t = ((p.x - w.x1) * dx + (p.y - w.y1) * dy) / L2;
      t = Math.max(0, Math.min(1, t));
      var d = Math.hypot(p.x - (w.x1 + t * dx), p.y - (w.y1 + t * dy));
      if (d < bd) { bd = d; best = i; }
    });
    if (best >= 0) {
      S.walls.splice(best, 1);
      draw(); updateMetrics(); build3D();
      status('اتمسح حائط. فاضل ' + S.walls.length + ' حائط.');
    } else status('مفيش حائط قريب من النقطة دي.');
  }

  /* ---------- الأرقام ---------- */
  function updateMetrics() {
    var m = { count: S.walls.length, len: 0, vol: 0, area: 0, floorA: 0, slabV: 0 };
    var h = parseFloat($('wallH').value) || 0;
    var slab = (parseFloat($('slab').value) || 0) / 100;
    if (S.ppm) {
      S.walls.forEach(function (w) {
        var L = dist({ x: w.x1, y: w.y1 }, { x: w.x2, y: w.y2 }) / S.ppm;
        m.len += L; m.area += 2 * L * h; m.vol += L * (w.t / S.ppm) * h;
      });
      if (S.floor.length > 2) {
        var a = 0;
        for (var i = 0; i < S.floor.length; i++) {
          var p = S.floor[i], q = S.floor[(i + 1) % S.floor.length];
          a += p.x * q.y - q.x * p.y;
        }
        m.floorA = Math.abs(a / 2) / (S.ppm * S.ppm);
        m.slabV = m.floorA * slab;
      }
    }
    $('rCount').textContent = String(m.count);
    $('rLen').textContent = S.ppm ? fmt(m.len, 2) + ' م' : '—';
    $('rArea').textContent = S.ppm ? fmt(m.area, 1) + ' م²' : '—';
    $('rVol').textContent = S.ppm ? fmt(m.vol, 2) + ' م³' : '—';
    $('rFloorA').textContent = S.ppm && m.floorA ? fmt(m.floorA, 1) + ' م²' : '—';
    $('rSlabV').textContent = S.ppm && m.slabV ? fmt(m.slabV, 2) + ' م³' : '—';
    $('rScale').textContent = S.ppm ? fmt(S.ppm, 1) + ' بكسل/م' : 'مش معاير';
  }

  /* ---------- أحداث اللوحة ---------- */
  plan.addEventListener('pointerdown', function (ev) {
    if (!S.img) return;
    var p = toImg(ev);
    if (S.mode === 'pan') {
      S.drag = { x: ev.clientX, y: ev.clientY, ox: S.view.ox, oy: S.view.oy };
      plan.style.cursor = 'grabbing';
      try { plan.setPointerCapture(ev.pointerId); } catch (e) {}
      return;
    }
    if (S.mode === 'calib') {
      if (!S.pending) { S.pending = p; status('دوس على النقطة التانية لخط المعايرة.'); }
      else {
        S.calib = { x1: S.pending.x, y1: S.pending.y, x2: p.x, y2: p.y };
        S.pending = null;
        var px = dist({ x: S.calib.x1, y: S.calib.y1 }, { x: S.calib.x2, y: S.calib.y2 });
        status('خط المعايرة طوله ' + Math.round(px) + ' بكسل. اكتب الطول الحقيقي فوق.');
        applyCalib(false);
      }
      draw(); return;
    }
    if (S.mode === 'wall') {
      if (!S.ppm) { status('عاير المقاس الأول عشان الأرقام تطلع بالمتر.'); return; }
      if (!S.pending) { S.pending = p; }
      else {
        var q = snapPoint(p);
        addWall(S.pending.x, S.pending.y, q.x, q.y);
        S.pending = null;
        status('اتضاف حائط. الإجمالي ' + S.walls.length + ' حائط، ' + fmt(metricsLen(), 2) + ' م.');
      }
      draw(); return;
    }
    if (S.mode === 'floor') {
      S.floor.push(p);
      draw(); updateMetrics(); build3D();
      status(S.floor.length > 2 ? 'الأرضية اتقفلت على ' + S.floor.length + ' ركن. مساحتها فوق.' : 'كمّل أركان الأرضية.');
      return;
    }
    if (S.mode === 'erase') { eraseAt(p); return; }
  });
  function metricsLen() {
    if (!S.ppm) return 0;
    return S.walls.reduce(function (a, w) { return a + dist({ x: w.x1, y: w.y1 }, { x: w.x2, y: w.y2 }) / S.ppm; }, 0);
  }
  plan.addEventListener('pointermove', function (ev) {
    if (!S.img) return;
    if (S.drag) {
      S.view.ox = S.drag.ox + (ev.clientX - S.drag.x);
      S.view.oy = S.drag.oy + (ev.clientY - S.drag.y);
      draw(); return;
    }
    S.cursor = snapPoint(toImg(ev));
    if (S.pending) draw();
  });
  plan.addEventListener('pointerup', function () {
    if (S.drag) { S.drag = null; plan.style.cursor = 'grab'; }
  });
  plan.addEventListener('pointerleave', function () { S.cursor = null; S.drag = null; draw(); });
  plan.addEventListener('wheel', function (ev) {
    if (!S.img) return;
    ev.preventDefault();
    var r = plan.getBoundingClientRect();
    var mx = ev.clientX - r.left, my = ev.clientY - r.top;
    var k = Math.exp(-ev.deltaY * 0.0015);
    var ns = Math.min(8, Math.max(0.1, S.view.s * k));
    k = ns / S.view.s;
    S.view.ox = mx - (mx - S.view.ox) * k;
    S.view.oy = my - (my - S.view.oy) * k;
    S.view.s = ns;
    draw();
  }, { passive: false });

  /* ---------- الاقتراح الآلي ---------- */
  function scanBands(dark, w, h, transposed, minThick, minLen) {
    var W = transposed ? h : w, H = transposed ? w : h;
    function on(x, y) { return transposed ? dark[x * w + y] : dark[y * w + x]; }
    var active = [], done = [], y, x;
    for (y = 0; y < H; y++) {
      var runs = [], i;
      x = 0;
      while (x < W) {
        if (on(x, y)) { var s = x; while (x < W && on(x, y)) x++; if (x - s >= minLen) runs.push([s, x - 1]); }
        else x++;
      }
      var used = [];
      for (i = 0; i < runs.length; i++) used.push(false);
      var keep = [];
      for (i = 0; i < active.length; i++) {
        var b = active[i], hit = -1, j;
        for (j = 0; j < runs.length; j++) {
          if (used[j]) continue;
          var ov = Math.min(b[1], runs[j][1]) - Math.max(b[0], runs[j][0]);
          if (ov >= 0.6 * Math.min(b[1] - b[0], runs[j][1] - runs[j][0])) { hit = j; break; }
        }
        if (hit >= 0) {
          used[hit] = true;
          b[0] = Math.min(b[0], runs[hit][0]);
          b[1] = Math.max(b[1], runs[hit][1]);
          b[3] = y; keep.push(b);
        } else done.push(b);
      }
      for (j = 0; j < runs.length; j++) if (!used[j]) keep.push([runs[j][0], runs[j][1], y, y]);
      active = keep;
    }
    for (y = 0; y < active.length; y++) done.push(active[y]);
    var out = [];
    for (y = 0; y < done.length; y++) {
      var q = done[y], t = q[3] - q[2] + 1;
      if (t < minThick) continue;
      var cy = (q[2] + q[3]) / 2;
      if (transposed) out.push({ x1: cy, y1: q[0], x2: cy, y2: q[1], t: t });
      else out.push({ x1: q[0], y1: cy, x2: q[1], y2: cy, t: t });
    }
    return out;
  }


  function wallLen(w) { return Math.hypot(w.x2 - w.x1, w.y2 - w.y1); }
  /* ---- تحويل القطع الصغيرة لحوائط كاملة: دمج المتوازي، سماكة من المسافة بين الوشّين، ووصل الأركان ---- */
  function normSeg(w) {
    var h = Math.abs(w.y2 - w.y1) <= Math.abs(w.x2 - w.x1);
    return h
      ? { ax: 'h', a: Math.min(w.x1, w.x2), b: Math.max(w.x1, w.x2), c: (w.y1 + w.y2) / 2, t: w.t }
      : { ax: 'v', a: Math.min(w.y1, w.y2), b: Math.max(w.y1, w.y2), c: (w.x1 + w.x2) / 2, t: w.t };
  }
  function toWall(s) {
    return s.ax === 'h'
      ? { x1: s.a, y1: s.c, x2: s.b, y2: s.c, t: s.t }
      : { x1: s.c, y1: s.a, x2: s.c, y2: s.b, t: s.t };
  }
  function mergeAxis(segs, alignTol, maxGap, maxThick, minThick) {
    if (!segs.length) return [];
    segs.sort(function (p, q) { return p.c - q.c || p.a - q.a; });
    var groups = [], i, g = null;
    for (i = 0; i < segs.length; i++) {
      var s = segs[i];
      if (g && s.c - g.cmax <= alignTol) { g.items.push(s); g.cmax = s.c; g.n++; }
      else { g = { cmin: s.c, cmax: s.c, n: 1, items: [s] }; groups.push(g); }
    }
    var out = [];
    groups.forEach(function (gr) {
      var spread = gr.cmax - gr.cmin;
      var t = Math.max(gr.items.reduce(function (m, it) { return Math.max(m, it.t); }, 0), spread);
      t = Math.max(minThick, Math.min(maxThick, t));
      var c = (gr.cmin + gr.cmax) / 2;
      gr.items.sort(function (p, q) { return p.a - q.a; });
      var cur = null;
      gr.items.forEach(function (it) {
        if (cur && it.a - cur.b <= maxGap) {
          cur.b = Math.max(cur.b, it.b);
          cur.t = Math.max(cur.t, it.t);
        } else { if (cur) out.push(cur); cur = { ax: it.ax, a: it.a, b: it.b, c: c, t: t }; }
      });
      if (cur) out.push(cur);
    });
    return out;
  }
  function snapEnds(segs, tol) {
    var perp = { h: [], v: [] };
    segs.forEach(function (o) { perp[o.ax].push(o); });
    segs.forEach(function (s) {
      ['a', 'b'].forEach(function (k) {
        var e = s[k], best = null, bd = tol;
        perp[s.ax].forEach(function (o) {
          if (s.c < o.a - tol || s.c > o.b + tol) return;
          var d = Math.abs(o.c - e);
          if (d < bd) { bd = d; best = o; }
        });
        if (best) s[k] = best.c;
      });
      if (s.b < s.a) { var tmp = s.a; s.a = s.b; s.b = tmp; }
    });
    return segs;
  }
  function refineDet(raw, ppm, minLenPx) {
    var maxGap = Math.max(6, 1.5 * ppm);
    var alignTol = Math.max(6, 0.45 * ppm);
    var maxThick = Math.max(8, 0.6 * ppm);
    var minThick = Math.max(2, 0.05 * ppm);
    var snapTol = Math.max(6, 0.35 * ppm);
    var segs = raw.map(normSeg);
    var hs = mergeAxis(segs.filter(function (s) { return s.ax === 'h'; }), alignTol, maxGap, maxThick, minThick);
    var vs = mergeAxis(segs.filter(function (s) { return s.ax === 'v'; }), alignTol, maxGap, maxThick, minThick);
    var all = snapEnds(hs.concat(vs), snapTol);
    all = all.filter(function (s) { return s.b - s.a >= minLenPx; });
    // شيل القطع المعزولة اللي مش بتوصل لأي حائط تاني (بتبان كحطام في المجسّم)
    all = all.filter(function (s) {
      if (s.b - s.a >= 3 * ppm) return true;
      return all.some(function (o) {
        if (o === s || o.ax === s.ax) return false;
        if (s.c < o.a - 0.4 * ppm || s.c > o.b + 0.4 * ppm) return false;
        return Math.abs(o.c - s.a) <= 0.5 * ppm || Math.abs(o.c - s.b) <= 0.5 * ppm;
      });
    });
    return all.map(toWall);
  }

  function runDetect() {
    if (!S.img) { status('حمّل صورة الأول.'); return; }
    if (!S.ppm) { status('عاير المقاس الأول، عشان الاقتراح يحسب الطول والسماكة بالمتر.'); return; }
    var thresh = parseInt($('detThresh').value, 10) || 150;
    var minThickCm = parseFloat($('detThick').value) || 4;
    var minLenM = parseFloat($('detLen').value) || 0.8;
    var maxDim = 1400;
    var k = Math.min(1, maxDim / Math.max(S.iw, S.ih));
    var w = Math.max(1, Math.round(S.iw * k)), h = Math.max(1, Math.round(S.ih * k));
    var cv = document.createElement('canvas');
    cv.width = w; cv.height = h;
    var cx = cv.getContext('2d', { willReadFrequently: true });
    cx.drawImage(S.img, 0, 0, w, h);
    var d, dark = new Uint8Array(w * h), i, o;
    try { d = cx.getImageData(0, 0, w, h).data; }
    catch (e) { status('مش قادر أقرا بكسلات الصورة دي. جرّب صورة تانية.'); return; }
    for (i = 0; i < w * h; i++) {
      o = i * 4;
      dark[i] = (0.299 * d[o] + 0.587 * d[o + 1] + 0.114 * d[o + 2]) < thresh ? 1 : 0;
    }
    var minThick = Math.max(2, Math.round(minThickCm / 100 * S.ppm * k));
    var minLen = Math.max(8, Math.round(minLenM * S.ppm * k));
    var found = scanBands(dark, w, h, false, minThick, minLen)
      .concat(scanBands(dark, w, h, true, minThick, minLen));
    S.det = found.map(function (q) {
      return { x1: q.x1 / k, y1: q.y1 / k, x2: q.x2 / k, y2: q.y2 / k, t: q.t / k };
    });
    S.det = refineDet(S.det, S.ppm, minLen / k);
    $('detInfo').textContent = 'الاقتراح: ' + S.det.length + ' حائط بعد الدمج (حساسية ' + thresh +
      '، أقل سماكة ' + minThickCm + ' سم، أقل طول ' + minLenM + ' م). بيدمج القطع المتقطعة في حائط واحد، وبيقدّر السماكة من المسافة بين وشّي الحائط، وبيوصل الأركان. راجعه قبل ما تضيفه.';
    draw();
    status(S.det.length ? 'لقيت ' + S.det.length + ' حائط مقترح. ضيفهم أو امسحهم.' : 'مفيش حوائط واضحة بالضبط ده. جرّب حساسية أعلى أو ارسم يدوي.');
  }

  /* ---------- المثال الجاهز ---------- */
  // بلان أرضي مطبوع (The Hoo, Lutyens, 1913) — ملك عام — ومسطرته المطبوعة: من 0 لـ 80 قدم.
  var SAMPLE = { src: 'sample-plan.jpg', x1: 452, y1: 1103, x2: 1258, y2: 1103, feet: 80 };

  /* ---------- المجسّم ثلاثي الأبعاد (WebGL) ---------- */
  var W3 = $('view3d'), gl = null, G = {
    prog: null, tri: null, triN: 0, lin: null, linN: 0,
    az: -0.9, el: 0.72, dist: 24, tx: 0, ty: 1.5, tz: 0,
    spin: false, ok: false, span: 20, height: 3
  };
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function norm(a) { var l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
  function persp(fovy, aspect, near, far) {
    var f = 1 / Math.tan(fovy / 2), nf = 1 / (near - far);
    return new Float32Array([f / aspect, 0, 0, 0, 0, f, 0, 0, 0, 0, (far + near) * nf, -1, 0, 0, 2 * far * near * nf, 0]);
  }
  function lookAt(eye, c, up) {
    var z = norm(sub(eye, c)), x = norm(cross(up, z)), y = cross(z, x);
    return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, eye), -dot(y, eye), -dot(z, eye), 1]);
  }
  function mul(a, b) {
    var o = new Float32Array(16), i, j, k, s;
    for (i = 0; i < 4; i++) for (j = 0; j < 4; j++) {
      s = 0;
      for (k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k];
      o[i * 4 + j] = s;
    }
    return o;
  }
  function tri(arr, a, b, c, n, col) {
    arr.push(a[0], a[1], a[2], n[0], n[1], n[2], col[0], col[1], col[2]);
    arr.push(b[0], b[1], b[2], n[0], n[1], n[2], col[0], col[1], col[2]);
    arr.push(c[0], c[1], c[2], n[0], n[1], n[2], col[0], col[1], col[2]);
  }
  function quad(arr, a, b, c, d, n, col) { tri(arr, a, b, c, n, col); tri(arr, a, c, d, n, col); }
  var COL_SIDE = [0.70, 0.67, 0.62], COL_TOP = [0.85, 0.76, 0.50], COL_END = [0.58, 0.55, 0.51], COL_SLAB = [0.52, 0.51, 0.49];

  function pushBox(arr, lines, ax, az, bx, bz, t, h, colS, colT) {
    var dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz) || 1;
    var nx = -dz / L * t / 2, nz = dx / L * t / 2;
    var P = [[ax + nx, az + nz], [bx + nx, bz + nz], [bx - nx, bz - nz], [ax - nx, az - nz]];
    var cx = (ax + bx) / 2, cz = (az + bz) / 2, i, j, e1, e2, mid, n;
    for (i = 0; i < 4; i++) {
      j = (i + 1) % 4;
      e1 = P[i]; e2 = P[j];
      var ex = e2[0] - e1[0], ez = e2[1] - e1[1], el = Math.hypot(ex, ez) || 1;
      n = [ez / el, 0, -ex / el];
      mid = [(e1[0] + e2[0]) / 2 - cx, 0, (e1[1] + e2[1]) / 2 - cz];
      if (dot(n, mid) < 0) n = [-n[0], 0, -n[2]];
      quad(arr,
        [e1[0], h, e1[1]], [e2[0], h, e2[1]], [e2[0], 0, e2[1]], [e1[0], 0, e1[1]],
        n, (i === 1 || i === 3) ? COL_END : colS);
    }
    quad(arr, [P[0][0], h, P[0][1]], [P[1][0], h, P[1][1]], [P[2][0], h, P[2][1]], [P[3][0], h, P[3][1]], [0, 1, 0], colT);
    quad(arr, [P[0][0], 0, P[0][1]], [P[3][0], 0, P[3][1]], [P[2][0], 0, P[2][1]], [P[1][0], 0, P[1][1]], [0, -1, 0], COL_END);
    if (lines) {
      for (i = 0; i < 4; i++) {
        j = (i + 1) % 4;
        lines.push(P[i][0], h, P[i][1], 0, 1, 0, 0.42, 0.40, 0.36, P[j][0], h, P[j][1], 0, 1, 0, 0.42, 0.40, 0.36);
        lines.push(P[i][0], h, P[i][1], 0, 1, 0, 0.42, 0.40, 0.36, P[i][0], 0, P[i][1], 0, 1, 0, 0.42, 0.40, 0.36);
      }
    }
  }
  function earClip(pts) {
    var idx = [], i, n = pts.length;
    for (i = 0; i < n; i++) idx.push(i);
    var out = [], guard = 0;
    function area2(a, b, c) { return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); }
    while (idx.length > 3 && guard++ < 5000) {
      var clipped = false;
      for (i = 0; i < idx.length; i++) {
        var i0 = idx[(i + idx.length - 1) % idx.length], i1 = idx[i], i2 = idx[(i + 1) % idx.length];
        var a = pts[i0], b = pts[i1], c = pts[i2];
        if (area2(a, b, c) <= 0) continue;
        var bad = false, k;
        for (k = 0; k < idx.length; k++) {
          var p = pts[idx[k]];
          if (p === a || p === b || p === c) continue;
          if (area2(a, b, p) >= 0 && area2(b, c, p) >= 0 && area2(c, a, p) >= 0) { bad = true; break; }
        }
        if (bad) continue;
        out.push([a, b, c]);
        idx.splice(i, 1);
        clipped = true;
        break;
      }
      if (!clipped) break;
    }
    if (idx.length === 3) out.push([pts[idx[0]], pts[idx[1]], pts[idx[2]]]);
    return out;
  }
  function build3D() {
    if (!G.ok) return;
    var h = parseFloat($('wallH').value) || 3;
    var slab = (parseFloat($('slab').value) || 0) / 100;
    var ppm = S.ppm || 1, arr = [], lines = [], i;
    var xs = [], zs = [];
    var W = S.walls.map(function (w) {
      return { ax: w.x1 / ppm, az: w.y1 / ppm, bx: w.x2 / ppm, bz: w.y2 / ppm, t: Math.max(0.02, w.t / ppm) };
    });
    W.forEach(function (w) { xs.push(w.ax, w.bx); zs.push(w.az, w.bz); });
    var F = S.floor.map(function (p) { return [p.x / ppm, p.y / ppm]; });
    F.forEach(function (p) { xs.push(p[0]); zs.push(p[1]); });
    if (!xs.length) {
      G.triN = 0; G.linN = 0; G.tri = null; G.lin = null; dirty = true; draw3D(); return;
    }
    var minx = Math.min.apply(null, xs), maxx = Math.max.apply(null, xs);
    var minz = Math.min.apply(null, zs), maxz = Math.max.apply(null, zs);
    var cx = (minx + maxx) / 2, cz = (minz + maxz) / 2;
    W.forEach(function (w) {
      pushBox(arr, lines, w.ax - cx, w.az - cz, w.bx - cx, w.bz - cz, w.t, h, COL_SIDE, COL_TOP);
    });
    if (F.length > 2) {
      var P = F.map(function (p) { return [p[0] - cx, p[1] - cz]; });
      var tris = earClip(P);
      tris.forEach(function (t) {
        tri(arr, [t[0][0], 0, t[0][1]], [t[1][0], 0, t[1][1]], [t[2][0], 0, t[2][1]], [0, 1, 0], COL_SLAB);
        tri(arr, [t[0][0], -slab, t[0][1]], [t[2][0], -slab, t[2][1]], [t[1][0], -slab, t[1][1]], [0, -1, 0], COL_END);
      });
      for (i = 0; i < P.length; i++) {
        var a = P[i], b = P[(i + 1) % P.length];
        var ex = b[0] - a[0], ez = b[1] - a[1], el = Math.hypot(ex, ez) || 1;
        var nn = [ez / el, 0, -ex / el];
        quad(arr, [a[0], 0, a[1]], [b[0], 0, b[1]], [b[0], -slab, b[1]], [a[0], -slab, a[1]], nn, COL_END);
      }
    }
    // شبكة الأرض
    var gx = Math.ceil((maxx - minx) / 2) + 2, gz = Math.ceil((maxz - minz) / 2) + 2;
    var step = Math.max(0.5, Math.round((maxx - minx + maxz - minz) / 40 * 2) / 2);
    var y0 = -slab - 0.005;
    for (i = -gx; i <= gx; i++) {
      lines.push(i * step, y0, -gz * step, 0, 1, 0, 0.16, 0.16, 0.16, i * step, y0, gz * step, 0, 1, 0, 0.16, 0.16, 0.16);
    }
    for (i = -gz; i <= gz; i++) {
      lines.push(-gx * step, y0, i * step, 0, 1, 0, 0.16, 0.16, 0.16, gx * step, y0, i * step, 0, 1, 0, 0.16, 0.16, 0.16);
    }
    G.tri = new Float32Array(arr); G.triN = arr.length / 9;
    G.lin = new Float32Array(lines); G.linN = lines.length / 9;
    dirty = true;
    G.span = Math.max(maxx - minx, maxz - minz, 4);
    G.height = h; G.ty = h / 2;
    G.dist = Math.max(5, G.span * 1.15);
    dirty = true;
    draw3D();
    requestAnimationFrame(draw3D);
  }

  var VS = 'attribute vec3 aP;attribute vec3 aN;attribute vec3 aC;uniform mat4 uVP;uniform float uBias;varying vec3 vN;varying vec3 vC;void main(){vN=aN;vC=aC;vec4 p=uVP*vec4(aP,1.0);p.z-=uBias*p.w;gl_Position=p;}';
  var FS = 'precision mediump float;varying vec3 vN;varying vec3 vC;void main(){vec3 L=normalize(vec3(0.42,0.86,0.38));float d=max(dot(normalize(vN),L),0.0);float s=0.44+0.60*d;gl_FragColor=vec4(vC*s,1.0);}';
  var bufTri, bufLin, uVP, uBias, aP, aN, aC, dirty = true;

  function noWebGL() {
    W3.style.display = 'none';
    var p = document.createElement('p');
    p.className = 'p3d-note';
    p.textContent = 'المتصفح ده مش بيدعم WebGL، فالمجسّم مش هيظهر هنا. الأرقام والتصدير شغالين عادي.';
    W3.parentElement.appendChild(p);
  }
  function shader(type, src) {
    var s = gl.createShader(type);
    gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) return null;
    return s;
  }
  function initGL() {
    try { gl = W3.getContext('webgl', { antialias: true, preserveDrawingBuffer: true }); } catch (e) { gl = null; }
    if (!gl) { noWebGL(); return; }
    var vs = shader(gl.VERTEX_SHADER, VS), fs = shader(gl.FRAGMENT_SHADER, FS);
    if (!vs || !fs) { noWebGL(); return; }
    var prog = gl.createProgram();
    gl.attachShader(prog, vs); gl.attachShader(prog, fs); gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { noWebGL(); return; }
    gl.useProgram(prog);
    aP = gl.getAttribLocation(prog, 'aP'); aN = gl.getAttribLocation(prog, 'aN'); aC = gl.getAttribLocation(prog, 'aC');
    uVP = gl.getUniformLocation(prog, 'uVP'); uBias = gl.getUniformLocation(prog, 'uBias');
    bufTri = gl.createBuffer(); bufLin = gl.createBuffer();
    gl.enable(gl.DEPTH_TEST);
    gl.clearColor(0.05, 0.05, 0.05, 1);
    G.ok = true;
  }
  function size3D() {
    var w = Math.max(280, W3.parentElement.clientWidth);
    var h = Math.min(400, Math.max(250, Math.round(w * 0.44)));
    W3.style.height = h + 'px';
    W3.width = Math.round(w * dpr); W3.height = Math.round(h * dpr);
  }
  function bindAttr(buf, count) {
    if (!count) return;
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    var stride = 9 * 4;
    gl.enableVertexAttribArray(aP); gl.vertexAttribPointer(aP, 3, gl.FLOAT, false, stride, 0);
    gl.enableVertexAttribArray(aN); gl.vertexAttribPointer(aN, 3, gl.FLOAT, false, stride, 12);
    gl.enableVertexAttribArray(aC); gl.vertexAttribPointer(aC, 3, gl.FLOAT, false, stride, 24);
  }
  function draw3D() {
    if (!G.ok) return;
    gl.viewport(0, 0, W3.width, W3.height);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    var aspect = W3.width / Math.max(1, W3.height);
    var proj = persp(45 * Math.PI / 180, aspect, 0.1, 800);
    var eye = [
      G.tx + G.dist * Math.cos(G.el) * Math.sin(G.az),
      G.ty + G.dist * Math.sin(G.el),
      G.tz + G.dist * Math.cos(G.el) * Math.cos(G.az)
    ];
    var vp = mul(proj, lookAt(eye, [G.tx, G.ty, G.tz], [0, 1, 0]));
    gl.uniformMatrix4fv(uVP, false, vp);
    if (dirty) {
      if (G.triN) { gl.bindBuffer(gl.ARRAY_BUFFER, bufTri); gl.bufferData(gl.ARRAY_BUFFER, G.tri, gl.STATIC_DRAW); }
      if (G.linN) { gl.bindBuffer(gl.ARRAY_BUFFER, bufLin); gl.bufferData(gl.ARRAY_BUFFER, G.lin, gl.STATIC_DRAW); }
      dirty = false;
    }
    bindAttr(bufTri, G.triN);
    gl.uniform1f(uBias, 0);
    if (G.triN) gl.drawArrays(gl.TRIANGLES, 0, G.triN);
    bindAttr(bufLin, G.linN);
    gl.uniform1f(uBias, 0.0009);
    if (G.linN) gl.drawArrays(gl.LINES, 0, G.linN);
  }

  /* ---------- التصدير ---------- */
  function download(name, text, mime) {
    var blob = new Blob([text], { type: mime || 'text/plain;charset=utf-8' });
    var u = URL.createObjectURL(blob), a = document.createElement('a');
    a.href = u; a.download = name; document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(u); a.remove(); }, 1500);
  }
  function worldWalls() {
    var ppm = S.ppm || 1, h = parseFloat($('wallH').value) || 3;
    var xs = [], zs = [];
    var W = S.walls.map(function (w) {
      return { ax: w.x1 / ppm, az: w.y1 / ppm, bx: w.x2 / ppm, bz: w.y2 / ppm, t: Math.max(0.02, w.t / ppm) };
    });
    W.forEach(function (w) { xs.push(w.ax, w.bx); zs.push(w.az, w.bz); });
    var F = S.floor.map(function (p) { return [p.x / ppm, p.y / ppm]; });
    F.forEach(function (p) { xs.push(p[0]); zs.push(p[1]); });
    if (!xs.length) return null;
    var cx = (Math.min.apply(null, xs) + Math.max.apply(null, xs)) / 2;
    var cz = (Math.min.apply(null, zs) + Math.max.apply(null, zs)) / 2;
    W.forEach(function (w) { w.ax -= cx; w.bx -= cx; w.az -= cz; w.bz -= cz; });
    F = F.map(function (p) { return [p[0] - cx, p[1] - cz]; });
    return { W: W, F: F, h: h, slab: (parseFloat($('slab').value) || 0) / 100 };
  }
  function corners(w) {
    var dx = w.bx - w.ax, dz = w.bz - w.az, L = Math.hypot(dx, dz) || 1;
    var nx = -dz / L * w.t / 2, nz = dx / L * w.t / 2;
    return [[w.ax + nx, w.az + nz], [w.bx + nx, w.bz + nz], [w.bx - nx, w.bz - nz], [w.ax - nx, w.az - nz]];
  }
  function exportObj() {
    var m = worldWalls();
    if (!m) { status('مفيش حاجة تتصدّر. ارسم حوائط الأول.'); return; }
    var out = ['# Builder Home - plan to 3D massing', '# units: meters'], v = [], f = [], key = {}, n = 0;
    function vid(p) {
      var k = p[0].toFixed(4) + ',' + p[1].toFixed(4) + ',' + p[2].toFixed(4);
      if (key[k] === undefined) { n++; key[k] = n; v.push('v ' + p[0].toFixed(4) + ' ' + p[1].toFixed(4) + ' ' + p[2].toFixed(4)); }
      return key[k];
    }
    function box(w) {
      var c = corners(w), i, j;
      for (i = 0; i < 4; i++) {
        var a = c[i], b = c[(i + 1) % 4];
        var q = [[a[0], 0, a[1]], [b[0], 0, b[1]], [b[0], m.h, b[1]], [a[0], m.h, a[1]]];
        var ids = q.map(vid);
        f.push('f ' + ids[0] + ' ' + ids[1] + ' ' + ids[2] + ' ' + ids[3]);
      }
      var top = c.map(function (p) { return vid([p[0], m.h, p[1]]); });
      f.push('f ' + top[0] + ' ' + top[1] + ' ' + top[2] + ' ' + top[3]);
      var bot = c.map(function (p) { return vid([p[0], 0, p[1]]); });
      f.push('f ' + bot[3] + ' ' + bot[2] + ' ' + bot[1] + ' ' + bot[0]);
    }
    m.W.forEach(function (w) { out.push('g wall'); box(w); });
    if (m.F.length > 2) {
      out.push('g floor');
      var top = m.F.map(function (p) { return vid([p[0], 0, p[1]]); });
      f.push('f ' + top.join(' '));
      var bot = m.F.map(function (p) { return vid([p[0], -m.slab, p[1]]); });
      f.push('f ' + bot.slice().reverse().join(' '));
      for (var i = 0; i < m.F.length; i++) {
        var a = m.F[i], b = m.F[(i + 1) % m.F.length];
        var q = [[a[0], 0, a[1]], [b[0], 0, b[1]], [b[0], -m.slab, b[1]], [a[0], -m.slab, a[1]]];
        var ids = q.map(vid);
        f.push('f ' + ids[0] + ' ' + ids[1] + ' ' + ids[2] + ' ' + ids[3]);
      }
    }
    download('plan-to-3d.obj', out.concat(v, f).join('\n') + '\n', 'model/obj');
    status('اتنزّل OBJ بالحوائط والأرضية بالمتر. يفتح في سكتش أب أو بلندر أو ريفيت.');
  }
  function exportDxf() {
    var m = worldWalls();
    if (!m) { status('مفيش حاجة تتصدّر. ارسم حوائط الأول.'); return; }
    var o = ['0', 'SECTION', '2', 'ENTITIES'];
    function poly(pts, closed) {
      o.push('0', 'POLYLINE', '8', 'WALLS', '66', '1', '70', closed ? '1' : '0');
      pts.forEach(function (p) { o.push('0', 'VERTEX', '8', 'WALLS', '10', p[0].toFixed(4), '20', (-p[1]).toFixed(4)); });
      o.push('0', 'SEQEND');
    }
    m.W.forEach(function (w) { poly(corners(w), true); });
    if (m.F.length > 2) poly(m.F, true);
    o.push('0', 'ENDSEC', '0', 'EOF');
    download('plan-to-3d.dxf', o.join('\r\n') + '\r\n', 'application/dxf');
    status('اتنزّل DXF بمحيط الحوائط والأرضية بالمتر. يفتح في أوتوكاد.');
  }
  function exportJson() {
    var data = { v: 1, ppm: S.ppm, walls: S.walls, floor: S.floor, wallH: parseFloat($('wallH').value) || 3, slab: parseFloat($('slab').value) || 15 };
    download('plan-to-3d.json', JSON.stringify(data), 'application/json');
    status('اتحفظ المشروع. تقدر تفتحه تاني من «فتح مشروع محفوظ» على نفس الصورة.');
  }
  function exportPng() {
    if (!G.ok) { status('المجسّم مش شغال في المتصفح ده.'); return; }
    draw3D();
    var a = document.createElement('a');
    a.href = W3.toDataURL('image/png'); a.download = 'plan-to-3d.png';
    document.body.appendChild(a); a.click(); a.remove();
    status('اتنزّلت صورة المجسّم.');
  }

  /* ---------- التفاعل مع المجسّم ---------- */
  var drag3 = null;
  W3.addEventListener('pointerdown', function (ev) {
    drag3 = { x: ev.clientX, y: ev.clientY, az: G.az, el: G.el };
    try { W3.setPointerCapture(ev.pointerId); } catch (e) {}
    W3.style.cursor = 'grabbing';
  });
  W3.addEventListener('pointermove', function (ev) {
    if (!drag3) return;
    G.az = drag3.az - (ev.clientX - drag3.x) * 0.008;
    G.el = Math.min(1.45, Math.max(0.06, drag3.el + (ev.clientY - drag3.y) * 0.006));
    draw3D();
  });
  W3.addEventListener('pointerup', function () { drag3 = null; W3.style.cursor = 'grab'; });
  W3.addEventListener('wheel', function (ev) {
    ev.preventDefault();
    G.dist = Math.min(600, Math.max(2, G.dist * Math.exp(ev.deltaY * 0.0012)));
    draw3D();
  }, { passive: false });
  var spinReq = null;
  function spinLoop() {
    if (!G.spin) return;
    G.az += 0.008;
    draw3D();
    spinReq = requestAnimationFrame(spinLoop);
  }

  /* ---------- الأزرار ---------- */
  function wire() {
    $('file').addEventListener('change', function () { readFile(this.files && this.files[0]); });
    var dz = $('dropzone');
    dz.addEventListener('dragover', function (e) { e.preventDefault(); dz.classList.add('is-dragover'); });
    dz.addEventListener('dragleave', function () { dz.classList.remove('is-dragover'); });
    dz.addEventListener('drop', function (e) {
      e.preventDefault(); dz.classList.remove('is-dragover');
      if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length) readFile(e.dataTransfer.files[0]);
    });
    $('btnSample').addEventListener('click', function () {
      loadImageSrc(SAMPLE.src, 'بلان مثال (The Hoo — Lutyens 1913، ملك عام)', true);
    });
    $('btnReset').addEventListener('click', function () {
      S.img = null; S.walls = []; S.det = []; S.floor = []; S.calib = null; S.pending = null; S.ppm = 0;
      $('fileName').textContent = 'لم يتم اختيار صورة بعد';
      $('imgInfo').textContent = 'لسه ما فيش صورة. المثال الجاهز ده بلان أرضي مطبوع وفيه مسطرة رسم، فبيتعاير لوحده.';
      $('calibInfo').value = 'مش معاير'; $('calibValue').value = '';
      $('detInfo').textContent = 'لسه ما اشتغلتش.';
      sizePlan(); updateMetrics(); build3D(); setMode('pan');
      status('مسحت الشغل. ابدأ بصورة.');
    });
    Array.prototype.forEach.call(document.querySelectorAll('.p3d-mode'), function (b) {
      b.addEventListener('click', function () { setMode(b.getAttribute('data-mode')); });
    });
    ['calibValue', 'calibUnit'].forEach(function (id) {
      $(id).addEventListener('input', function () { applyCalib(false); });
      $(id).addEventListener('change', function () { applyCalib(false); });
    });
    $('btnUndo').addEventListener('click', function () {
      if (!S.walls.length) { status('مفيش حوائط تشيلها.'); return; }
      S.walls.pop(); draw(); updateMetrics(); build3D(); status('اتشال آخر حائط. فاضل ' + S.walls.length + '.');
    });
    $('btnClearWalls').addEventListener('click', function () {
      S.walls = []; draw(); updateMetrics(); build3D(); status('اتمسحت كل الحوائط.');
    });
    $('btnClearFloor').addEventListener('click', function () {
      S.floor = []; draw(); updateMetrics(); build3D(); status('اتمسحت الأرضية.');
    });
    $('btnDetect').addEventListener('click', runDetect);
    $('btnAddDetected').addEventListener('click', function () {
      if (!S.det.length) { status('مفيش اقتراحات تضيفها. دوس «اقترح الحوائط» الأول.'); return; }
      var n = S.det.length;
      S.det.forEach(function (w) { S.walls.push({ x1: w.x1, y1: w.y1, x2: w.x2, y2: w.y2, t: w.t }); });
      S.det = []; draw(); updateMetrics(); build3D();
      status('اتضاف ' + n + ' حائط من الاقتراح. راجعهم بمسح اللي مش صح.');
    });
    $('btnClearDetected').addEventListener('click', function () {
      S.det = []; draw(); status('اتمسحت الاقتراحات.');
    });
    ['wallH', 'slab'].forEach(function (id) {
      $(id).addEventListener('input', function () { updateMetrics(); build3D(); });
    });
    $('btnIso').addEventListener('click', function () { G.az = -0.9; G.el = 0.72; build3D(); });
    $('btnTop').addEventListener('click', function () { G.az = 0; G.el = 1.44; draw3D(); });
    $('btnFit').addEventListener('click', function () { build3D(); });
    $('btnSpin').addEventListener('click', function () {
      G.spin = !G.spin;
      this.setAttribute('aria-pressed', G.spin ? 'true' : 'false');
      if (G.spin) spinLoop(); else if (spinReq) cancelAnimationFrame(spinReq);
    });
    $('btnObj').addEventListener('click', exportObj);
    $('btnDxf').addEventListener('click', exportDxf);
    $('btnJson').addEventListener('click', exportJson);
    $('btnPng').addEventListener('click', exportPng);
    $('jsonFile').addEventListener('change', function () {
      var f = this.files && this.files[0]; if (!f) return;
      var r = new FileReader();
      r.onload = function () {
        try {
          var d = JSON.parse(r.result);
          if (!d || !d.walls) throw 0;
          S.walls = d.walls || []; S.floor = d.floor || []; S.ppm = d.ppm || 0;
          if (d.wallH) $('wallH').value = d.wallH;
          if (d.slab) $('slab').value = d.slab;
          $('calibInfo').value = S.ppm ? 'معاير: ' + fmt(S.ppm, 1) + ' بكسل/م' : 'مش معاير';
          draw(); updateMetrics(); build3D();
          status('اتفتح المشروع: ' + S.walls.length + ' حائط. حمّل نفس الصورة عشان تشوفها تحتها.');
        } catch (e) { status('الملف مش مشروع صالح للأداة دي.'); }
      };
      r.readAsText(f);
    });
    window.addEventListener('resize', function () { sizePlan(); size3D(); draw3D(); });
  }

  /* ---------- التشغيل ---------- */
  initGL(); size3D(); sizePlan(); wire(); updateMetrics();
  setMode('pan');
  if (/[?&]demo=1/.test(location.search)) {
    setTimeout(function () { $('btnSample').click(); }, 60);
  }
})();
