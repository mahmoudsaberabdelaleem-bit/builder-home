/* منشئ السيرة الذاتية ATS — حالة + معاينة + تصدير. بدون مكتبات. */
(function () {
  var LS = 'cvbuilder.v1';
  var T = {
    ar: {
      cv: 'السيرة الذاتية', summary: 'الملخص المهني', experience: 'الخبرات العملية',
      education: 'التعليم', skills: 'المهارات', certs: 'الشهادات', languages: 'اللغات',
      courses: 'الدورات التدريبية', projects: 'المشاريع', present: 'حتى الآن',
      role: 'المسمى الوظيفي', company: 'الشركة', city: 'المدينة', from: 'من', to: 'إلى',
      bullets: 'المهام والإنجازات (كل سطر نقطة)', degree: 'الدرجة العلمية', school: 'الجامعة/المعهد',
      notes: 'ملاحظات (تقدير، مشروع التخرج)', name: 'الاسم', title: 'التخصص/المسمى',
      email: 'البريد الإلكتروني', phone: 'الهاتف', linkedin: 'لينكد إن', portfolio: 'موقع/بورتفوليو',
      certName: 'اسم الشهادة', issuer: 'الجهة المانحة', year: 'السنة',
      langName: 'اللغة', level: 'المستوى', courseName: 'اسم الدورة', provider: 'الجهة',
      projectName: 'اسم المشروع', projectDesc: 'وصف مختصر', link: 'رابط'
    },
    en: {
      cv: 'Curriculum Vitae', summary: 'Professional Summary', experience: 'Experience',
      education: 'Education', skills: 'Skills', certs: 'Certifications', languages: 'Languages',
      courses: 'Courses', projects: 'Projects', present: 'Present',
      role: 'Job title', company: 'Company', city: 'City', from: 'From', to: 'To',
      bullets: 'Achievements (one per line)', degree: 'Degree', school: 'Institution',
      notes: 'Notes (grade, graduation project)', name: 'Full name', title: 'Title',
      email: 'Email', phone: 'Phone', linkedin: 'LinkedIn', portfolio: 'Portfolio',
      certName: 'Certificate', issuer: 'Issuer', year: 'Year',
      langName: 'Language', level: 'Level', courseName: 'Course', provider: 'Provider',
      projectName: 'Project', projectDesc: 'Short description', link: 'Link'
    }
  };

  var TEMPLATES = {
    ar: {
      lang: 'ar',
      personal: { name: 'م. محمود صابر', title: 'مهندس مدني · مدير مكتب فني', email: 'you@example.com',
        phone: '01000000000', city: 'القاهرة، مصر', linkedin: 'linkedin.com/in/username', portfolio: '' },
      summary: 'مهندس مدني بخبرة ١٢ سنة في أعمال المكتب الفني والحصر والتقديرات وإدارة المشاريع. '
        + 'أدرت حصر كميات لمشاريع سكنية وتجارية بمساحات تجاوزت ٦٠ ألف متر مربع، وأشرفت على فرق تنفيذ من ٨ أفراد.',
      experience: [{ role: 'مدير مكتب فني', company: 'شركة مقاولات', city: 'القاهرة',
        from: '2019-03', to: 'present',
        bullets: 'أدرت حصر كميات ١٢ مشروعًا بقيمة تعاقدية ٢٥٠ مليون جنيه\nخفضت الهالك في حديد التسليح ٨٪ بمراجعة تفريد الحديد\nأنشأت نظام متابعة مستخلصات قلل زمن الإعداد من ٥ أيام إلى يومين' }],
      education: [{ degree: 'بكالوريوس هندسة مدنية', school: 'جامعة القاهرة', city: 'القاهرة',
        from: '2004-09', to: '2009-06', notes: 'تقدير جيد جدًا' }],
      skills: ['AutoCAD', 'Revit', 'Excel متقدم', 'حصر الكميات', 'إدارة المشاريع', 'Primavera P6',
        'مراجعة العقود', 'متابعة المستخلصات'],
      certs: [{ name: 'PMP', issuer: 'PMI', year: '2022' }],
      languages: [{ name: 'العربية', level: 'اللغة الأم' }, { name: 'الإنجليزية', level: 'متقدم' }],
      courses: [{ name: 'إدارة المشاريع الإنشائية', provider: 'أكاديمية الهندسة', year: '2021' }],
      projects: [{ name: 'مجمع سكني ٤٠ عمارة', desc: 'إدارة تنفيذ ومتابعة مستخلصات بقيمة ١٨٠ مليون جنيه', link: '' }]
    },
    en: {
      lang: 'en',
      personal: { name: 'Mahmoud Saber', title: 'Civil Engineer · Technical Office Manager',
        email: 'you@example.com', phone: '+20 100 000 0000', city: 'Cairo, Egypt',
        linkedin: 'linkedin.com/in/username', portfolio: '' },
      summary: 'Civil engineer with 12 years in technical office work, quantity surveying, cost estimation '
        + 'and project management. Delivered quantity take-offs for residential and commercial projects '
        + 'exceeding 60,000 m² and led site teams of 8.',
      experience: [{ role: 'Technical Office Manager', company: 'Contracting Co.', city: 'Cairo',
        from: '2019-03', to: 'present',
        bullets: 'Led quantity take-offs for 12 projects worth EGP 250M\nReduced rebar waste by 8% through bar-bending reviews\nBuilt a payment-certificate workflow that cut preparation from 5 days to 2' }],
      education: [{ degree: 'BSc Civil Engineering', school: 'Cairo University', city: 'Cairo',
        from: '2004-09', to: '2009-06', notes: 'Very good' }],
      skills: ['AutoCAD', 'Revit', 'Advanced Excel', 'Quantity Surveying', 'Project Management',
        'Primavera P6', 'Contract Review', 'Cost Control'],
      certs: [{ name: 'PMP', issuer: 'PMI', year: '2022' }],
      languages: [{ name: 'Arabic', level: 'Native' }, { name: 'English', level: 'Advanced' }],
      courses: [{ name: 'Construction Project Management', provider: 'Engineering Academy', year: '2021' }],
      projects: [{ name: '40-building residential compound', desc: 'Managed execution and certificates worth EGP 180M', link: '' }]
    }
  };

  function blank(lang) {
    return { lang: lang, personal: { name: '', title: '', email: '', phone: '', city: '', linkedin: '', portfolio: '' },
      summary: '', experience: [], education: [], skills: [], certs: [], languages: [], courses: [], projects: [] };
  }
  function clone(o) { return JSON.parse(JSON.stringify(o)); }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function lines(s) {
    return String(s || '').split(/\n+/).map(function (x) { return x.trim(); }).filter(Boolean);
  }
  function dateRange(e, t) {
    var from = e.from || '', to = (e.to === 'present' || e.to === 'الآن') ? t.present : (e.to || '');
    if (!from && !to) return '';
    return [from, to].filter(Boolean).join(' — ');
  }

  var state = load();
  function load() {
    try {
      var raw = localStorage.getItem(LS);
      if (raw) return JSON.parse(raw);
    } catch (e) {}
    return clone(TEMPLATES.ar);
  }
  var saveTimer = null;
  function save() {
    clearTimeout(saveTimer);
    saveTimer = setTimeout(function () {
      try { localStorage.setItem(LS, JSON.stringify(state)); } catch (e) {}
      var s = document.getElementById('cvSaved');
      if (s) { s.textContent = 'اتحفظ تلقائيًا'; setTimeout(function () { s.textContent = ''; }, 1800); }
    }, 400);
  }

  function t() { return T[state.lang] || T.ar; }

  /* ---------------------------------------------------------- preview */
  function renderCV() {
    var L = t(), p = state.personal || {};
    var contact = [p.phone, p.email, p.city, p.linkedin, p.portfolio].filter(Boolean).map(esc).join(' · ');
    var h = [];
    h.push('<header class="cv-head"><h1>' + esc(p.name || '') + '</h1>');
    if (p.title) h.push('<p class="cv-title">' + esc(p.title) + '</p>');
    if (contact) h.push('<p class="cv-contact">' + contact + '</p>');
    h.push('</header>');
    if (state.summary) h.push('<section><h2>' + L.summary + '</h2><p>' + esc(state.summary) + '</p></section>');
    var exp = state.experience || [];
    if (exp.length) {
      h.push('<section><h2>' + L.experience + '</h2>');
      exp.forEach(function (e) {
        h.push('<div class="cv-item"><div class="cv-row"><strong>' + esc(e.role || '') + '</strong><span>' +
          esc(dateRange(e, L)) + '</span></div><div class="cv-row"><em>' + esc([e.company, e.city].filter(Boolean).join(' — ')) + '</em></div>');
        var b = lines(e.bullets);
        if (b.length) h.push('<ul>' + b.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul>');
        h.push('</div>');
      });
      h.push('</section>');
    }
    var ed = state.education || [];
    if (ed.length) {
      h.push('<section><h2>' + L.education + '</h2>');
      ed.forEach(function (e) {
        h.push('<div class="cv-item"><div class="cv-row"><strong>' + esc(e.degree || '') + '</strong><span>' +
          esc(dateRange(e, L)) + '</span></div><div class="cv-row"><em>' + esc([e.school, e.city].filter(Boolean).join(' — ')) + '</em></div>' +
          (e.notes ? '<p>' + esc(e.notes) + '</p>' : '') + '</div>');
      });
      h.push('</section>');
    }
    var sk = (state.skills || []).filter(Boolean);
    if (sk.length) h.push('<section><h2>' + L.skills + '</h2><p class="cv-skills">' + sk.map(esc).join(' · ') + '</p></section>');
    var ce = state.certs || [];
    if (ce.length) h.push('<section><h2>' + L.certs + '</h2><ul>' + ce.map(function (c) {
      return '<li>' + esc([c.name, c.issuer, c.year].filter(Boolean).join(' — ')) + '</li>'; }).join('') + '</ul></section>');
    var la = state.languages || [];
    if (la.length) h.push('<section><h2>' + L.languages + '</h2><p class="cv-skills">' + la.map(function (l) {
      return esc([l.name, l.level].filter(Boolean).join(' (')) + (l.level ? ')' : ''); }).join(' · ') + '</p></section>');
    var co = state.courses || [];
    if (co.length) h.push('<section><h2>' + L.courses + '</h2><ul>' + co.map(function (c) {
      return '<li>' + esc([c.name, c.provider, c.year].filter(Boolean).join(' — ')) + '</li>'; }).join('') + '</ul></section>');
    var pr = state.projects || [];
    if (pr.length) h.push('<section><h2>' + L.projects + '</h2><ul>' + pr.map(function (c) {
      return '<li><strong>' + esc(c.name || '') + '</strong>' + (c.desc ? ' — ' + esc(c.desc) : '') + '</li>'; }).join('') + '</ul></section>');
    var doc = document.getElementById('cvDoc');
    if (!doc) return;
    doc.innerHTML = h.join('');
    doc.setAttribute('lang', state.lang === 'en' ? 'en' : 'ar');
    doc.setAttribute('dir', state.lang === 'en' ? 'ltr' : 'rtl');
    document.body.setAttribute('data-cvlang', state.lang);
  }

  /* ------------------------------------------------------------ forms */
  var LIST_SPEC = {
    experience: { keys: [['role', 'role'], ['company', 'company'], ['city', 'city'], ['from', 'from'], ['to', 'to'], ['bullets', 'bullets', 'textarea']] },
    education: { keys: [['degree', 'degree'], ['school', 'school'], ['city', 'city'], ['from', 'from'], ['to', 'to'], ['notes', 'notes', 'textarea']] },
    skills: { simple: true },
    certs: { keys: [['name', 'certName'], ['issuer', 'issuer'], ['year', 'year']] },
    languages: { keys: [['name', 'langName'], ['level', 'level']] },
    courses: { keys: [['name', 'courseName'], ['provider', 'provider'], ['year', 'year']] },
    projects: { keys: [['name', 'projectName'], ['desc', 'projectDesc', 'textarea'], ['link', 'link']] }
  };

  function field(path, label, val, kind) {
    var id = 'f_' + path.replace(/\./g, '_');
    if (kind === 'textarea') {
      return '<label class="cv-f" for="' + id + '"><span>' + label + '</span><textarea id="' + id +
        '" data-path="' + path + '" rows="3">' + esc(val || '') + '</textarea></label>';
    }
    return '<label class="cv-f" for="' + id + '"><span>' + label + '</span><input id="' + id +
      '" data-path="' + path + '" type="text" value="' + esc(val || '') + '"></label>';
  }

  function renderLists() {
    var L = t();
    Object.keys(LIST_SPEC).forEach(function (key) {
      var box = document.querySelector('[data-list="' + key + '"]');
      if (!box) return;
      var spec = LIST_SPEC[key], arr = state[key] || [];
      if (spec.simple) {
        box.innerHTML = '<label class="cv-f"><span>' + L.skills + ' (' + (state.lang === 'ar' ? 'افصل بفاصلة' : 'comma separated') + ')</span>' +
          '<textarea data-path="skills.raw" rows="3">' + esc(arr.join('، ')) + '</textarea></label>';
        return;
      }
      box.innerHTML = arr.map(function (row, i) {
        return '<div class="cv-rep"><button type="button" class="cv-del" data-del="' + key + '" data-i="' + i + '" title="' +
          (state.lang === 'ar' ? 'حذف' : 'Delete') + '">×</button>' +
          spec.keys.map(function (k) { return field(key + '.' + i + '.' + k[0], L[k[1]] || k[1], row[k[0]], k[2]); }).join('') +
          '</div>';
      }).join('') || '<p class="cv-empty">' + (state.lang === 'ar' ? 'مفيش عناصر — اضغط «إضافة».' : 'Nothing yet — press Add.') + '</p>';
    });
    var L2 = document.querySelectorAll('[data-add]');
    for (var i = 0; i < L2.length; i++) {
      L2[i].textContent = (state.lang === 'ar' ? 'إضافة ' : 'Add ') + (L2[i].getAttribute('data-addlabel') || '');
    }
  }

  function setPath(path, val) {
    var parts = path.split('.');
    if (path === 'skills.raw') {
      state.skills = String(val).split(/[،,\n]+/).map(function (s) { return s.trim(); }).filter(Boolean);
      return;
    }
    var o = state;
    for (var i = 0; i < parts.length - 1; i++) {
      var k = parts[i];
      if (/^\d+$/.test(k)) { o = o[+k]; } else { o = o[k] = o[k] || (parts[i + 1] && /^\d+$/.test(parts[i + 1]) ? [] : {}); }
      if (o == null) return;
    }
    o[parts[parts.length - 1]] = val;
  }
  function getPath(path) {
    if (path === 'skills.raw') return (state.skills || []).join('، ');
    return path.split('.').reduce(function (o, k) { return o == null ? o : o[k]; }, state);
  }

  function syncStatic() {
    document.querySelectorAll('[data-path]').forEach(function (el) {
      if (el.closest('[data-list]')) return;
      el.value = getPath(el.getAttribute('data-path')) || '';
    });
  }

  /* ------------------------------------------------------------ ATS */
  function renderATS() {
    var box = document.getElementById('cvAts');
    if (!box) return;
    var r = window.ATS.check(state);
    var ar = state.lang !== 'en';
    var head = '<div class="cv-score ' + (r.ok ? 'ok' : (r.score >= 70 ? 'mid' : 'low')) + '">' +
      '<b>' + r.score + '</b><span>' + (ar ? 'درجة الجاهزية لـ ATS' : 'ATS readiness score') + '</span></div>';
    var items = r.items.map(function (i) {
      return '<li class="' + i.level + '"><b>' + esc(i.title) + '</b><p>' + esc(i.why) + '</p></li>';
    }).join('');
    box.innerHTML = head + '<ul class="cv-atslist">' + items + '</ul>';
  }

  /* --------------------------------------------------------- exports */
  function fileName(ext) {
    var n = (state.personal && state.personal.name) ? state.personal.name.replace(/[\\/:*?"<>|]+/g, '').trim() : 'cv';
    return (n || 'cv').replace(/\s+/g, '-') + '-CV.' + ext;
  }
  function cvHTML() {
    var doc = document.getElementById('cvDoc');
    return '<!DOCTYPE html><html lang="' + (state.lang === 'en' ? 'en' : 'ar') + '" dir="' +
      (state.lang === 'en' ? 'ltr' : 'rtl') + '"><head><meta charset="utf-8">' +
      '<title>' + esc((state.personal && state.personal.name) || 'CV') + '</title>' +
      '<style>body{font-family:"Calibri",Arial,sans-serif;font-size:11pt;line-height:1.45;color:#111;margin:24pt}' +
      'h1{font-size:20pt;margin:0 0 2pt}h2{font-size:12pt;margin:14pt 0 4pt;border-bottom:1px solid #999;padding-bottom:2pt}' +
      '.cv-title{margin:0 0 2pt;font-weight:bold}.cv-contact{margin:0;font-size:10pt}' +
      '.cv-row{display:block}.cv-item{margin:0 0 8pt}.cv-row span{float:' + (state.lang === 'en' ? 'right' : 'left') + ';font-size:10pt}' +
      'ul{margin:3pt 0 0 16pt;padding:0}li{margin:0 0 2pt}p{margin:0 0 4pt}</style></head><body>' +
      (doc ? doc.innerHTML : '') + '</body></html>';
  }
  function download(blob, name) {
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url; a.download = name; document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(url); a.remove(); }, 500);
  }
  function plainText() {
    var doc = document.getElementById('cvDoc');
    if (!doc) return '';
    var out = [];
    doc.querySelectorAll('h1,h2,p,li,strong').forEach(function (el) {
      var txt = el.textContent.trim();
      if (!txt) return;
      if (el.tagName === 'H2') out.push('\n' + txt.toUpperCase());
      else if (el.tagName === 'LI') out.push('- ' + txt);
      else out.push(txt);
    });
    return out.join('\n').replace(/\n{3,}/g, '\n\n').trim();
  }

  /* ------------------------------------------------------------ init */
  function bind() {
    document.addEventListener('input', function (e) {
      var p = e.target.getAttribute && e.target.getAttribute('data-path');
      if (!p) return;
      setPath(p, e.target.value);
      renderCV(); save();
      if (document.getElementById('cvAtsPanel') && !document.getElementById('cvAtsPanel').hidden) renderATS();
    });
    document.addEventListener('click', function (e) {
      var add = e.target.closest && e.target.closest('[data-add]');
      if (add) {
        var key = add.getAttribute('data-add');
        var empty = { experience: { role: '', company: '', city: '', from: '', to: '', bullets: '' },
          education: { degree: '', school: '', city: '', from: '', to: '', notes: '' },
          certs: { name: '', issuer: '', year: '' }, languages: { name: '', level: '' },
          courses: { name: '', provider: '', year: '' }, projects: { name: '', desc: '', link: '' } }[key] || '';
        state[key] = state[key] || [];
        state[key].push(key === 'skills' ? '' : clone(empty));
        renderLists(); syncStatic(); renderCV(); save();
        return;
      }
      var del = e.target.closest && e.target.closest('[data-del]');
      if (del) {
        var k = del.getAttribute('data-del');
        state[k].splice(+del.getAttribute('data-i'), 1);
        renderLists(); syncStatic(); renderCV(); save();
        return;
      }
      var tab = e.target.closest && e.target.closest('[data-tab]');
      if (tab) {
        document.querySelectorAll('[data-tab]').forEach(function (b) { b.setAttribute('aria-selected', b === tab ? 'true' : 'false'); });
        document.querySelectorAll('[data-panel]').forEach(function (p) {
          if (p.getAttribute('data-panel') === tab.getAttribute('data-tab')) p.removeAttribute('hidden');
          else p.setAttribute('hidden', '');
        });
        if (tab.getAttribute('data-tab') === 'ats') renderATS();
        return;
      }
      var act = e.target.closest && e.target.closest('[data-act]');
      if (!act) return;
      var a = act.getAttribute('data-act');
      if (a === 'print') window.print();
      if (a === 'doc') download(new Blob(['\ufeff' + cvHTML()], { type: 'application/msword' }), fileName('doc'));
      if (a === 'txt') download(new Blob(['\ufeff' + plainText()], { type: 'text/plain;charset=utf-8' }), fileName('txt'));
      if (a === 'copy') {
        var txt = plainText();
        var done = function () { act.textContent = 'اتنسخ ✓'; setTimeout(function () { act.textContent = 'نسخ السيرة كنص'; }, 1400); };
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).then(done, function () {});
        else { var ta = document.createElement('textarea'); ta.value = txt; document.body.appendChild(ta); ta.select(); document.execCommand('copy'); ta.remove(); done(); }
      }
      if (a === 'json') download(new Blob([JSON.stringify(state, null, 1)], { type: 'application/json' }), fileName('json'));
      if (a === 'lang') {
        state.lang = state.lang === 'ar' ? 'en' : 'ar';
        document.documentElement.setAttribute('dir', state.lang === 'ar' ? 'rtl' : 'ltr');
        document.documentElement.setAttribute('lang', state.lang);
        var lb = document.getElementById('cvLangLabel'); if (lb) lb.textContent = state.lang === 'ar' ? 'English' : 'العربية';
        renderLists(); syncStatic(); renderCV(); save(); renderATS();
      }
      if (a === 'tpl') {
        var which = act.getAttribute('data-tpl');
        if (confirm(state.lang === 'ar' ? 'استبدال المحتوى الحالي بالقالب؟' : 'Replace current content with the template?')) {
          state = clone(TEMPLATES[which] || TEMPLATES.ar);
          renderLists(); syncStatic(); renderCV(); renderATS(); save();
        }
      }
      if (a === 'blank') {
        if (confirm(state.lang === 'ar' ? 'بدء سيرة فارغة؟' : 'Start an empty CV?')) {
          state = blank(state.lang);
          renderLists(); syncStatic(); renderCV(); renderATS(); save();
        }
      }
      if (a === 'import') {
        var inp = document.getElementById('cvFile');
        if (inp) inp.click();
      }
    });
    var file = document.getElementById('cvFile');
    if (file) file.addEventListener('change', function () {
      var f = file.files && file.files[0];
      if (!f) return;
      var fr = new FileReader();
      fr.onload = function () {
        try {
          var j = JSON.parse(fr.result);
          if (!j || typeof j !== 'object' || !j.personal) throw new Error('bad');
          state = j;
          renderLists(); syncStatic(); renderCV(); renderATS(); save();
        } catch (e) {
          alert(state.lang === 'ar' ? 'الملف مش ملف بيانات سيرة صالح.' : 'That file is not a valid CV data file.');
        }
      };
      fr.readAsText(f);
      file.value = '';
    });
    renderLists(); syncStatic(); renderCV(); renderATS();
  }

  window.CVApp = { state: function () { return state; }, render: renderCV, plainText: plainText, cvHTML: cvHTML };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', bind);
  else bind();
})();
