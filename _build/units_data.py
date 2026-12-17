#!/usr/bin/env python3
"""Unit tables for /tools/unit-converter/. Single source of truth: the page,
the JS engine (assets/uc-units.js) and the reference table are generated from it.

unit tuple = (key, arabic name, symbol, factor to the category base unit)
flags: temp=True  -> affine (temperature), inv=True -> reciprocal (fuel economy)
"""
import math

CATS = [
    dict(id='len', name='الطول', d=('m', 'ft'), units=[
        ('mm', 'مليمتر', 'mm', 0.001), ('cm', 'سنتيمتر', 'cm', 0.01),
        ('m', 'متر', 'm', 1.0), ('km', 'كيلومتر', 'km', 1000.0),
        ('in', 'بوصة', 'in', 0.0254), ('ft', 'قدم', 'ft', 0.3048),
        ('yd', 'ياردة', 'yd', 0.9144), ('mi', 'ميل', 'mi', 1609.344),
    ]),
    dict(id='area', name='المساحة', d=('m2', 'ft2'), units=[
        ('mm2', 'مليمتر مربع', 'mm²', 1e-6), ('cm2', 'سنتيمتر مربع', 'cm²', 1e-4),
        ('m2', 'متر مربع', 'm²', 1.0), ('km2', 'كيلومتر مربع', 'km²', 1e6),
        ('in2', 'بوصة مربعة', 'in²', 0.00064516), ('ft2', 'قدم مربعة', 'ft²', 0.09290304),
        ('yd2', 'ياردة مربعة', 'yd²', 0.83612736), ('ha', 'هكتار', 'ha', 10000.0),
        ('fed', 'فدان (مصري)', 'feddan', 4200.833), ('qir', 'قيراط أرض', 'qirat', 175.034),
    ]),
    dict(id='vol', name='الحجم', d=('m3', 'ft3'), units=[
        ('mm3', 'مليمتر مكعب', 'mm³', 1e-9), ('cm3', 'سنتيمتر مكعب (مل)', 'cm³', 1e-6),
        ('l', 'لتر', 'L', 0.001), ('m3', 'متر مكعب', 'm³', 1.0),
        ('in3', 'بوصة مكعبة', 'in³', 1.6387064e-5), ('ft3', 'قدم مكعبة', 'ft³', 0.028316846592),
        ('yd3', 'ياردة مكعبة', 'yd³', 0.764554857984), ('gal', 'جالون أمريكي', 'gal', 0.003785411784),
    ]),
    dict(id='mass', name='الوزن والكتلة', d=('kg', 'lb'), units=[
        ('g', 'جرام', 'g', 0.001), ('kg', 'كيلوجرام', 'kg', 1.0),
        ('t', 'طن متري', 't', 1000.0), ('lb', 'رطل', 'lb', 0.45359237),
        ('oz', 'أونصة', 'oz', 0.028349523125), ('ukton', 'طن إنجليزي', 'long ton', 1016.0469088),
    ]),
    dict(id='force', name='القوة', d=('kn', 'tf'), units=[
        ('n', 'نيوتن', 'N', 1.0), ('kn', 'كيلونيوتن', 'kN', 1000.0),
        ('kgf', 'كيلوجرام-قوة', 'kgf', 9.80665), ('tf', 'طن-قوة', 'tf', 9806.65),
        ('lbf', 'رطل-قوة', 'lbf', 4.4482216152605), ('kip', 'كيب', 'kip', 4448.2216152605),
    ]),
    dict(id='stress', name='الإجهاد والضغط', d=('mpa', 'kgcm2'), units=[
        ('pa', 'باسكال', 'Pa', 1.0), ('kpa', 'كيلوباسكال', 'kPa', 1000.0),
        ('mpa', 'ميجاباسكال', 'MPa', 1e6), ('nmm2', 'نيوتن/مم²', 'N/mm²', 1e6),
        ('kgcm2', 'كيلوجرام/سم²', 'kg/cm²', 98066.5), ('bar', 'بار', 'bar', 1e5),
        ('psi', 'رطل/بوصة مربعة', 'psi', 6894.757293168361), ('tm2', 'طن/م²', 't/m²', 9806.65),
        ('atm', 'ضغط جوي', 'atm', 101325.0), ('mmhg', 'ملليمتر زئبق', 'mmHg', 133.322387415),
        ('torr', 'تور', 'Torr', 133.32236842105263),
    ]),
    dict(id='density', name='الكثافة', d=('kgm3', 'lbft3'), units=[
        ('kgm3', 'كيلوجرام/م³', 'kg/m³', 1.0), ('tm3', 'طن/م³', 't/m³', 1000.0),
        ('gcm3', 'جرام/سم³', 'g/cm³', 1000.0), ('lbft3', 'رطل/قدم³', 'lb/ft³', 16.01846337396),
    ]),
    dict(id='moment', name='عزم الانحناء', d=('knm', 'kgm'), units=[
        ('nm', 'نيوتن.متر', 'N·m', 1.0), ('knm', 'كيلونيوتن.متر', 'kN·m', 1000.0),
        ('kgm', 'كيلوجرام.متر', 'kgf·m', 9.80665), ('kipft', 'كيب.قدم', 'kip·ft', 1355.81794833),
        ('lbft', 'رطل.قدم', 'lbf·ft', 1.35581794833),
    ]),
    dict(id='flow', name='معدل التصرف', d=('m3h', 'ls'), units=[
        ('ls', 'لتر/ثانية', 'L/s', 0.001), ('m3s', 'متر مكعب/ثانية', 'm³/s', 1.0),
        ('m3h', 'متر مكعب/ساعة', 'm³/h', 1 / 3600.0), ('gpm', 'جالون/دقيقة', 'gpm', 0.003785411784 / 60),
    ]),
    dict(id='temp', name='درجة الحرارة', d=('c', 'f'), temp=True, units=[
        ('c', 'مئوية', '°C', 0.0), ('f', 'فهرنهايت', '°F', 0.0), ('k', 'كلفن', 'K', 0.0),
    ]),
    dict(id='speed', name='السرعة', d=('kmh', 'ms'), units=[
        ('ms', 'متر/ثانية', 'm/s', 1.0), ('kmh', 'كيلومتر/ساعة', 'km/h', 1 / 3.6),
        ('mph', 'ميل/ساعة', 'mph', 0.44704), ('knot', 'عقدة', 'kn', 1852 / 3600.0),
        ('fts', 'قدم/ثانية', 'ft/s', 0.3048),
    ]),
    dict(id='energy', name='الطاقة', d=('kwh', 'mj'), units=[
        ('j', 'جول', 'J', 1.0), ('kj', 'كيلوجول', 'kJ', 1000.0), ('mj', 'ميجاجول', 'MJ', 1e6),
        ('cal', 'كالوري', 'cal', 4.184), ('kcal', 'كيلوكالوري', 'kcal', 4184.0),
        ('wh', 'واط.ساعة', 'Wh', 3600.0), ('kwh', 'كيلوواط.ساعة', 'kWh', 3.6e6),
        ('btu', 'وحدة حرارية بريطانية', 'BTU', 1055.05585262),
        ('ev', 'إلكترون فولت', 'eV', 1.602176634e-19),
    ]),
    dict(id='power', name='القدرة', d=('kw', 'hp'), units=[
        ('w', 'واط', 'W', 1.0), ('kw', 'كيلوواط', 'kW', 1000.0), ('mw', 'ميجاواط', 'MW', 1e6),
        ('hp', 'حصان متري', 'PS', 735.49875), ('hpm', 'حصان ميكانيكي', 'hp', 745.6998715822702),
        ('btuh', 'وحدة حرارية/ساعة', 'BTU/h', 0.2930710701722222),
    ]),
    dict(id='time', name='الزمن', d=('h', 'min'), units=[
        ('s', 'ثانية', 's', 1.0), ('min', 'دقيقة', 'min', 60.0), ('h', 'ساعة', 'h', 3600.0),
        ('d', 'يوم', 'd', 86400.0), ('wk', 'أسبوع', 'wk', 604800.0),
        ('mo', 'شهر (٣٠٫٤٤ يوم)', 'mo', 2630016.0), ('yr', 'سنة (٣٦٥٫٢٥ يوم)', 'yr', 31557600.0),
    ]),
    dict(id='angle', name='الزاوية', d=('deg', 'rad'), units=[
        ('deg', 'درجة', '°', math.pi / 180), ('rad', 'راديان', 'rad', 1.0),
        ('grad', 'جراد', 'gon', math.pi / 200), ('arcmin', 'دقيقة قوسية', "'", math.pi / 10800),
        ('arcsec', 'ثانية قوسية', '"', math.pi / 648000),
    ]),
    dict(id='data', name='البيانات', d=('gb', 'mb'), units=[
        ('bit', 'بت', 'bit', 1.0), ('byte', 'بايت', 'B', 8.0),
        ('kb', 'كيلوبايت (1000 بايت)', 'kB', 8000.0), ('mb', 'ميجابايت', 'MB', 8e6),
        ('gb', 'جيجابايت', 'GB', 8e9), ('tb', 'تيرابايت', 'TB', 8e12),
        ('kib', 'كيب بايت (1024 بايت)', 'KiB', 8192.0), ('mib', 'ميب بايت', 'MiB', 8388608.0),
    ]),
    dict(id='freq', name='التردد', d=('mhz', 'hz'), units=[
        ('hz', 'هرتز', 'Hz', 1.0), ('khz', 'كيلوهرتز', 'kHz', 1e3),
        ('mhz', 'ميجاهرتز', 'MHz', 1e6), ('ghz', 'جيجاهرتز', 'GHz', 1e9),
    ]),
    dict(id='current', name='التيار الكهربي', d=('a', 'ma'), units=[
        ('a', 'أمبير', 'A', 1.0), ('ma', 'مللي أمبير', 'mA', 0.001),
    ]),
    dict(id='voltage', name='الجهد الكهربي', d=('v', 'mv'), units=[
        ('v', 'فولت', 'V', 1.0), ('mv', 'مللي فولت', 'mV', 0.001), ('kv', 'كيلوفولت', 'kV', 1000.0),
    ]),
    dict(id='resistance', name='المقاومة الكهربية', d=('ohm', 'kohm'), units=[
        ('ohm', 'أوم', 'Ω', 1.0), ('kohm', 'كيلو أوم', 'kΩ', 1000.0), ('mohm', 'ميجا أوم', 'MΩ', 1e6),
    ]),
    dict(id='charge', name='الشحنة الكهربية', d=('ah', 'c'), units=[
        ('c', 'كولوم', 'C', 1.0), ('ah', 'أمبير.ساعة', 'Ah', 3600.0),
    ]),
    dict(id='lux', name='الإضاءة', d=('lux', 'fc'), units=[
        ('lux', 'لوكس', 'lx', 1.0), ('fc', 'فوت-كاندل', 'fc', 10.763910416709722),
        ('lm2', 'لومن/م²', 'lm/m²', 1.0),
    ]),
    dict(id='viscd', name='اللزوجة الديناميكية', d=('pas', 'cp'), units=[
        ('pas', 'باسكال.ثانية', 'Pa·s', 1.0), ('poise', 'بواز', 'P', 0.1),
        ('cp', 'سنتيبواز', 'cP', 0.001),
    ]),
    dict(id='visck', name='اللزوجة الحركية', d=('cst', 'st'), units=[
        ('st', 'ستوكس', 'St', 1e-4), ('cst', 'سنتيستوكس', 'cSt', 1e-6),
    ]),
    dict(id='fuel', name='استهلاك الوقود', d=('l100', 'mpgus'), inv=True, units=[
        ('l100', 'لتر/١٠٠ كم', 'L/100km', 0.0), ('kml', 'كم/لتر', 'km/L', 0.0),
        ('mpgus', 'ميل/جالون أمريكي', 'mpg (US)', 0.0), ('mpguk', 'ميل/جالون إنجليزي', 'mpg (UK)', 0.0),
    ]),
    dict(id='cook', name='مقاييس الطبخ', d=('cup', 'ml'), approx=True, units=[
        ('cup', 'كوب', 'cup', 240.0), ('tbsp', 'ملعقة كبيرة', 'tbsp', 15.0),
        ('tsp', 'ملعقة صغيرة', 'tsp', 5.0), ('ml', 'ملليلتر', 'mL', 1.0),
        ('l', 'لتر', 'L', 1000.0), ('g', 'جرام (ماء)', 'g', 1.0),
        ('oz', 'أونصة (ماء)', 'oz', 29.5735295625), ('lb', 'رطل (ماء)', 'lb', 453.59237),
    ]),
]

# km per litre for one unit of the fuel category
FUEL_KML = {'l100': None, 'kml': 1.0, 'mpgus': 1.609344 / 3.785411784,
            'mpguk': 1.609344 / 4.54609}

REF = [
    ('len', 1, 'in', 'mm'), ('len', 1, 'ft', 'm'),
    ('vol', 1, 'm3', 'ft3'), ('area', 1, 'fed', 'm2'),
    ('mass', 1, 't', 'kg'), ('force', 1, 'kip', 'tf'),
    ('stress', 1, 'kgcm2', 'kpa'), ('stress', 1, 'kgcm2', 'mpa'),
    ('stress', 1, 'mpa', 'kgcm2'), ('stress', 1, 'mpa', 'psi'),
    ('stress', 1, 'psi', 'kgcm2'), ('stress', 1, 'atm', 'kpa'),
    ('speed', 1, 'mph', 'kmh'), ('power', 1, 'hp', 'w'),
    ('energy', 1, 'kwh', 'mj'), ('fuel', 1, 'l100', 'mpgus'),
]


def cat(cat_id):
    return next(c for c in CATS if c['id'] == cat_id)


def umap(c):
    return {u[0]: u for u in c['units']}


def convert(cat_id, value, a, b):
    c = cat(cat_id)
    if c.get('temp'):
        cv = value if a == 'c' else ((value - 32.0) * 5.0 / 9.0 if a == 'f' else value - 273.15)
        if b == 'c':
            return cv
        return cv * 9.0 / 5.0 + 32.0 if b == 'f' else cv + 273.15
    if c.get('inv'):
        kml = 100.0 / value if a == 'l100' else value * FUEL_KML[a]
        if b == 'l100':
            return 100.0 / kml
        return kml / FUEL_KML[b]
    m = umap(c)
    return value * m[a][3] / m[b][3]


def fmt(x):
    if x != x or x in (float('inf'), float('-inf')):
        return '—'
    if x == 0:
        return '0'
    ax = abs(x)
    if ax >= 1e9 or ax < 1e-6:
        return '%.6e' % x
    d = max(0, 6 - int(math.floor(math.log10(ax))) - 1)
    s = '%.*f' % (min(d, 12), x)
    if '.' in s:
        s = s.rstrip('0').rstrip('.')
    return s
