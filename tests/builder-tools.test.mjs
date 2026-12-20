import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
const {subdivision, proposal, workingCapital} = createRequire(import.meta.url)('../js/builder-math.js');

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

const phases = [{bill:90000, paid:1, gross:90000, received:10}, {bill:70000, paid:15, gross:70000, received:24}];
test('a delayed draw changes peak working capital, while net receipts stay the same', () => {
  const base = workingCapital(100000,10,0,phases);
  const late = workingCapital(100000,10,14,phases);
  assert.equal(base.gap,0);
  assert.equal(base.schedule[2][4],21000);
  assert.equal(late.gap,60000);
  assert.equal(late.peakDay,15);
  assert.equal(late.held,16000);
  assert.equal(late.end,84000);
  assert.equal(base.end,late.end);
  assert.deepEqual(workingCapital(100000,10,14,[...phases].reverse()),late);
});
test('same-day receipts follow bills and an excluded deposit stays unfunded', () => {
  const result = workingCapital(0,0,0,[{bill:100.02, paid:2,gross:100.02,received:2},{bill:0.01,paid:2,gross:0,received:0}]);
  assert.deepEqual(result.schedule,[[2,100.03,100.02,-100.03,-0.01]]);
  assert.equal(result.gap,100.03);
  assert.equal(workingCapital(0,100,0,phases).gap,160000);
});
test('reject impossible reimbursements, bad schedules and invalid assumptions', () => {
  for (const item of [{gross:91000},{received:0},{paid:1.5},{gross:NaN},{bill:-1}])
    assert.equal(workingCapital(0,0,0,[{...phases[0],...item}]),null);
  for (const args of [[0,0,0,[]],[0,0,-1,phases],[0,101,0,phases],[0,0,0,Array(13).fill(phases[0])]])
    assert.equal(workingCapital(...args),null);
});

test('late sale needs the first allocation before closing, without counting it again after closing', () => {
  const {lateSale}=createRequire(import.meta.url)('../js/builder-math.js');
  const first=subdivision(2000000,Array(20).fill(lot)).schedule[0];
  assert.deepEqual(lateSale(first,2,3000),{before:66000,carry:6000,gap:20000});
  assert.equal(lateSale(first,0,3000).gap,14000);
  const changed=subdivision(2000000,[{...lot,start:10000},lot]).schedule[0];
  assert.equal(lateSale(changed,2,3000).gap,0);
  assert.equal(lateSale(changed,2,3000).before,16000);
  for (const [months,bill] of [[-1,0],[2,-1],[0.1,50],[121,200],[NaN,0],[2,Infinity]])
    assert.equal(lateSale(first,months,bill),null);
});
