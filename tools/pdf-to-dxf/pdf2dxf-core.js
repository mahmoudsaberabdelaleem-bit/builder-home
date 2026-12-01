// pdf2dxf-core.js
// Pure ES module (no DOM). Reads the vector operators of a pdf.js page and builds an entity model,
// then writes a DXF (R2000 / AC1015) text. Runs in the browser and in Node (used by the test harness).
//
// Coordinate rule: output origin = lower-left corner of the page as displayed (after /Rotate and CropBox),
// Y up, 1 PDF point = `unit.factor` drawing units (default: millimetres on paper, factor 25.4/72).
// Nothing is rounded except the number formatting (9 decimals).

const TAU = Math.PI * 2;

export const UNITS = {
  pt: { label: 'PDF points', factor: 1, insunits: 0 },
  mm: { label: 'millimetres (paper size)', factor: 25.4 / 72, insunits: 4 },
  cm: { label: 'centimetres', factor: 2.54 / 72, insunits: 5 },
  m: { label: 'metres', factor: 0.0254 / 72, insunits: 6 },
  in: { label: 'inches', factor: 1 / 72, insunits: 1 },
};

export const DEFAULTS = {
  unit: 'mm',            // key of UNITS
  scale: 1,              // drawing scale denominator: plotted 1:N  => coordinates multiplied by N
  layerMode: 'auto',     // 'auto' (PDF layers, else by colour) | 'single'
  curves: 'arcs',        // 'arcs' (fit true arcs/circles, else exact SPLINE) | 'splines' (every curve exact SPLINE)
  arcTolRel: 5e-4,       // a Bezier is accepted as a circular arc if it stays within this fraction of the radius
  includeFills: true,
  includeText: true,
  includeInvisibleText: false,
  minTextPt: 0.5,        // text shorter than this on the PAPER (PDF points, independent of unit and scale) is dropped and counted; 0 keeps everything
  cropMargin: 1e-6,      // entities fully outside the crop box are dropped
  yieldEvery: 20000,     // units of work (operators / path segments / subpaths) between yields to the UI
};

// ---------- matrix helpers (PDF convention: row vector, [a b c d e f]) ----------
const mul = (m, n) => [
  m[0] * n[0] + m[1] * n[2], m[0] * n[1] + m[1] * n[3],
  m[2] * n[0] + m[3] * n[2], m[2] * n[1] + m[3] * n[3],
  m[4] * n[0] + m[5] * n[2] + n[4], m[4] * n[1] + m[5] * n[3] + n[5],
];
const ap = (m, x, y) => [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]];
const detSqrt = (m) => Math.sqrt(Math.abs(m[0] * m[3] - m[1] * m[2]));

const hypot = Math.hypot;
const STD_LW = [0, 5, 9, 13, 15, 18, 20, 25, 30, 35, 40, 50, 53, 60, 70, 80, 90, 100, 106, 120, 140, 158, 200, 211];

function nearestLW(mm) {
  const v = mm * 100;
  let best = STD_LW[0], bd = Infinity;
  for (const s of STD_LW) { const d = Math.abs(s - v); if (d < bd) { bd = d; best = s; } }
  return best;
}

const toRGB = (a) => {
  if (!a) return null;
  if (a.length === 3) return [a[0] | 0, a[1] | 0, a[2] | 0];
  if (a.length === 1) { const g = Math.round(a[0] <= 1 ? a[0] * 255 : a[0]); return [g, g, g]; }
  if (a.length === 4) { // naive CMYK 0..1
    const [c, m, y, k] = a; return [Math.round(255 * (1 - c) * (1 - k)), Math.round(255 * (1 - m) * (1 - k)), Math.round(255 * (1 - y) * (1 - k))];
  }
  return null;
};
const rgbInt = (c) => (c[0] << 16) | (c[1] << 8) | c[2];
const hex6 = (c) => rgbInt(c).toString(16).padStart(6, '0').toUpperCase();

// pdf.js may deliver colours as '#rrggbb' strings in some versions
function parseColorArgs(a) {
  if (typeof a === 'string' && a[0] === '#') return [parseInt(a.slice(1, 3), 16), parseInt(a.slice(3, 5), 16), parseInt(a.slice(5, 7), 16)];
  if (Array.isArray(a) && typeof a[0] === 'string' && a[0][0] === '#') return parseColorArgs(a[0]);
  return toRGB(a);
}

// ---------- geometry: segments ----------
// seg: {k:'L',a:[x,y],b:[x,y]} | {k:'C',a,c1,c2,b}
function bez(seg, t) {
  const u = 1 - t, [x0, y0] = seg.a, [x1, y1] = seg.c1, [x2, y2] = seg.c2, [x3, y3] = seg.b;
  const w0 = u * u * u, w1 = 3 * u * u * t, w2 = 3 * u * t * t, w3 = t * t * t;
  return [w0 * x0 + w1 * x1 + w2 * x2 + w3 * x3, w0 * y0 + w1 * y1 + w2 * y2 + w3 * y3];
}

function circle3(p, q, r) {
  const ax = p[0], ay = p[1], bx = q[0], by = q[1], cx = r[0], cy = r[1];
  const d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by));
  if (Math.abs(d) < 1e-18) return null;
  const a2 = ax * ax + ay * ay, b2 = bx * bx + by * by, c2 = cx * cx + cy * cy;
  const ux = (a2 * (by - cy) + b2 * (cy - ay) + c2 * (ay - by)) / d;
  const uy = (a2 * (cx - bx) + b2 * (ax - cx) + c2 * (bx - ax)) / d;
  return { cx: ux, cy: uy, r: hypot(ax - ux, ay - uy) };
}

// classify a transformed segment: returns {k:'L'}, {k:'A',...} or {k:'S'}
function classify(seg, opts, stats) {
  if (seg.k === 'L') return seg;
  const { a, c1, c2, b } = seg;
  const chord = hypot(b[0] - a[0], b[1] - a[1]);
  const scale = Math.max(chord, hypot(c1[0] - a[0], c1[1] - a[1]), hypot(c2[0] - b[0], c2[1] - b[1]), 1e-12);
  // straight? both handles on the chord line and inside the chord extent
  if (chord > 1e-12) {
    const dx = (b[0] - a[0]) / chord, dy = (b[1] - a[1]) / chord;
    const dist = (p) => Math.abs((p[0] - a[0]) * dy - (p[1] - a[1]) * dx);
    const proj = (p) => ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / chord;
    const e = Math.max(dist(c1), dist(c2));
    if (e <= 1e-9 * scale + 1e-9 && proj(c1) >= -1e-9 && proj(c1) <= 1 + 1e-9 && proj(c2) >= -1e-9 && proj(c2) <= 1 + 1e-9 && proj(c1) <= proj(c2) + 1e-9) {
      return { k: 'L', a, b, fromCurve: true };
    }
  } else if (hypot(c1[0] - a[0], c1[1] - a[1]) < 1e-9 && hypot(c2[0] - a[0], c2[1] - a[1]) < 1e-9) {
    return { k: 'L', a, b, fromCurve: true };
  }
  if (opts.curves === 'splines') return { k: 'S', seg, a: seg.a, b: seg.b };
  const mid = bez(seg, 0.5);
  const c = circle3(a, mid, b);
  if (!c || !isFinite(c.r) || c.r > 1e9 * scale) return { k: 'S', seg, a: seg.a, b: seg.b };
  let maxErr = 0;
  for (let i = 1; i < 40; i++) {
    const p = bez(seg, i / 40);
    maxErr = Math.max(maxErr, Math.abs(hypot(p[0] - c.cx, p[1] - c.cy) - c.r));
  }
  if (maxErr > opts.arcTolRel * c.r) return { k: 'S', seg, a: seg.a, b: seg.b };
  const cross = (mid[0] - a[0]) * (b[1] - mid[1]) - (mid[1] - a[1]) * (b[0] - mid[0]);
  const ccw = cross > 0;
  const a0 = Math.atan2(a[1] - c.cy, a[0] - c.cx), a1 = Math.atan2(b[1] - c.cy, b[0] - c.cx);
  let sweep = ccw ? a1 - a0 : a0 - a1;
  while (sweep < 0) sweep += TAU;
  while (sweep >= TAU) sweep -= TAU;
  if (sweep > Math.PI * 1.01) return { k: 'S', seg, a: seg.a, b: seg.b };
  stats.arcFit = Math.max(stats.arcFit, maxErr);
  stats.arcFitRel = Math.max(stats.arcFitRel, maxErr / c.r);
  return { k: 'A', a, b, mid, cx: c.cx, cy: c.cy, r: c.r, ccw, sweep, a0, a1 };
}

function kasaFit(pts) {
  // algebraic circle fit (Kasa), pts centred first for conditioning
  let mx = 0, my = 0; for (const p of pts) { mx += p[0]; my += p[1]; } mx /= pts.length; my /= pts.length;
  let suu = 0, suv = 0, svv = 0, suuu = 0, svvv = 0, suvv = 0, svuu = 0;
  for (const p of pts) { const u = p[0] - mx, v = p[1] - my; suu += u * u; suv += u * v; svv += v * v; suuu += u * u * u; svvv += v * v * v; suvv += u * v * v; svuu += v * u * u; }
  const det = suu * svv - suv * suv;
  if (Math.abs(det) < 1e-18) return null;
  const rhs1 = 0.5 * (suuu + suvv), rhs2 = 0.5 * (svvv + svuu);
  const uc = (rhs1 * svv - rhs2 * suv) / det, vc = (rhs2 * suu - rhs1 * suv) / det;
  const cx = uc + mx, cy = vc + my;
  let r = 0; for (const p of pts) r += hypot(p[0] - cx, p[1] - cy); r /= pts.length;
  return { cx, cy, r };
}

const deg = (r) => { let d = (r * 180) / Math.PI; d %= 360; if (d < 0) d += 360; return d; };

// Turn the classified items of one subpath into entities (+ spline entities). `closed` = path closed.
// Returns array of entity geometry objects (without style).
function buildGeometry(items, closed, opts) {
  const out = [];
  let run = [];
  const flush = (isClosedRun) => {
    if (!run.length) return;
    // drop zero-length lines
    const segs = run.filter((s) => !(s.k === 'L' && hypot(s.b[0] - s.a[0], s.b[1] - s.a[1]) === 0));
    run = [];
    if (!segs.length) return;
    if (segs.length === 1 && segs[0].k === 'L') { out.push({ t: 'LINE', a: segs[0].a, b: segs[0].b }); return; }
    if (segs.every((s) => s.k === 'A')) {
      // try to merge into a single circle / arc
      let ok = true;
      for (let i = 1; i < segs.length; i++) {
        if (segs[i].ccw !== segs[0].ccw) { ok = false; break; }
        if (hypot(segs[i].a[0] - segs[i - 1].b[0], segs[i].a[1] - segs[i - 1].b[1]) > 1e-6 * (segs[0].r + 1)) { ok = false; break; }
      }
      if (ok) {
        const pts = [];
        for (const s of segs) { pts.push(s.a, s.mid); } pts.push(segs[segs.length - 1].b);
        const f = segs.length === 1 ? { cx: segs[0].cx, cy: segs[0].cy, r: segs[0].r } : kasaFit(pts);
        const total = segs.reduce((q, s) => q + s.sweep, 0);
        if (f) {
          let err = 0; for (const p of pts) err = Math.max(err, Math.abs(hypot(p[0] - f.cx, p[1] - f.cy) - f.r));
          if (err <= opts.arcTolRel * f.r + 1e-12 && total <= TAU + 1e-3) {
            const closedCircle = Math.abs(total - TAU) < 1e-3 * 1 || (isClosedRun && total > TAU - 1e-3);
            if (closedCircle) { out.push({ t: 'CIRCLE', cx: f.cx, cy: f.cy, r: f.r }); return; }
            const s0 = segs[0], sl = segs[segs.length - 1];
            const aS = Math.atan2(s0.a[1] - f.cy, s0.a[0] - f.cx), aE = Math.atan2(sl.b[1] - f.cy, sl.b[0] - f.cx);
            out.push(s0.ccw ? { t: 'ARC', cx: f.cx, cy: f.cy, r: f.r, a0: deg(aS), a1: deg(aE) } : { t: 'ARC', cx: f.cx, cy: f.cy, r: f.r, a0: deg(aE), a1: deg(aS) });
            return;
          }
        }
      }
      if (segs.length === 1) { const s = segs[0]; out.push(s.ccw ? { t: 'ARC', cx: s.cx, cy: s.cy, r: s.r, a0: deg(s.a0), a1: deg(s.a1) } : { t: 'ARC', cx: s.cx, cy: s.cy, r: s.r, a0: deg(s.a1), a1: deg(s.a0) }); return; }
    }
    // LWPOLYLINE with bulges
    const pts = segs.map((s) => ({ x: s.a[0], y: s.a[1], bulge: s.k === 'A' ? (s.ccw ? 1 : -1) * Math.tan(s.sweep / 4) : 0 }));
    const last = segs[segs.length - 1];
    let isClosed = false;
    const first = segs[0];
    if (hypot(last.b[0] - first.a[0], last.b[1] - first.a[1]) <= 1e-9 * (1 + Math.abs(first.a[0]) + Math.abs(first.a[1]))) isClosed = true;
    if (!isClosed) pts.push({ x: last.b[0], y: last.b[1], bulge: 0 });
    out.push({ t: 'LWPOLYLINE', pts, closed: isClosed });
  };
  for (const it of items) {
    if (it.k === 'S') { flush(false); out.push({ t: 'SPLINE', seg: it.seg }); } else run.push(it);
  }
  flush(closed);
  return out;
}

// ---------- path parsing from pdf.js constructPath ----------
const NARGS = { 13: 2, 14: 2, 15: 6, 16: 4, 17: 4, 18: 0, 19: 4 };

export async function convertPage(page, ctx, userOpts = {}, onProgress = null, cancel = null) {
  const opts = { ...DEFAULTS, ...userOpts };
  const OPS = ctx.OPS;
  const unit = UNITS[opts.unit] || UNITS.mm;
  const k = unit.factor * (opts.scale > 0 ? opts.scale : 1);
  const vp = page.getViewport({ scale: 1 });
  const W = vp.width, H = vp.height;
  const v = vp.transform;
  // user space -> page-visible space with Y up
  const Mbase = [v[0], -v[1], v[2], -v[3], v[4], H - v[5]];
  const Mout = [Mbase[0] * k, Mbase[1] * k, Mbase[2] * k, Mbase[3] * k, Mbase[4] * k, Mbase[5] * k];

  const stats = {
    page: page.pageNumber, rotate: page.rotate, width_pt: W, height_pt: H, view: page.view,
    ops: 0, strokes: 0, fills: 0, imagesPainted: 0, imageCoverage: 0, textItems: 0, textSkippedInvisible: 0,
    outsideCrop: 0, textDroppedTiny: 0, minTextPt: opts.minTextPt, zeroLength: 0, backgroundFillsSkipped: 0, dashPatterns: 0, arcFit: 0, arcFitRel: 0,
    curvesToSpline: 0, hiddenOC: 0,
  };
  const ents = [];
  const layers = new Map(); // name -> count

  const fnArray = [], argsArray = [];
  const ol = await page.getOperatorList();
  const fa = ol.fnArray, aa = ol.argsArray;
  stats.ops = fa.length;

  // graphics state
  let ctm = [1, 0, 0, 1, 0, 0];
  let strokeRGB = [0, 0, 0], fillRGB = [0, 0, 0];
  let lw = 1, dash = null, dashPhase = 0;
  const stack = [];
  const mc = []; // marked-content stack of layer names (or null)
  let subpaths = [];
  let cur = null, curPt = null, startPt = null;
  let textModes = new Set();
  let currentTextMode = 0;
  const curLayerName = () => { for (let i = mc.length - 1; i >= 0; i--) if (mc[i]) return mc[i]; return null; };
  const sanitize = (n) => {
    const s = String(n).replace(/[<>/\\":;?*|=`',\u0000-\u001f]/g, '_').trim().slice(0, 80);
    return s || '0';
  };
  const layerFor = (kind, rgb) => {
    if (opts.layerMode === 'single') return '0';
    const oc = curLayerName();
    if (oc) return sanitize(oc);
    if (kind === 'text') return 'TEXT';
    if (kind === 'fill') return 'FILL_' + hex6(rgb);
    return 'C_' + hex6(rgb);
  };
  const ltCache = new Map();
  const linetypeFor = (d, ph, sc) => {
    if (!d || !d.length) return null;
    let arr = d.map((x) => x * sc);
    if (arr.every((x) => x <= 0)) return null;
    if (arr.length % 2 === 1) arr = arr.concat(arr);
    const key = arr.map((x) => +x.toFixed(6)).join(',');
    if (!ltCache.has(key)) { ltCache.set(key, { name: 'PDF_DASH_' + (ltCache.size + 1), pattern: arr }); stats.dashPatterns = ltCache.size; }
    return ltCache.get(key).name;
  };
  const pageArea = W * H * k * k;
  const inCrop = (bb) => {
    const m = opts.cropMargin, X1 = W * k, Y1 = H * k;
    return !(bb[2] < -m || bb[0] > X1 + m || bb[3] < -m || bb[1] > Y1 + m);
  };
  const emit = (e, layer, rgb, lwmm, lt) => {
    e.layer = layer; e.rgb = rgb; e.lw = lwmm; e.lt = lt;
    ents.push(e);
    layers.set(layer, (layers.get(layer) || 0) + 1);
  };

  const geomBBox = (g) => {
    switch (g.t) {
      case 'LINE': return [Math.min(g.a[0], g.b[0]), Math.min(g.a[1], g.b[1]), Math.max(g.a[0], g.b[0]), Math.max(g.a[1], g.b[1])];
      case 'CIRCLE': case 'ARC': return [g.cx - g.r, g.cy - g.r, g.cx + g.r, g.cy + g.r];
      case 'LWPOLYLINE': { let a = Infinity, b = Infinity, c = -Infinity, d = -Infinity; for (const p of g.pts) { a = Math.min(a, p.x); b = Math.min(b, p.y); c = Math.max(c, p.x); d = Math.max(d, p.y); } return [a, b, c, d]; }
      case 'SPLINE': { const s = g.seg; const P = [s.a, s.c1, s.c2, s.b]; return [Math.min(...P.map((p) => p[0])), Math.min(...P.map((p) => p[1])), Math.max(...P.map((p) => p[0])), Math.max(...P.map((p) => p[1]))]; }
      default: return [0, 0, 0, 0];
    }
  };

  // transform subpath segments to output space
  const T = () => mul(ctm, Mout);
  const xfSub = (sp, m) => sp.segs.map((s) => s.k === 'L'
    ? { k: 'L', a: ap(m, ...s.a), b: ap(m, ...s.b) }
    : { k: 'C', a: ap(m, ...s.a), c1: ap(m, ...s.c1), c2: ap(m, ...s.c2), b: ap(m, ...s.b) });

  let work = 0;
  const tick = async () => {
    if (++work % opts.yieldEvery === 0) {
      if (onProgress) onProgress(Math.min(0.99, progressOp / Math.max(1, fa.length)));
      await new Promise((r) => setTimeout(r, 0));
      if (cancel && cancel()) throw new Error('cancelled');
    }
  };
  let progressOp = 0;
  const paintPath = async (doStroke, doFill, closeFirst, evenodd) => {
    const m = T();
    const sc = detSqrt(m);
    const scPaper = detSqrt(mul(ctm, Mbase)); // paper points per user unit
    const layerStroke = layerFor('stroke', strokeRGB), layerFill = layerFor('fill', fillRGB);
    const lwmm = nearestLW(lw * scPaper * (25.4 / 72));
    const lt = linetypeFor(dash, dashPhase, sc);
    const fillLoops = [];
    for (const sp of subpaths) {
      await tick();
      if (!sp.segs.length) continue;
      const segsT = xfSub(sp, m);
      const closed = sp.closed || closeFirst;
      const items = segsT.map((s) => {
        const c = classify(s, opts, stats);
        if (c.k === 'S') stats.curvesToSpline++;
        return c;
      });
      if (doFill && opts.includeFills) {
        // skip the white page-background rectangle many producers paint first
        const bb = segsT.reduce((q, s) => { for (const p of (s.k === 'L' ? [s.a, s.b] : [s.a, s.c1, s.c2, s.b])) { q[0] = Math.min(q[0], p[0]); q[1] = Math.min(q[1], p[1]); q[2] = Math.max(q[2], p[0]); q[3] = Math.max(q[3], p[1]); } return q; }, [Infinity, Infinity, -Infinity, -Infinity]);
        const isWhite = fillRGB[0] === 255 && fillRGB[1] === 255 && fillRGB[2] === 255;
        const area = (bb[2] - bb[0]) * (bb[3] - bb[1]);
        if (isWhite && area >= 0.9 * pageArea) { stats.backgroundFillsSkipped++; }
        else if (inCrop(bb)) {
          const loopItems = items.filter((it) => !(it.k === 'L' && hypot(it.b[0] - it.a[0], it.b[1] - it.a[1]) === 0));
          if (loopItems.length >= 2 || (loopItems.length === 1 && loopItems[0].k === 'A')) {
            fillLoops.push(loopItems);
          }
        } else stats.outsideCrop++;
      }
      if (doStroke) {
        const geoms = buildGeometry(items, closed, opts);
        for (const g of geoms) {
          const bb = geomBBox(g);
          if (!inCrop(bb)) { stats.outsideCrop++; continue; }
          stats.strokes++;
          emit(g, layerStroke, strokeRGB, lwmm, lt);
        }
        if (!geoms.length) stats.zeroLength++;
      }
    }
    if (fillLoops.length) { stats.fills++; emit({ t: 'HATCH', loops: fillLoops, evenodd }, layerFill, fillRGB, 0, null); }
  };

  // iterate operators
  const N = fa.length;
  for (let i = 0; i < N; i++) {
    await tick();
    progressOp = i;
    const fn = fa[i], a = aa[i];
    switch (fn) {
      case OPS.save: stack.push({ ctm, strokeRGB, fillRGB, lw, dash, dashPhase }); break;
      case OPS.restore: { const s = stack.pop(); if (s) ({ ctm, strokeRGB, fillRGB, lw, dash, dashPhase } = s); break; }
      case OPS.transform: ctm = mul(Array.from(a), ctm); break;
      case OPS.paintFormXObjectBegin:
        stack.push({ ctm, strokeRGB, fillRGB, lw, dash, dashPhase, form: true });
        if (a && a[0]) ctm = mul(Array.from(a[0]), ctm);
        break;
      case OPS.paintFormXObjectEnd: { const s = stack.pop(); if (s) ({ ctm, strokeRGB, fillRGB, lw, dash, dashPhase } = s); break; }
      case OPS.setLineWidth: lw = a[0]; break;
      case OPS.setDash: dash = a[0] && a[0].length ? Array.from(a[0]) : null; dashPhase = a[1] || 0; break;
      case OPS.setGState:
        for (const [key, val] of a[0] || []) {
          if (key === 'LW') lw = val;
          else if (key === 'D') { dash = val[0] && val[0].length ? Array.from(val[0]) : null; dashPhase = val[1] || 0; }
        }
        break;
      case OPS.setStrokeRGBColor: case OPS.setStrokeGray: case OPS.setStrokeCMYKColor: { const c = parseColorArgs(a); if (c) strokeRGB = c; break; }
      case OPS.setFillRGBColor: case OPS.setFillGray: case OPS.setFillCMYKColor: { const c = parseColorArgs(a); if (c) fillRGB = c; break; }
      case OPS.beginMarkedContentProps: {
        let name = null;
        if (a && a[0] === 'OC') {
          const prop = a[1];
          const ids = prop && typeof prop === 'object' ? (prop.type === 'OCMD' && prop.ocgs ? prop.ocgs : [prop.id]) : [prop];
          for (const id of ids) {
            try { const g = ctx.ocConfig && ctx.ocConfig.getGroup(id); if (g && g.name) { name = g.name; break; } } catch (e) { /* ignore */ }
          }
        }
        mc.push(name); break;
      }
      case OPS.beginMarkedContent: mc.push(null); break;
      case OPS.endMarkedContent: mc.pop(); break;
      case OPS.setTextRenderingMode: currentTextMode = a[0]; textModes.add(a[0]); break;
      case OPS.showText: case OPS.showSpacedText: case OPS.nextLineShowText: case OPS.nextLineSetSpacingShowText:
        textModes.add(currentTextMode); break;
      case OPS.paintImageXObject: case OPS.paintInlineImageXObject: case OPS.paintImageMaskXObject:
      case OPS.paintImageXObjectRepeat: case OPS.paintImageMaskXObjectGroup: case OPS.paintImageMaskXObjectRepeat: case OPS.paintJpegXObject: {
        stats.imagesPainted++;
        const m = mul(ctm, Mbase); // unit square -> page points
        const area = Math.abs(m[0] * m[3] - m[1] * m[2]);
        stats.imageCoverage += area / (W * H);
        break;
      }
      case OPS.constructPath: {
        const ops = a[0], co = a[1];
        let ci = 0;
        for (let j = 0; j < ops.length; j++) {
          const o = ops[j];
          if ((j & 1023) === 1023) await tick();
          if (o === OPS.moveTo) { cur = { segs: [], closed: false }; subpaths.push(cur); curPt = [co[ci], co[ci + 1]]; startPt = curPt; ci += 2; }
          else if (o === OPS.lineTo) { if (!cur) { cur = { segs: [], closed: false }; subpaths.push(cur); startPt = curPt = [co[ci], co[ci + 1]]; ci += 2; continue; } const p = [co[ci], co[ci + 1]]; cur.segs.push({ k: 'L', a: curPt, b: p }); curPt = p; ci += 2; }
          else if (o === OPS.curveTo) { const c1 = [co[ci], co[ci + 1]], c2 = [co[ci + 2], co[ci + 3]], p = [co[ci + 4], co[ci + 5]]; cur.segs.push({ k: 'C', a: curPt, c1, c2, b: p }); curPt = p; ci += 6; }
          else if (o === OPS.curveTo2) { const c2 = [co[ci], co[ci + 1]], p = [co[ci + 2], co[ci + 3]]; cur.segs.push({ k: 'C', a: curPt, c1: curPt, c2, b: p }); curPt = p; ci += 4; }
          else if (o === OPS.curveTo3) { const c1 = [co[ci], co[ci + 1]], p = [co[ci + 2], co[ci + 3]]; cur.segs.push({ k: 'C', a: curPt, c1, c2: p, b: p }); curPt = p; ci += 4; }
          else if (o === OPS.closePath) {
            if (cur) { if (hypot(curPt[0] - startPt[0], curPt[1] - startPt[1]) > 0) cur.segs.push({ k: 'L', a: curPt, b: startPt }); cur.closed = true; curPt = startPt; }
          } else if (o === OPS.rectangle) {
            const x = co[ci], y = co[ci + 1], w = co[ci + 2], h = co[ci + 3]; ci += 4;
            const p0 = [x, y], p1 = [x + w, y], p2 = [x + w, y + h], p3 = [x, y + h];
            cur = { segs: [{ k: 'L', a: p0, b: p1 }, { k: 'L', a: p1, b: p2 }, { k: 'L', a: p2, b: p3 }, { k: 'L', a: p3, b: p0 }], closed: true };
            subpaths.push(cur); curPt = p0; startPt = p0;
          }
        }
        break;
      }
      case OPS.stroke: await paintPath(true, false, false, false); subpaths = []; cur = null; break;
      case OPS.closeStroke: await paintPath(true, false, true, false); subpaths = []; cur = null; break;
      case OPS.fill: await paintPath(false, true, false, false); subpaths = []; cur = null; break;
      case OPS.eoFill: await paintPath(false, true, false, true); subpaths = []; cur = null; break;
      case OPS.fillStroke: await paintPath(true, true, false, false); subpaths = []; cur = null; break;
      case OPS.eoFillStroke: await paintPath(true, true, false, true); subpaths = []; cur = null; break;
      case OPS.closeFillStroke: await paintPath(true, true, true, false); subpaths = []; cur = null; break;
      case OPS.closeEOFillStroke: await paintPath(true, true, true, true); subpaths = []; cur = null; break;
      case OPS.endPath: subpaths = []; cur = null; break;
      default: break;
    }
  }

  // ---- text ----
  const invisibleOnly = textModes.size > 0 && [...textModes].every((m) => m === 3);
  let textCount = 0;
  if (opts.includeText) {
    const tc = await page.getTextContent({ includeMarkedContent: false });
    const items = tc.items.filter((it) => it.str && it.str.trim());
    const isRtl = (it) => it.dir === 'rtl' || /[\u0590-\u08FF\uFB1D-\uFDFF\uFE70-\uFEFF]/.test(it.str);
    const layer = layerFor('text', [0, 0, 0]);
    const place = (it, str, rightEdge) => {
      const t = it.transform;
      const vlen = hypot(t[0], t[1]) || 1;
      let px = t[4], py = t[5];
      if (rightEdge) { px += (it.width * t[0]) / vlen; py += (it.width * t[1]) / vlen; }
      const [ox, oy] = ap(Mout, px, py);
      const vx = Mout[0] * t[0] + Mout[2] * t[1], vy = Mout[1] * t[0] + Mout[3] * t[1];
      const ux = Mout[0] * t[2] + Mout[2] * t[3], uy = Mout[1] * t[2] + Mout[3] * t[3];
      const height = hypot(ux, uy) || hypot(vx, vy);
      if (!(height > 0)) return;
      if (height / k < opts.minTextPt) { stats.textDroppedTiny++; return; }
      if (!inCrop([ox, oy, ox, oy])) { stats.outsideCrop++; return; }
      textCount++;
      emit({ t: 'TEXT', x: ox, y: oy, h: height, rot: deg(Math.atan2(vy, vx)), str, right: !!rightEdge }, layer, null, 0, null);
    };
    for (let i = 0; i < items.length; i++) {
      const it = items[i];
      if (invisibleOnly && !opts.includeInvisibleText) { stats.textSkippedInvisible++; continue; }
      if (isRtl(it)) {
        // Arabic/Hebrew: PDF producers place every shaped glyph separately. Join glyphs that sit on the same baseline
        // and touch each other into one line in logical order, and map presentation forms back to base letters (NFKC).
        let str = it.str, first = it, last = it, j = i;
        while (j + 1 < items.length) {
          const n = items[j + 1];
          if (!isRtl(n) || n.transform[0] !== last.transform[0] || n.transform[1] !== last.transform[1] || n.transform[2] !== last.transform[2] || n.transform[3] !== last.transform[3]) break;
          const h = hypot(last.transform[2], last.transform[3]);
          const dx = n.transform[4] - last.transform[4], dy = n.transform[5] - last.transform[5];
          const vlen = hypot(last.transform[0], last.transform[1]) || 1;
          const along = (dx * last.transform[0] + dy * last.transform[1]) / vlen;          // negative: next glyph is to the left (RTL)
          const across = Math.abs(-dx * last.transform[1] + dy * last.transform[0]) / vlen;
          if (across > 0.02 * h || along > 0.05 * h) break;
          const gap = -along - n.width;                                                      // empty space between the two glyphs
          if (gap > 1.0 * h || gap < -0.5 * h) break;
          if (gap > 0.12 * h) str += ' ';
          str += n.str; last = n; j++;
        }
        i = j;
        place(first, str.normalize('NFKC'), true);
      } else {
        place(it, it.str, false);
      }
    }
  }
  stats.textItems = textCount;

  // ---- classification ----
  const geomCount = ents.filter((e) => e.t !== 'TEXT').length;
  let kind, message;
  const imgCov = stats.imageCoverage;
  if (imgCov >= 0.5 && geomCount < 50) {
    kind = 'raster';
    message = 'raster';
  } else if (geomCount === 0 && textCount === 0) {
    kind = 'empty';
    message = 'empty';
  } else if (geomCount === 0) {
    kind = 'text-only';
    message = 'text-only';
  } else if (stats.imagesPainted > 0) {
    kind = 'vector+raster';
    message = 'vector+raster';
  } else kind = 'vector';
  stats.kind = kind;
  stats.invisibleTextLayer = invisibleOnly;
  stats.layers = Object.fromEntries(layers);
  const counts = {};
  for (const e of ents) counts[e.t] = (counts[e.t] || 0) + 1;
  stats.entityCounts = counts;
  stats.entityTotal = ents.length;
  stats.unit = opts.unit; stats.scale = opts.scale; stats.unitFactorPerPt = k;
  return { ents, linetypes: [...ltCache.values()], stats, kind, message, extents: [0, 0, W * k, H * k], opts, unit };
}

// ---------- DXF writer ----------
const f = (x) => {
  if (!isFinite(x)) return '0';
  let s = x.toFixed(9);
  if (s.indexOf('.') >= 0) s = s.replace(/0+$/, '').replace(/\.$/, '');
  if (s === '-0') s = '0';
  return s;
};

export function dxfText(str) {
  let s = String(str).replace(/[\u0000-\u001f\u007f]/g, ' ');
  s = s.replace(/%(?=%)/g, '%%037');
  let out = '';
  for (const ch of s) {
    const c = ch.codePointAt(0);
    if (c < 128) { out += ch; continue; }
    if (c > 0xffff) { const cc = c - 0x10000; const hi = 0xd800 + (cc >> 10), lo = 0xdc00 + (cc & 0x3ff); out += '\\U+' + hi.toString(16).toUpperCase().padStart(4, '0') + '\\U+' + lo.toString(16).toUpperCase().padStart(4, '0'); }
    else out += '\\U+' + c.toString(16).toUpperCase().padStart(4, '0');
  }
  return out;
}

export function writeDxf(model, info = {}) {
  const { ents, linetypes, extents, unit } = model;
  let h = 0x20;
  const H = () => (h++).toString(16).toUpperCase();
  const out = [];
  const g = (code, val) => { out.push(String(code), String(val)); };
  const hMS = '1F', hPS = '1E';
  // layer set
  const layerNames = new Set(['0']);
  for (const e of ents) layerNames.add(e.layer);
  // extents
  let ex = [Infinity, Infinity, -Infinity, -Infinity];
  const grow = (x, y) => { ex[0] = Math.min(ex[0], x); ex[1] = Math.min(ex[1], y); ex[2] = Math.max(ex[2], x); ex[3] = Math.max(ex[3], y); };
  for (const e of ents) {
    switch (e.t) {
      case 'LINE': grow(...e.a); grow(...e.b); break;
      case 'CIRCLE': case 'ARC': grow(e.cx - e.r, e.cy - e.r); grow(e.cx + e.r, e.cy + e.r); break;
      case 'LWPOLYLINE': for (const p of e.pts) grow(p.x, p.y); break;
      case 'SPLINE': for (const p of [e.seg.a, e.seg.c1, e.seg.c2, e.seg.b]) grow(...p); break;
      case 'TEXT': grow(e.x, e.y); break;
      case 'HATCH': for (const it of e.loops.flat()) { grow(...it.a); grow(...it.b); if (it.k === 'S') for (const p of [it.seg.c1, it.seg.c2]) grow(...p); if (it.k === 'A') { grow(it.cx - it.r, it.cy - it.r); grow(it.cx + it.r, it.cy + it.r); } } break;
      default: break;
    }
  }
  if (!isFinite(ex[0])) ex = [0, 0, extents[2], extents[3]];
  const cx = (ex[0] + ex[2]) / 2, cy = (ex[1] + ex[3]) / 2, vh = Math.max(ex[3] - ex[1], 1e-6) * 1.05;

  // HEADER
  g(0, 'SECTION'); g(2, 'HEADER');
  g(9, '$ACADVER'); g(1, 'AC1015');
  g(9, '$HANDSEED'); g(5, 'FFFFFF');   // patched below not needed: any value >= last handle; FFFFFF is safe
  g(9, '$INSBASE'); g(10, 0); g(20, 0); g(30, 0);
  g(9, '$EXTMIN'); g(10, f(ex[0])); g(20, f(ex[1])); g(30, 0);
  g(9, '$EXTMAX'); g(10, f(ex[2])); g(20, f(ex[3])); g(30, 0);
  g(9, '$LIMMIN'); g(10, f(extents[0])); g(20, f(extents[1]));
  g(9, '$LIMMAX'); g(10, f(extents[2])); g(20, f(extents[3]));
  g(9, '$LTSCALE'); g(40, 1);
  g(9, '$LUNITS'); g(70, 2);
  g(9, '$LUPREC'); g(70, 4);
  g(9, '$INSUNITS'); g(70, unit.insunits);
  g(9, '$MEASUREMENT'); g(70, unit.insunits === 1 ? 0 : 1);
  g(9, '$LWDISPLAY'); g(290, 0);
  g(9, '$DWGCODEPAGE'); g(3, 'ANSI_1252');
  g(0, 'ENDSEC');

  g(0, 'SECTION'); g(2, 'CLASSES'); g(0, 'ENDSEC');

  // TABLES
  g(0, 'SECTION'); g(2, 'TABLES');
  // VPORT
  const tVP = H();
  g(0, 'TABLE'); g(2, 'VPORT'); g(5, tVP); g(330, 0); g(100, 'AcDbSymbolTable'); g(70, 1);
  g(0, 'VPORT'); g(5, H()); g(330, tVP); g(100, 'AcDbSymbolTableRecord'); g(100, 'AcDbViewportTableRecord'); g(2, '*Active'); g(70, 0);
  g(10, 0); g(20, 0); g(11, 1); g(21, 1); g(12, f(cx)); g(22, f(cy)); g(13, 0); g(23, 0); g(14, 10); g(24, 10); g(15, 10); g(25, 10); g(16, 0); g(26, 0); g(36, 1); g(17, 0); g(27, 0); g(37, 0);
  g(40, f(vh)); g(41, 1.5); g(42, 50); g(43, 0); g(44, 0); g(50, 0); g(51, 0); g(71, 0); g(72, 100); g(73, 1); g(74, 3); g(75, 0); g(76, 0); g(77, 0); g(78, 0);
  g(0, 'ENDTAB');
  // LTYPE
  const tLT = H();
  g(0, 'TABLE'); g(2, 'LTYPE'); g(5, tLT); g(330, 0); g(100, 'AcDbSymbolTable'); g(70, 3 + linetypes.length);
  const ltrec = (name, desc, pattern) => {
    g(0, 'LTYPE'); g(5, H()); g(330, tLT); g(100, 'AcDbSymbolTableRecord'); g(100, 'AcDbLinetypeTableRecord');
    g(2, name); g(70, 0); g(3, desc); g(72, 65); g(73, pattern.length); g(40, f(pattern.reduce((q, x) => q + Math.abs(x), 0)));
    for (const el of pattern) { g(49, f(el)); g(74, 0); }
  };
  ltrec('ByBlock', '', []); ltrec('ByLayer', '', []); // Continuous is added below
  for (const lt of linetypes) {
    const p = lt.pattern.map((x, i) => (i % 2 === 0 ? Math.max(x, 0) : -Math.max(x, 0)));
    ltrec(lt.name, 'PDF dash ' + lt.pattern.map((x) => f(x)).join(' '), p);
  }
  // 'Continuous' (counted in 70 above as +1 via ltrec order: write it explicitly)
  g(0, 'LTYPE'); g(5, H()); g(330, tLT); g(100, 'AcDbSymbolTableRecord'); g(100, 'AcDbLinetypeTableRecord');
  g(2, 'Continuous'); g(70, 0); g(3, 'Solid line'); g(72, 65); g(73, 0); g(40, 0);
  g(0, 'ENDTAB');
  // LAYER
  const tLY = H();
  g(0, 'TABLE'); g(2, 'LAYER'); g(5, tLY); g(330, 0); g(100, 'AcDbSymbolTable'); g(70, layerNames.size);
  for (const n of layerNames) {
    g(0, 'LAYER'); g(5, H()); g(330, tLY); g(100, 'AcDbSymbolTableRecord'); g(100, 'AcDbLayerTableRecord');
    g(2, n); g(70, 0); g(62, 7); g(6, 'Continuous');
  }
  g(0, 'ENDTAB');
  // STYLE
  const tST = H();
  g(0, 'TABLE'); g(2, 'STYLE'); g(5, tST); g(330, 0); g(100, 'AcDbSymbolTable'); g(70, 1);
  g(0, 'STYLE'); g(5, H()); g(330, tST); g(100, 'AcDbSymbolTableRecord'); g(100, 'AcDbTextStyleTableRecord');
  g(2, 'Standard'); g(70, 0); g(40, 0); g(41, 1); g(50, 0); g(71, 0); g(42, 2.5); g(3, 'arial.ttf'); g(4, '');
  g(0, 'ENDTAB');
  // VIEW, UCS
  g(0, 'TABLE'); g(2, 'VIEW'); g(5, H()); g(330, 0); g(100, 'AcDbSymbolTable'); g(70, 0); g(0, 'ENDTAB');
  g(0, 'TABLE'); g(2, 'UCS'); g(5, H()); g(330, 0); g(100, 'AcDbSymbolTable'); g(70, 0); g(0, 'ENDTAB');
  // APPID
  const tAP = H();
  g(0, 'TABLE'); g(2, 'APPID'); g(5, tAP); g(330, 0); g(100, 'AcDbSymbolTable'); g(70, 1);
  g(0, 'APPID'); g(5, H()); g(330, tAP); g(100, 'AcDbSymbolTableRecord'); g(100, 'AcDbRegAppTableRecord'); g(2, 'ACAD'); g(70, 0);
  g(0, 'ENDTAB');
  // BLOCK_RECORD
  const tBR = H();
  g(0, 'TABLE'); g(2, 'BLOCK_RECORD'); g(5, tBR); g(330, 0); g(100, 'AcDbSymbolTable'); g(70, 2);
  g(0, 'BLOCK_RECORD'); g(5, hMS); g(330, tBR); g(100, 'AcDbSymbolTableRecord'); g(100, 'AcDbBlockTableRecord'); g(2, '*Model_Space');
  g(0, 'BLOCK_RECORD'); g(5, hPS); g(330, tBR); g(100, 'AcDbSymbolTableRecord'); g(100, 'AcDbBlockTableRecord'); g(2, '*Paper_Space');
  g(0, 'ENDTAB');
  g(0, 'ENDSEC');

  // BLOCKS
  g(0, 'SECTION'); g(2, 'BLOCKS');
  for (const [nm, own] of [['*Model_Space', hMS], ['*Paper_Space', hPS]]) {
    g(0, 'BLOCK'); g(5, H()); g(330, own); g(100, 'AcDbEntity'); g(8, 0); g(100, 'AcDbBlockBegin'); g(2, nm); g(70, 0); g(10, 0); g(20, 0); g(30, 0); g(3, nm); g(1, '');
    g(0, 'ENDBLK'); g(5, H()); g(330, own); g(100, 'AcDbEntity'); g(8, 0); g(100, 'AcDbBlockEnd');
  }
  g(0, 'ENDSEC');

  // ENTITIES
  const chunks = [out.join('\n') + '\n'];
  out.length = 0;
  g(0, 'SECTION'); g(2, 'ENTITIES');
  const head = (type, e, sub) => {
    g(0, type); g(5, H()); g(330, hMS); g(100, 'AcDbEntity'); g(8, e.layer);
    if (e.lt) g(6, e.lt);
    if (e.rgb) {
      const black = e.rgb[0] === 0 && e.rgb[1] === 0 && e.rgb[2] === 0;
      if (black) g(62, 7); else g(420, rgbInt(e.rgb));
    }
    if (e.lw) g(370, e.lw);
    if (sub) g(100, sub);
  };
  let flushCount = 0;
  const bulgeHas = (pts) => pts.some((p) => p.bulge);
  for (const e of ents) {
    switch (e.t) {
      case 'LINE': head('LINE', e, 'AcDbLine'); g(10, f(e.a[0])); g(20, f(e.a[1])); g(30, 0); g(11, f(e.b[0])); g(21, f(e.b[1])); g(31, 0); break;
      case 'CIRCLE': head('CIRCLE', e, 'AcDbCircle'); g(10, f(e.cx)); g(20, f(e.cy)); g(30, 0); g(40, f(e.r)); break;
      case 'ARC': head('ARC', e, 'AcDbCircle'); g(10, f(e.cx)); g(20, f(e.cy)); g(30, 0); g(40, f(e.r)); g(100, 'AcDbArc'); g(50, f(e.a0)); g(51, f(e.a1)); break;
      case 'LWPOLYLINE':
        head('LWPOLYLINE', e, 'AcDbPolyline'); g(90, e.pts.length); g(70, e.closed ? 1 : 0); g(43, 0);
        for (const p of e.pts) { g(10, f(p.x)); g(20, f(p.y)); if (p.bulge) g(42, f(p.bulge)); }
        break;
      case 'SPLINE': {
        head('SPLINE', e, 'AcDbSpline'); g(210, 0); g(220, 0); g(230, 1); g(70, 8); g(71, 3); g(72, 8); g(73, 4); g(74, 0);
        g(42, '0.0000000001'); g(43, '0.0000000001');
        for (const kn of [0, 0, 0, 0, 1, 1, 1, 1]) g(40, kn);
        for (const p of [e.seg.a, e.seg.c1, e.seg.c2, e.seg.b]) { g(10, f(p[0])); g(20, f(p[1])); g(30, 0); }
        break;
      }
      case 'TEXT':
        head('TEXT', e, 'AcDbText'); g(10, f(e.x)); g(20, f(e.y)); g(30, 0); g(40, f(e.h)); g(1, dxfText(e.str));
        if (Math.abs(e.rot) > 1e-9 && Math.abs(e.rot - 360) > 1e-9) g(50, f(e.rot));
        g(7, 'Standard');
        if (e.right) { g(72, 2); g(11, f(e.x)); g(21, f(e.y)); g(31, 0); }
        g(100, 'AcDbText');
        break;
      case 'HATCH': {
        head('HATCH', e, 'AcDbHatch');
        g(10, 0); g(20, 0); g(30, 0); g(210, 0); g(220, 0); g(230, 1);
        g(2, 'SOLID'); g(70, 1); g(71, 0);
        // split items into loops by continuity
        const loops = e.loops;
        g(91, loops.length);
        for (const lp of loops) {
          const hasS = lp.some((it) => it.k === 'S');
          if (!hasS) {
            const pts = lp.map((it) => ({ x: it.a[0], y: it.a[1], bulge: it.k === 'A' ? (it.ccw ? 1 : -1) * Math.tan(it.sweep / 4) : 0 }));
            g(92, 3); g(72, bulgeHas(pts) ? 1 : 0); g(73, 1); g(93, pts.length);
            for (const p of pts) { g(10, f(p.x)); g(20, f(p.y)); if (bulgeHas(pts)) g(42, f(p.bulge)); }
            g(97, 0);
          } else {
            g(92, 1); g(93, lp.length);
            for (const it of lp) {
              if (it.k === 'L') { g(72, 1); g(10, f(it.a[0])); g(20, f(it.a[1])); g(11, f(it.b[0])); g(21, f(it.b[1])); }
              else if (it.k === 'A') {
                g(72, 2); g(10, f(it.cx)); g(20, f(it.cy)); g(40, f(it.r));
                if (it.ccw) { g(50, f(deg(it.a0))); g(51, f(deg(it.a1))); g(73, 1); } else { g(50, f(deg(-it.a0))); g(51, f(deg(-it.a1))); g(73, 0); } // DXF stores clockwise hatch-arc angles as 360-angle
              } else {
                const s = it.seg; g(72, 4); g(94, 3); g(73, 0); g(74, 0); g(95, 8); g(96, 4);
                for (const kn of [0, 0, 0, 0, 1, 1, 1, 1]) g(40, kn);
                for (const p of [s.a, s.c1, s.c2, s.b]) { g(10, f(p[0])); g(20, f(p[1])); }
              }
            }
            g(97, 0);
          }
        }
        g(75, e.evenodd ? 0 : 1); g(76, 1); g(98, 0);
        break;
      }
      default: break;
    }
    if (++flushCount % 4000 === 0) { chunks.push(out.join('\n') + '\n'); out.length = 0; }
  }
  g(0, 'ENDSEC');
  // OBJECTS
  g(0, 'SECTION'); g(2, 'OBJECTS');
  g(0, 'DICTIONARY'); g(5, 'C'); g(330, 0); g(100, 'AcDbDictionary'); g(281, 1);
  g(0, 'ENDSEC');
  g(0, 'EOF');
  chunks.push(out.join('\n') + '\n');
  return { chunks, extents: ex, handles: h - 1 };
}
