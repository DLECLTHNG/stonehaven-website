import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

test('both languages offer the short cash review and keep the detailed route and calculator contracts', () => {
  for (const prefix of ['','es/']) {
    const service=readFileSync(prefix+'commercial/construction-loans.html','utf8');
    assert.equal((service.match(/id="quick-inquiry"/g)||[]).length,1);
    assert.equal((service.match(/id="inquire"/g)||[]).length,1);
    assert.ok(service.includes('id="review-sample"'));
    for (const tag of ['lot','land','starts']) assert.ok(service.includes('data-sh-inquiry-cta="review-'+tag+'"'));
    const calculator=readFileSync(prefix+'construction-loan-calculator.html','utf8');
    assert.match(calculator,/id="include-estimate"[^>]*disabled/);
    assert.match(calculator,/id="estimate-summary"[^>]*readonly disabled/);
    for(const slug of ['construction-loan-property-already-owned-mortgage-payoff','subdivision-loan-lot-release-prices',
        'ground-up-construction-draw-schedule-cash-flow','construction-loan-term-sheet-comparison']){
      const guide=readFileSync(prefix+'blog/'+slug+'.html','utf8');
      assert.equal((guide.match(/src="\/js\/builder-tools.js/g)||[]).length,1);
      assert.match(guide,/data-sh-inquiry-cta="construction-result" href="#quick-inquiry"/);
      if (slug.includes('owned')) {
        assert.ok(guide.includes('construction-timing.js')&&guide.indexOf('construction-timing.js')<guide.indexOf('builder-tools.js'));
      }
    }
  }
});
