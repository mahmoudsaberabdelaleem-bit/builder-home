/* فحص السيرة الذاتية لقارئ ATS — قواعد معلنة، كل ملاحظة معاها سببها.
   لا يعتمد على أي مكتبة. */
var ATS = (function () {
  var MONTH = /^(19|20)\d{2}(-(0[1-9]|1[0-2]))?$/;

  function words(s) {
    return String(s || '').trim().split(/\s+/).filter(function (w) { return w.length > 1; }).length;
  }
  function allText(cv) {
    var p = cv.personal || {}, out = [];
    out.push(p.name, p.title, p.email, p.phone, p.city, p.linkedin, p.portfolio, cv.summary);
    (cv.experience || []).forEach(function (e) {
      out.push(e.role, e.company, e.bullets);
    });
    (cv.education || []).forEach(function (e) { out.push(e.degree, e.school, e.notes); });
    (cv.skills || []).forEach(function (s) { out.push(s); });
    (cv.certs || []).forEach(function (c) { out.push(c.name, c.issuer); });
    (cv.languages || []).forEach(function (l) { out.push(l.name, l.level); });
    (cv.courses || []).forEach(function (c) { out.push(c.name, c.provider); });
    (cv.projects || []).forEach(function (c) { out.push(c.name, c.desc); });
    return out.filter(Boolean).join(' ');
  }

  function check(cv) {
    cv = cv || {};
    var ar = (cv.lang || 'ar') === 'ar';
    var p = cv.personal || {};
    var res = [];
    function add(id, level, title, why) { res.push({ id: id, level: level, title: title, why: why }); }

    /* 1. بيانات الاتصال */
    var missing = [];
    if (!p.name) missing.push(ar ? 'الاسم' : 'name');
    if (!p.email) missing.push(ar ? 'البريد' : 'email');
    if (!p.phone) missing.push(ar ? 'الهاتف' : 'phone');
    if (!p.city) missing.push(ar ? 'المدينة' : 'city');
    if (missing.length) {
      add('contact', 'bad', (ar ? 'بيانات اتصال ناقصة: ' : 'Missing contact details: ') + missing.join('، '),
        ar ? 'قارئ ATS بيدور على الاسم والبريد والهاتف والمدينة في أول السيرة؛ لو واحدة ناقصة السيرة ممكن تترفض قبل ما حد يقراها.'
           : 'ATS parsers look for name, email, phone and city at the top; a missing field can get the CV rejected before a human sees it.');
    } else {
      add('contact', 'good', ar ? 'بيانات الاتصال كاملة' : 'Contact details complete',
        ar ? 'الاسم والبريد والهاتف والمدينة موجودين وبيتقرأوا كنص عادي.' : 'Name, email, phone and city are present as plain text.');
    }
    if (p.email && !/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(p.email)) {
      add('email', 'warn', ar ? 'صيغة البريد غريبة' : 'Email format looks off',
        ar ? 'البريد مش بصيغة name@domain.com، والقارئ ممكن ميتعرفش عليه.' : 'The email is not name@domain.com, so the parser may not recognise it.');
    }

    /* 2. عناوين الأقسام */
    var need = [];
    if (!cv.summary) need.push(ar ? 'الملخص المهني' : 'summary');
    if (!(cv.experience || []).length) need.push(ar ? 'الخبرات' : 'experience');
    if (!(cv.education || []).length) need.push(ar ? 'التعليم' : 'education');
    if (!(cv.skills || []).length) need.push(ar ? 'المهارات' : 'skills');
    if (need.length) {
      add('sections', 'warn', (ar ? 'أقسام أساسية فاضية: ' : 'Core sections empty: ') + need.join('، '),
        ar ? 'السيرة بتتقرأ بعناوين قياسية (الملخص، الخبرات، التعليم، المهارات). القسم الفاضي بيتشال من التصدير، والقارئ بيعتبر السيرة ناقصة.'
           : 'CVs are parsed by standard headings. Empty sections are dropped from the export and the parser treats the CV as incomplete.');
    } else {
      add('sections', 'good', ar ? 'الأقسام القياسية موجودة' : 'Standard sections present',
        ar ? 'الملخص والخبرات والتعليم والمهارات بعناوين معروفة، ودي أسهل حاجة القارئ بيلاقيها.' : 'Summary, experience, education and skills use recognised headings.');
    }

    /* 3. مفيش جداول/أعمدة/صور */
    add('layout', 'good', ar ? 'التخطيط عمود واحد بدون جداول أو صور' : 'Single-column layout, no tables or images',
      ar ? 'التصدير بيطلع نص في عمود واحد من غير جداول ولا أعمدة ولا صور ولا أيقونات — ده أهم شرط إن القارئ يقرأ السيرة بالترتيب الصح.'
         : 'The export is single-column plain text with no tables, columns, images or icons — the main reason parsers read it in the right order.');

    /* 4. الطول */
    var w = words(allText(cv));
    var pages = w / 450;
    if (w === 0) {
      add('length', 'warn', ar ? 'السيرة فاضية' : 'CV is empty',
        ar ? 'مفيش نص كفاية. ابدأ من قالب جاهز وعدّل عليه.' : 'Not enough text. Start from a template and edit it.');
    } else if (pages > 2.1) {
      add('length', 'warn', (ar ? 'طويلة: حوالي ' : 'Too long: about ') + pages.toFixed(1) + (ar ? ' صفحة' : ' pages'),
        ar ? 'المفروض سيرة المهندس تبقى صفحة أو اتنين. الطول الزيادة بيخلي القارئ يفقد الأقسام المهمة، والناس بتمل.' 
           : 'An engineer CV should be one or two pages. Extra length buries the important sections.');
    } else {
      add('length', 'good', (ar ? 'الطول مناسب: حوالي ' : 'Length is fine: about ') + (pages < 0.6 ? 1 : Math.round(pages)) + (ar ? ' صفحة · ' : ' page(s) · ') + w + (ar ? ' كلمة' : ' words'),
        ar ? 'الطول في حدود صفحة إلى صفحتين، وده اللي بيتقرأ كامل.' : 'Within the one-to-two page range that gets read in full.');
    }

    /* 5. صيغة التواريخ */
    var dates = [];
    (cv.experience || []).forEach(function (e) { dates.push(e.from, e.to); });
    (cv.education || []).forEach(function (e) { dates.push(e.from, e.to); });
    (cv.certs || []).forEach(function (c) { dates.push(c.year); });
    (cv.courses || []).forEach(function (c) { dates.push(c.year); });
    dates = dates.filter(function (d) { return d && d !== 'present' && d !== 'الآن'; });
    var bad = dates.filter(function (d) { return !MONTH.test(String(d)); });
    if (bad.length) {
      add('dates', 'warn', (ar ? 'صيغة تواريخ غير موحدة: ' : 'Inconsistent dates: ') + bad.slice(0, 4).join('، '),
        ar ? 'استخدم YYYY-MM أو YYYY لكل التواريخ. الصيغ المختلفة (شهر بالعربي مع سنة لوحدها) بتتلخبط في القارئ وبتطلع ترتيب زمني غلط.'
           : 'Use YYYY-MM or YYYY everywhere. Mixed formats confuse the parser and produce a wrong timeline.');
    } else if (dates.length) {
      add('dates', 'good', ar ? 'التواريخ موحدة (YYYY-MM)' : 'Dates are consistent (YYYY-MM)',
        ar ? 'كل التواريخ بنفس الصيغة، فالقارئ بيرتب الخبرة صح.' : 'All dates share one format, so the parser orders experience correctly.');
    }

    /* 6. الملخص */
    var sw = words(cv.summary);
    if (sw && (sw < 25 || sw > 150)) {
      add('summary', 'warn', (ar ? 'طول الملخص ' : 'Summary length ') + sw + (ar ? ' كلمة' : ' words'),
        ar ? 'الملخص المفروض ٣٠–١٠٠ كلمة: جملتين عن التخصص وسنوات الخبرة وأهم إنجاز. الأقصر مبيفيدش والأطول بيتوه.'
           : 'Aim for 30–100 words: specialisation, years of experience, one achievement.');
    }

    /* 7. المهارات */
    var sk = (cv.skills || []).filter(Boolean);
    var uniq = sk.filter(function (s, i) { return sk.findIndex(function (x) { return String(x).toLowerCase() === String(s).toLowerCase(); }) === i; });
    if (sk.length < 6) {
      add('skills', 'warn', (ar ? 'مهارات قليلة (' : 'Few skills (') + sk.length + ')',
        ar ? 'الفلتر بيدور على كلمات مفتاحية من الوصف الوظيفي. أقل من ٦ مهارات بيقلل فرص المطابقة؛ اكتب ٨–١٤ مهارة حقيقية (برامج، أكواد، أنظمة).'
           : 'Filters match keywords from the job description. Under six skills lowers your match rate; list 8–14 real ones.');
    } else {
      add('skills', 'good', (ar ? 'المهارات كافية (' : 'Skills look sufficient (') + sk.length + ')',
        ar ? 'عدد المهارات في المدى اللي بيغطي كلمات مفتاحية من غير حشو.' : 'Enough keywords without padding.');
    }
    if (uniq.length !== sk.length) {
      add('dupes', 'warn', ar ? 'مهارات مكررة' : 'Duplicate skills',
        ar ? 'التكرار بيوسّع السيرة من غير فايدة، وممكن يبان حشو.' : 'Duplicates add length and look like padding.');
    }

    /* 8. الإنجازات بالأرقام */
    var bullets = [];
    (cv.experience || []).forEach(function (e) { if (e.bullets) bullets.push(e.bullets); });
    var withNums = bullets.filter(function (b) { return /\d/.test(b); }).length;
    if (bullets.length && withNums === 0) {
      add('numbers', 'warn', ar ? 'مفيش أرقام في وصف الخبرة' : 'No numbers in experience',
        ar ? 'أضف أرقام: كمية منفذة، مساحة مشروع، نسبة توفير، عدد أفراد. الأرقام بتميزك عن أي سيرة تانية.'
           : 'Add numbers: quantities, project size, savings, team size.');
    } else if (bullets.length) {
      add('numbers', 'good', ar ? 'فيه إنجازات بأرقام' : 'Achievements include numbers',
        ar ? 'الأرقام في وصف الخبرة بتخلي السيرة مقنعة وقابلة للتحقق.' : 'Numbers make the experience concrete.');
    }

    var bad_n = res.filter(function (r) { return r.level === 'bad'; }).length;
    var warn_n = res.filter(function (r) { return r.level === 'warn'; }).length;
    return { items: res, words: w, pages: pages, score: Math.max(0, 100 - bad_n * 25 - warn_n * 8),
             ok: bad_n === 0 && warn_n === 0 };
  }
  return { check: check, words: words, allText: allText };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = ATS;
