import * as pdfjsLib from './vendor/pdf.min.mjs';
import { convertPage, writeDxf, UNITS } from './pdf2dxf-core.js';
pdfjsLib.GlobalWorkerOptions.workerSrc = new URL('./vendor/pdf.worker.min.mjs', import.meta.url).href;

const $ = (id) => document.getElementById(id);
let pdfDoc = null, ocConfig = null, fileName = 'drawing', cancelFlag = false;
const KIND_MSG = {
  raster: 'هذه الصفحة صورة ممسوحة ضوئيًا (Scan). لا توجد فيها خطوط أو إحداثيات، فقط بكسلات. لا يمكن تحويلها إلى DXF بدقة، ولم يتم إنشاء ملف. للحصول على DXF دقيق استخدم ملف PDF الأصلي المطبوع من برنامج الرسم (AutoCAD وما شابه).',
  empty: 'الصفحة فارغة: لا توجد فيها خطوط ولا نصوص.',
  'text-only': 'الصفحة فيها نصوص فقط ولا توجد خطوط رسم. تم تصدير النصوص.',
  'vector+raster': 'الصفحة فيها رسم متجهي (Vector) مع صور نقطية. تم تحويل الخطوط والنصوص فقط، والصور لم تُحوَّل.',
  vector: 'رسم متجهي (Vector): الخطوط والمنحنيات منقولة من إحداثيات الملف نفسه.',
};

function crc32(buf) { let c, crc = ~0; for (let n = 0; n < buf.length; n++) { c = (crc ^ buf[n]) & 0xff; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; crc = (crc >>> 8) ^ c; } return ~crc >>> 0; }
function zipStore(files) { // files: [{name, data:Uint8Array}] -> Blob (STORE, no compression)
  const enc = new TextEncoder(), parts = [], central = []; let offset = 0;
  for (const f of files) {
    const nm = enc.encode(f.name), crc = crc32(f.data), h = new DataView(new ArrayBuffer(30));
    h.setUint32(0, 0x04034b50, true); h.setUint16(4, 20, true); h.setUint16(6, 0x0800, true); h.setUint32(14, crc, true); h.setUint32(18, f.data.length, true); h.setUint32(22, f.data.length, true); h.setUint16(26, nm.length, true);
    parts.push(h.buffer, nm, f.data);
    const c = new DataView(new ArrayBuffer(46));
    c.setUint32(0, 0x02014b50, true); c.setUint16(4, 20, true); c.setUint16(6, 20, true); c.setUint16(8, 0x0800, true); c.setUint32(16, crc, true); c.setUint32(20, f.data.length, true); c.setUint32(24, f.data.length, true); c.setUint16(28, nm.length, true); c.setUint32(42, offset, true);
    central.push(c.buffer, nm); offset += 30 + nm.length + f.data.length;
  }
  const cdSize = central.reduce((q, p) => q + p.byteLength, 0), end = new DataView(new ArrayBuffer(22));
  end.setUint32(0, 0x06054b50, true); end.setUint16(8, files.length, true); end.setUint16(10, files.length, true); end.setUint32(12, cdSize, true); end.setUint32(16, offset, true);
  return new Blob([...parts, ...central, end.buffer], { type: 'application/zip' });
}

async function loadFile(file) {
  $('report').innerHTML = ''; $('downloads').innerHTML = ''; $('convert').disabled = true;
  fileName = file.name.replace(/\.pdf$/i, '');
  const data = new Uint8Array(await file.arrayBuffer());
  try {
    pdfDoc = await pdfjsLib.getDocument({ data, verbosity: 0 }).promise;
  } catch (e) {
    $('fileinfo').textContent = e && e.name === 'PasswordException' ? 'الملف محمي بكلمة مرور. أزل الحماية ثم أعد المحاولة.' : 'تعذّرت قراءة الملف. تأكد أنه PDF سليم.'; pdfDoc = null; return;
  }
  try { ocConfig = await pdfDoc.getOptionalContentConfig(); } catch (e) { ocConfig = null; }
  $('fileinfo').textContent = `${file.name} — ${pdfDoc.numPages} صفحة — ${(file.size / 1048576).toFixed(2)} MB`;
  const sel = $('pagesel'); sel.innerHTML = '<option value="all">كل الصفحات (ملف DXF لكل صفحة)</option>';
  for (let i = 1; i <= pdfDoc.numPages; i++) sel.insertAdjacentHTML('beforeend', `<option value="${i}">صفحة ${i}</option>`);
  $('convert').disabled = false;
}

function esc(s) { return String(s).replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c])); }
function download(name, blob) { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name; a.textContent = '⬇ ' + name; a.className = 'dl'; $('downloads').appendChild(a); return a; }

async function run() {
  if (!pdfDoc) return;
  cancelFlag = false; $('convert').disabled = true; $('cancel').hidden = false; $('report').innerHTML = ''; $('downloads').innerHTML = '';
  const opts = { unit: $('unit').value, scale: parseFloat($('scale').value) || 1, layerMode: $('layers').value, curves: $('curves').value, includeFills: $('fills').checked, includeText: true, minTextPt: Math.max(0, parseFloat($('mintext').value) || 0) };
  const sel = $('pagesel').value;
  const pages = sel === 'all' ? Array.from({ length: pdfDoc.numPages }, (_, i) => i + 1) : [parseInt(sel, 10)];
  const zipFiles = [];
  try {
    for (const n of pages) {
      $('status').textContent = `جارٍ معالجة صفحة ${n} من ${pages.length === 1 ? n : pdfDoc.numPages}…`;
      const page = await pdfDoc.getPage(n);
      const model = await convertPage(page, { OPS: pdfjsLib.OPS, ocConfig }, opts, (p) => { $('bar').value = p; }, () => cancelFlag);
      const s = model.stats; let html = `<section class="pg"><h3>صفحة ${n} <small>${s.width_pt.toFixed(2)} × ${s.height_pt.toFixed(2)} pt${s.rotate ? ' — دوران ' + s.rotate + '°' : ''}</small></h3><p class="${model.kind === 'raster' ? 'warn' : 'ok'}">${KIND_MSG[model.kind] || ''}</p>`;
      if (model.kind !== 'raster' && model.kind !== 'empty') {
        const d = writeDxf(model);
        const blob = new Blob(d.chunks, { type: 'application/dxf' });
        const name = pages.length > 1 ? `${fileName}_p${n}.dxf` : `${fileName}.dxf`;
        zipFiles.push({ name, blob });
        const cnt = Object.entries(s.entityCounts).map(([k, v]) => `${k}: ${v}`).join(' — ');
        html += `<table><tr><th>الكيانات</th><td dir="ltr">${esc(cnt)} (المجموع ${s.entityTotal})</td></tr>` +
          `<tr><th>الطبقات</th><td dir="ltr">${esc(Object.entries(s.layers).map(([k, v]) => `${k} (${v})`).join(', '))}</td></tr>` +
          `<tr><th>الوحدة</th><td>${esc(UNITS[opts.unit].label)} — مقياس الرسم 1:${opts.scale}</td></tr>` +
          `<tr><th>منحنيات</th><td>${s.curvesToSpline} منحنى بقي SPLINE دقيق${s.arcFit ? ` — أكبر فرق بين بيزيه والقوس المطابق ${s.arcFit.toExponential(2)} وحدة (${(s.arcFitRel * 100).toFixed(3)}% من نصف القطر)` : ''}</td></tr>` +
          `<tr><th>أنماط الخطوط المتقطعة</th><td>${s.dashPatterns}</td></tr>` +
          (s.imagesPainted ? `<tr><th>صور لم تُحوَّل</th><td>${s.imagesPainted}</td></tr>` : '') +
          (s.outsideCrop ? `<tr><th>خارج حدود الصفحة (حُذف)</th><td>${s.outsideCrop}</td></tr>` : '') +
          (s.textDroppedTiny ? `<tr><th>نصوص أصغر من ${s.minTextPt} نقطة (حُذفت)</th><td>${s.textDroppedTiny}</td></tr>` : '') +
          (s.textSkippedInvisible ? `<tr><th>نص مخفي (OCR) تم تجاهله</th><td>${s.textSkippedInvisible}</td></tr>` : '') + '</table>';
        const a = download(name, blob);
      }
      html += '</section>'; $('report').insertAdjacentHTML('beforeend', html);
      $('bar').value = 0;
    }
    if (zipFiles.length > 1) {
      const files = []; for (const f of zipFiles) files.push({ name: f.name, data: new Uint8Array(await f.blob.arrayBuffer()) });
      download(`${fileName}_dxf.zip`, zipStore(files));
    }
    $('status').textContent = 'تم.';
  } catch (e) {
    $('status').textContent = e.message === 'cancelled' ? 'تم الإلغاء.' : 'حدث خطأ أثناء التحويل: ' + e.message;
  } finally { $('convert').disabled = false; $('cancel').hidden = true; }
}

$('file').addEventListener('change', (e) => e.target.files[0] && loadFile(e.target.files[0]));
const dz = $('drop');
['dragover', 'dragenter'].forEach((ev) => dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.add('over'); }));
['dragleave', 'drop'].forEach((ev) => dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.remove('over'); }));
dz.addEventListener('drop', (e) => { const f = e.dataTransfer.files[0]; if (f) loadFile(f); });
$('convert').addEventListener('click', run);
$('cancel').addEventListener('click', () => { cancelFlag = true; });
