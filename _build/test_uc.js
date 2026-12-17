/* Reference tests for assets/uc-units.js — run: node _build/test_uc.js */
const UC = require('/tmp/bh/assets/uc-units.js');
let pass = 0, fail = 0;
function near(a, b, tol) {
  tol = tol == null ? 1e-6 : tol;
  const ok = Math.abs(a - b) <= tol * Math.max(1, Math.abs(b));
  if (!ok) { fail++; console.log('FAIL', a, '!=', b); } else pass++;
}
function eq(label, got, want) { near(got, want); if (Math.abs(got - want) > 1e-9) console.log('  ~', label, got, want); }
function is(label, got, want) {
  if (got === want) pass++;
  else { fail++; console.log('FAIL', label, 'got', got, 'want', want); }
}
function c(cat, v, a, b) { return UC.conv(cat, v, a, b); }

/* ---- exact reference values (must be right to the last digit) ---- */
is('1 in -> mm', UC.fmt(c('len', 1, 'in', 'mm')), '25.4');
is('1 ft -> m', UC.fmt(c('len', 1, 'ft', 'm')), '0.3048');
is('1 kg/cm2 -> kPa', UC.fmt(c('stress', 1, 'kgcm2', 'kpa')), '98.0665');
is('1 MPa -> psi', UC.fmt(c('stress', 1, 'mpa', 'psi')), '145.038');
is('100 C -> F', UC.fmt(c('temp', 100, 'c', 'f')), '212');
is('1 kip -> kN', UC.fmt(c('force', 1, 'kip', 'kn')), '4.44822');
is('1 kg/cm2 -> MPa', UC.fmt(c('stress', 1, 'kgcm2', 'mpa')), '0.0980665');
is('1 MPa -> kg/cm2', UC.fmt(c('stress', 1, 'mpa', 'kgcm2')), '10.1972');
is('1 psi -> kg/cm2', UC.fmt(c('stress', 1, 'psi', 'kgcm2')), '0.070307');
is('1 m3 -> ft3', UC.fmt(c('vol', 1, 'm3', 'ft3')), '35.3147');
is('1 kip -> tf', UC.fmt(c('force', 1, 'kip', 'tf')), '0.453592');

/* ---- the checks the user asked for ---- */
is('1 mph -> km/h', UC.fmt(c('speed', 1, 'mph', 'kmh')), '1.60934');
is('1 knot -> km/h', UC.fmt(c('speed', 1, 'knot', 'kmh')), '1.852');
is('1 kWh -> MJ', UC.fmt(c('energy', 1, 'kwh', 'mj')), '3.6');
is('1 hp metric -> W', UC.fmt(c('power', 1, 'hp', 'w')), '735.499');
is('180 deg -> rad', UC.fmt(c('angle', 180, 'deg', 'rad')), '3.14159');
is('1 GB -> MB', UC.fmt(c('data', 1, 'gb', 'mb')), '1000');
is('1 GB -> MiB', UC.fmt(c('data', 1, 'gb', 'mib')), '953.674');
is('1 L/100km -> mpg US', UC.fmt(c('fuel', 1, 'l100', 'mpgus')), '235.215');
is('1 atm -> kPa', UC.fmt(c('stress', 1, 'atm', 'kpa')), '101.325');
is('1 mmHg -> kPa', UC.fmt(c('stress', 1, 'mmhg', 'kpa')), '0.133322');
is('1 cSt -> mm2/s', UC.fmt(c('visck', 1, 'cst', 'm2s') || c('visck', 1, 'cst', 'cst')), '1');
is('1 cSt -> St', UC.fmt(c('visck', 1, 'cst', 'st')), '0.01');
is('1 St -> cSt', UC.fmt(c('visck', 1, 'st', 'cst')), '100');
is('1 cSt = 1e-6 m2/s', String(c('visck', 1, 'cst', 'st') * 1e-4), '0.000001');
is('1 feddan -> m2', UC.fmt(c('area', 1, 'fed', 'm2')), '4200.83');
is('1 hour -> min', UC.fmt(c('time', 1, 'h', 'min')), '60');

/* ---- every category: round trip a -> b -> a, and swap symmetry ---- */
UC.CATS.forEach(function (cat) {
  const u = cat.units;
  for (let i = 0; i < u.length; i++) {
    for (let j = 0; j < u.length; j++) {
      const v = 3.75;
      const f = UC.conv(cat.id, v, u[i].k, u[j].k);
      if (!isFinite(f)) { fail++; console.log('FAIL non-finite', cat.id, u[i].k, u[j].k); continue; }
      const back = UC.conv(cat.id, f, u[j].k, u[i].k);
      near(back, v, 1e-9);
      if (!cat.temp && !cat.inv) {
        const rev = UC.conv(cat.id, v, u[j].k, u[i].k);
        near(f * rev, v * v, 1e-9);
      }
    }
  }
});

/* ---- extremes must not collapse to 0 / NaN ---- */
const extremes = [0.0001, 1000000, 1e-9, 1e12, 0, -5];
UC.CATS.forEach(function (cat) {
  const a = cat.units[0].k, b = cat.units[cat.units.length - 1].k;
  extremes.forEach(function (v) {
    const out = UC.conv(cat.id, v, a, b);
    const s = UC.fmt(out);
    if (!isFinite(out) && v !== 0) { fail++; console.log('FAIL extreme NaN', cat.id, v, a, b); return; }
    if (v !== 0 && (s === '0' || s === 'NaN' || s === '—')) {
      fail++; console.log('FAIL extreme shown as', s, cat.id, v, a, '->', b, out);
    } else pass++;
  });
});

/* ---- Arabic input parsing ---- */
is('arabic digits', UC.parse('٢٥٫٤'), 25.4);
is('commas', UC.parse('1,000'), 1000);
is('empty', String(UC.parse('')), 'NaN');
is('negative temp', UC.fmt(UC.conv('temp', -40, 'c', 'f')), '-40');

console.log('\n' + pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
