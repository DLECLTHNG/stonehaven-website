import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
const C = createRequire(import.meta.url)('../js/construction-math.js');
const base = {mode:'owned',land:400000,payoff:0,hard:1200000,soft:200000,contingency:100000,finance:100000,excluded:0,value:3000000,ltc:75,ltv:65};
test('owned land is counted once, with cash uses distinct from cost basis', () => {
  const r=C.size(base); assert.equal(r.cost,2000000); assert.equal(r.loan,1500000); assert.equal(r.gap,100000); assert.equal(r.landEquity,400000);
  const debt=C.size({...base,payoff:200000}); assert.equal(debt.cost,2000000); assert.equal(debt.gap,300000); assert.equal(debt.landEquity,200000);
  const purchase=C.size({...base,mode:'purchase',payoff:200000}); assert.equal(purchase.need,2000000); assert.equal(purchase.gap,500000); assert.equal(purchase.landEquity,0);
});
test('value limit, excluded costs and no-cash-out cap can each constrain proceeds', () => {
  const r=C.size({...base,value:2000000,excluded:50000}); assert.equal(r.loan,1300000); assert.equal(r.gap,350000); assert.equal(r.binding,'value');
  const fullyFunded=C.size({...base,ltc:100}); assert.equal(fullyFunded.loan,1600000); assert.equal(fullyFunded.gap,0); assert.equal(fullyFunded.ltc,80); assert.equal(fullyFunded.binding,'need');
  assert.equal(C.size({...base,payoff:500000}).landEquity,-100000);
});
test('stress test never assumes extra debt for extra costs', () => {
  assert.deepEqual(C.stress(base,0.1,0),{loan:1500000,gap:220000});
  assert.deepEqual(C.stress({...base,value:2200000},0.1,0.1),{loan:1287000,gap:433000});
});
test('invalid and incomplete assumptions do not produce reassuring estimates', () => {
  for(const patch of [{land:NaN},{value:0},{hard:-1},{ltc:101},{ltv:0},{ltv:0.05},{mode:'other'},{finance:Infinity},{soft:''},{hard:Number.MAX_VALUE,soft:Number.MAX_VALUE}])assert.equal(C.size({...base,...patch}),null);
  assert.equal(C.stress(base,0,1),null); assert.equal(C.stress(base,-1,0),null);
});
test('draw interest uses outstanding balances for each phase and prices a delay separately', () => {
  const phases = [400000,900000,1400000,1800000].map(balance => ({balance, months:3}));
  const result = C.drawInterest(8, phases, 2);
  assert.deepEqual(result.monthly.map(Math.round), [2667,6000,9333,12000]);
  assert.equal(result.scheduled, 90000);
  assert.equal(result.delay, 24000);
  assert.equal(result.total, 114000);
  assert.equal(C.drawInterest(12, [{balance:50000, months:2}, {balance:0, months:1}], 3).total, 1000);
  assert.equal(C.drawInterest(0, phases, 0).total, 0);
  for (const [rate, schedule, delay] of [[NaN,phases,2], [101,phases,2], [8,[],0],
    [8,[{balance:-1,months:3}],0], [8,[{balance:1,months:0}],0], [8,[{balance:1,months:1.5}],0],
    [8,phases,-1], [8,phases,0.5], [100,[{balance:Number.MAX_VALUE,months:60}],0]]) {
    assert.equal(C.drawInterest(rate, schedule, delay), null);
  }
});

test('cash before reimbursement separates costs paid permanently from bills within the funded build', () => {
  const sizing=C.size({mode:'owned',land:600000,payoff:200000,hard:1400000,soft:0,finance:0,
    contingency:0,excluded:35000,ltc:80,ltv:65,value:3000000});
  assert.equal(sizing.loan,1600000);
  assert.deepEqual(C.beforeDraw(sizing,120000,60000),{gap:35000,advance:120000,base:155000,late:215000});
  assert.equal(C.beforeDraw(sizing,120000,0).late,155000);
  assert.equal(C.beforeDraw(sizing,1400000,.01),null);
  assert.equal(C.beforeDraw(sizing,0.1,.2).late,35000.3);
  const purchase=C.size({mode:'purchase',land:400000,payoff:500000,hard:800000,soft:0,finance:0,
    contingency:0,excluded:0,ltc:75,ltv:65,value:1900000});
  assert.equal(C.beforeDraw(purchase,500000,0).base,800000);
  assert.equal(C.beforeDraw(purchase,500001,0),null);
  for(const val of [NaN,-1,Infinity,'',undefined])assert.equal(C.beforeDraw(sizing,val,1),null);
});
