import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {buildGuideLibrary} from '../scripts/guide-library.mjs';

test('topic archives preserve every article exactly once per language and pair every page', t => {
  const out = mkdtempSync(join(tmpdir(), 'stonehaven-guide-library-'));
  t.after(() => rmSync(out, {recursive: true, force: true}));
  mkdirSync(join(out, 'es'));
  writeFileSync(join(out, 'sitemap.xml'), '<urlset xmlns:xhtml="http://www.w3.org/1999/xhtml"></urlset>');
  const expected = new Map();
  for (const prefix of ['', 'es/']) {
    const file = prefix + 'blog.html';
    const source = readFileSync(file, 'utf8');
    const cards = source.split('<!-- POSTS:START -->')[1].split('<!-- POSTS:END -->')[0];
    expected.set(prefix, [...cards.matchAll(/<h2[^>]*><a href="([^"]+)"/g)].map(match => match[1]).sort());
    writeFileSync(join(out, file), source);
  }
  buildGuideLibrary(out);
  const sitemap = readFileSync(join(out, 'sitemap.xml'), 'utf8');
  for (const [prefix, originals] of expected) {
    const index = readFileSync(join(out, prefix, 'blog.html'), 'utf8');
    const getSchema = html => [...html.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)].map(m=>JSON.parse(m[1]));
    const blog = getSchema(index).find(x=>x['@type']==='Blog');
    assert.ok(blog.blogPost.length > 0 && blog.blogPost.length < originals.length);
    for (const p of blog.blogPost) assert.ok(index.includes('href="'+new URL(p.url).pathname+'"'));
    const articles = [];
    const building = new Set();
    for (const file of readdirSync(join(out, prefix, 'resources'))) {
      const route = '/' + prefix + 'resources/' + file.replace(/\.html$/, '');
      const archive = readFileSync(join(out, prefix, 'resources', file), 'utf8');
      const counterpart = (prefix ? '/' : '/es/') + 'resources/' + file.replace(/\.html$/, '');
      assert.ok(archive.includes('href="' + counterpart + '"'), 'Missing language link on ' + route);
      assert.ok(sitemap.includes('<loc>https://stonehavencre.com' + route + '</loc>'), route);
      assert.ok(index.includes('href="'+route+'"'), 'No direct link from index to '+route);
      const entry = sitemap.split('<loc>https://stonehavencre.com'+route+'</loc>')[1].split('</url>')[0];
      assert.ok(entry.includes('hreflang="'+(prefix?'en':'es')+'" href="https://stonehavencre.com'+counterpart+'"'));
      const collection = getSchema(archive).find(x=>x['@type']==='CollectionPage');
      if (file.startsWith('guides-building')) {
        for (const card of collection.mainEntity.itemListElement) building.add(new URL(card.item).pathname);
      }
      assert.equal(collection.breadcrumb.itemListElement.at(-1).item,collection.url);
      assert.deepEqual(collection.mainEntity.itemListElement.map(x=>new URL(x.item).pathname),
        [...archive.matchAll(/<article><h2><a href="([^"]+)"/g)].map(m=>m[1]));
      articles.push(...[...archive.matchAll(/<article><h2><a href="([^"]+)"/g)].map(match => match[1]));
    }
    assert.deepEqual(articles.sort(), originals);
    for (const slug of ['phased-subdivision-financing', 'construction-loan-after-bank-decline',
      'refinance-construction-loan-before-completion', 'another-property-as-construction-loan-collateral']) {
      const path = '/' + prefix + 'blog/' + slug;
      assert.ok(building.has(path), 'Missing from construction guides: ' + path);
    }
    assert.equal(new Set(articles).size, articles.length);
  }
});
