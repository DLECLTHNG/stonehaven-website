import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';

const html = readFileSync('resources/bridge-vs-permanent-financing.html','utf8');
const script = readFileSync('js/bridge-payoff.js','utf8');

function setup() {
  const box = html.match(/<div class="guide-note payoff-check" hidden>([\s\S]+?)<\/output>/)[1];
  const fields = [...box.matchAll(/<input [^>]*value="([^"]+)"/g)].map(m => ({
    value:m[1], addEventListener(event,fn){this[event]=fn;}, setAttribute(key,value){this[key]=value;}
  }));
  const buttons = [...box.matchAll(/data-loan="(\d+)"/g)].map(m => ({
    dataset:{loan:m[1]}, setAttribute(key,value){this[key]=value;}, addEventListener(event,fn){this[event]=fn;}
  }));
  const parts = {};
  for (const name of ['.cash-gap','.cash-status','.cash-target']) {
    assert.ok(box.includes('class="'+name.slice(1)+'"'));
    parts[name] = {toggleAttribute(){},replaceChildren(label,amount){this.textContent=label+amount.textContent;}};
  }
  const output = {
    querySelector:name=>parts[name],
    get textContent(){return Object.values(parts).map(p=>p.textContent).join(' ').trim();}
  };
  const panel = {hidden:true, querySelector:()=>output, querySelectorAll:q=>q==='input'?fields:buttons};
  runInNewContext(script,{document:{querySelector:()=>panel,createElement:()=>({})}});
  assert.equal(panel.hidden,false);
  return {fields,buttons,output};
}

test('bridge payoff matches the published refinance cases and handles exact coverage',()=>{
  const {fields,buttons,output} = setup();
  assert.match(output.textContent,/^\$150,000 estimated cushion.+\$4,750,000/);
  assert.equal(buttons[0]['aria-pressed'],'true');
  buttons[1].click();
  assert.equal(buttons[1]['aria-pressed'],'true');
  assert.match(output.textContent,/^\$514,706 additional cash needed/);
  fields[0].value='$4,750,000';
  fields[0].input();
  assert.match(output.textContent,/exactly/);
  assert.ok(buttons.every(button=>button['aria-pressed']==='false'));
  fields[2].value='0';
  fields[2].input();
  assert.match(output.textContent,/^\$150,000 estimated cushion.+\$4,600,000/);
  buttons[0].click();
  assert.equal(fields[2].value,'150,000');
});

test('invalid payoff input clears the estimate until corrected',()=>{
  const {fields,output}=setup();
  for (const value of ['','-50','1e4','$34,50','20.45','9007199254740992']) {
    fields[1].value=value;
    fields[1].input();
    assert.equal(fields[1]['aria-invalid'],'true');
    assert.doesNotMatch(output.textContent,/\$/);
  }
  fields[1].value='5000000';
  fields[1].input();
  fields[1].blur();
  assert.equal(fields[1].value,'5,000,000');
  assert.equal(fields[1]['aria-invalid'],'false');
  assert.match(output.textContent,/^\$250,000 additional cash needed/);
});
