import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
const {subdivision, proposal} = createRequire(import.meta.url)('../js/builder-math.js');

const lot = {sale:180000, costs:9000, release:125000, start:60000};
test('subdivision distinguishes the peak shortfall, debt payoff and final proceeds', () => {
  const result = subdivision(2000000, Array(20).fill(lot));
  assert.deepEqual(result.schedule[0], {net:46000, cash:-14000, payment:125000, debt:1875000});
  assert.equal(result.lowAt, 16);
  assert.equal(result.paidOffAt, 16);
  assert.equal(result.schedule[16].payment, 0);
  assert.equal(result.funding, 224000);
  assert.equal(result.cash, 220000);
  const premium = {...lot, sale:300000};
  assert.equal(subdivision(250000, [premium,lot]).funding, 0);
  assert.equal(subdivision(250000, [lot,premium]).funding, 14000);
  assert.equal(subdivision(300000, [lot,lot]).schedule[1].payment,175000);
  assert.equal(subdivision(100000, [lot]).schedule[0].payment,100000);
  assert.equal(subdivision(0, [{...lot,sale:9000.05,start:0.04}]).cash,0.01);
  assert.equal(subdivision(-1, [lot]),null);
  assert.equal(subdivision(10, []),null);
  assert.equal(subdivision(10, [{...lot,costs:NaN}]),null);
});

const project = {cost:2000000, uses:1700000, value:3000000, months:12};
const offer = {loan:1500000, average:900000, rate:9, points:2, reserve:75000, fees:0};
test('construction quotes compare leverage, charges and reserve without counting interest twice', () => {
  const a = proposal(project,offer);
  assert.deepEqual(a,{ltc:75, ltv:50, gap:200000, interest:81000, charge:30000, total:111000,
    unreserved:1425000, uncovered:6000});
  const b = proposal(project,{loan:1600000,average:960000,rate:10,points:1,reserve:90000,fees:0});
  assert.equal(b.total,112000);
  assert.equal(b.gap,100000);
  assert.equal(proposal({...project,months:6},{...offer,fees:5000}).total,75500);
  assert.equal(proposal(project,{...offer,reserve:100000}).uncovered,0);
  for (const invalid of [{average:1500001},{loan:0},{points:-1},{rate:101},{fees:Infinity},{reserve:1500001}])
    assert.equal(proposal(project,{...offer,...invalid}), null);
  assert.equal(proposal({...project,months:1.5},offer), null);
});
