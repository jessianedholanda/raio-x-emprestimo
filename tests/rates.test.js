// Compares the site's monthly rate with the total effective cost (CET) each source published.
// Run: node --test
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');

const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const { taxa, raiox } = new Function(html.split('/*CALC*/')[1].split('/*FIM*/')[0] + ';return { taxa, raiox };')();

const monthly = (annual) => ((1 + annual / 100) ** (1 / 12) - 1) * 100;
const equal = (n, v, first = 1) => Array.from({ length: n }, (_, i) => ({ t: i + first, v }));

// name, principal, installments, installment value, published CET (% a month), tolerance in percentage points
const reproduced = [
  ['Personal, Aro', 500, 4, 176.97, 15.52, 0.05],
  ['Vehicle, BYD illustration', 95405.6, 48, 3191.84, monthly(28.74), 0.05],
  ['INSS payroll, Agibank', 2332.08, 96, 53.27, monthly(25.99), 0.05],
  ['Civil servant payroll, Inter', 20000, 96, 408.17, 1.57, 0.05],
  ['Private payroll, 48 installments', 5000, 48, 318.61, 5.98, 0.05],
  ['Mortgage, Caixa, fixed installment', 350000, 360, 3425.45, monthly(12.44), 0.05],
];
for (const [name, pv, n, v, cet, tolerance] of reproduced) {
  test(name, () => assert.ok(Math.abs(taxa(pv, equal(n, v)) * 100 - cet) <= tolerance));
}

// The source does not state the first due date. A first payment three months after the loan matches the published CET.
test('Personal, Itau, inferred grace period', () => {
  const rate = taxa(5000, equal(18, 465.77, 3)) * 100;
  assert.ok(Math.abs(rate - monthly(77.15)) <= 0.05);
});

// Known mismatches. These record the gap so a future fix is visible.
test('Known gap: private payroll, Creediti', () => {
  assert.ok(Math.abs(taxa(4108.96, equal(18, 430.75, 4)) * 100 - 5.54) <= 0.01); // published 5.83
});
test('Known gap: vehicle-backed loan', () => {
  assert.ok(Math.abs(taxa(1000, equal(6, 237.91)) * 100 - 11.22) <= 0.01); // published 13.10
});

test('Interest paid never exceeds the amount paid', () => {
  const loan = equal(48, 318.61);
  for (let paid = 0; paid <= 48; paid++) {
    const r = raiox(5000, loan.slice(0, paid), loan.slice(paid));
    assert.ok(r.jurosPagos <= r.pago + 1e-9);
  }
});

// Grace periods. Each case builds a loan with a known rate, then recovers it from one installment.
const { plano } = new Function(html.split('/*CALC*/')[1].split('/*FIM*/')[0] + ';return { plano };')();

for (const type of ['sac', 'igual']) for (const interestOnly of [true, false]) for (const grace of [0, 1, 6, 17]) {
  test(`Grace ${grace}, ${type}, ${interestOnly ? 'interest paid' : 'interest added to the debt'}`, () => {
    const i = 0.0095, pv = 350000, n = 360;
    let debt = pv;
    const flows = [];
    for (let m = 1; m <= grace; m++) {
      if (interestOnly) flows.push(debt * i); else { debt *= 1 + i; flows.push(0); }
    }
    const start = debt;
    for (let x = 1; x <= n; x++) {
      const v = type === 'sac' ? start / n + debt * i : (start * i) / (1 - (1 + i) ** -n);
      debt = debt * (1 + i) - v;
      flows.push(v);
    }
    assert.ok(Math.abs(debt) < 0.01); // the reference schedule pays the loan off

    for (const paid of [0, 1, 60, 359]) {
      const seen = flows[grace + Math.max(1, paid) - 1];
      const p = plano(type, pv, n, seen, paid, grace, interestOnly);
      const all = [...p.car, ...p.par];
      assert.ok(Math.abs(p.i - i) < 1e-7);
      assert.ok(Math.abs(taxa(pv, all) - i) < 1e-7);
      const total = flows.reduce((a, b) => a + b, 0);
      assert.ok(Math.abs(all.reduce((a, b) => a + b.v, 0) - total) < 1);
    }
  });
}

// Payoff. R$5,000 received, with the IOF tax added to the debt.
// Values from @Eduardo-Ferraz's review: https://github.com/Tokens4Humanity/taxdaq/pull/16
const { quitar, taxaValida, lerTaxa } = new Function(html.split('/*CALC*/')[1].split('/*FIM*/')[0] + ';return { quitar, taxaValida, lerTaxa };')();
for (const [rate, count, installment, paid, low, rule] of [
  [0.0675, 24, 439.63, 6, 4392, 4503],
  [0.035, 48, 223.73, 12, 4419, 4540],
  [0.0182, 96, 114.35, 24, 4444, 4568],
]) {
  test(`Payoff at the contract rate: ${count} installments`, () => {
    const flows = equal(count, installment), due = flows.slice(paid);
    const r = raiox(5000, flows.slice(0, paid), due);
    assert.ok(Math.abs(r.saldo - low) <= 1);
    assert.ok(Math.abs(quitar(due, r.t0, rate) - rule) <= 1);
    assert.ok(taxaValida(rate, r.r));
  });
}
test('A contract rate above the full cost is refused, and both decimal marks are read', () => {
  assert.ok(taxaValida(0.0182, 0.0181)); // rounding
  for (const r of [0.0216, 0.24, NaN, -0.01]) assert.equal(taxaValida(r, 0.0192), false);
  for (const typed of ['1,825', '1.825', '1,825%']) assert.ok(Math.abs(lerTaxa(typed) - 0.01825) < 1e-12);
  assert.ok(Number.isNaN(lerTaxa('abc')));
});
