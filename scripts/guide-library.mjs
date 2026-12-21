// Build crawlable, bilingual topic archives from the publisher's existing article cards.
import {existsSync, mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {dirname, join} from 'node:path';

const topics = [
  ['building', 'Construction loans for builders', 'Préstamos para construcción', /construction|builder|teardown|lot-|spec-home|subdivision-financing|development-financing|land-development|change-order|fix-and-flip|build-to-rent|rehab/],
  ['apartments', 'Commercial and multifamily loans', 'Crédito comercial y multifamiliar', /hud|multifamily|commercial|apartment|cre-/],
  ['rental', 'DSCR loans for rental properties', 'Préstamos DSCR para alquileres', /dscr|rental|brrrr|investment-property/],
  ['equity', 'HELOC and refinancing', 'HELOC y refinanciamiento', /heloc|cash-out|home-equity/],
  ['business', 'Business and SBA', 'Empresas y SBA', /sba|business/],
  ['homes', 'Buying a home', 'Compra de vivienda', /.*/],
];
const resources = {
  building: [
    ['/construction-loan-calculator', 'Calculate a project funding gap', 'Estimar el efectivo necesario para la obra'],
    ['/blog/construction-loan-term-sheet-comparison#term-sheet-calculator', 'Compare two construction loan offers', 'Comparar dos ofertas de financiamiento'],
    ['/blog/ground-up-construction-draw-schedule-cash-flow#draw-calculator', 'Plan cash between draws', 'Calcular el efectivo entre desembolsos'],
    ['/blog/subdivision-loan-lot-release-prices#lot-release-example', 'Estimate proceeds from lot sales', 'Estimar lo que queda al vender lotes'],
    ['/commercial/construction-loans#quick-inquiry', 'Request a construction project review', 'Solicitar una revisión del proyecto'],
  ],
  apartments: [
    ['/commercial/bridge-loans', 'Commercial bridge loans', 'Préstamos puente comerciales'],
    ['/commercial/hud-232-healthcare-financing', 'HUD 232 healthcare financing', 'Financiamiento HUD 232 para centros de atención'],
    ['/commercial/apartment-construction-loan-takeout', 'Refinancing after construction', 'Refinanciamiento después de la construcción'],
    ['/commercial/affordable-housing-preservation', 'Financing rent-restricted apartments', 'Financiar apartamentos con restricciones de renta'],
    ['/commercial/multifamily-supplemental-loan', 'Supplemental apartment financing', 'Financiamiento complementario para apartamentos'],
  ],
  rental: [['/dscr-analyzer', 'Model rental coverage', 'Calcular la cobertura de la renta']],
  equity: [['/cash-out-refinance', 'Cash-out refinancing', 'Refinanciamiento con retiro de efectivo'], ['/heloc', 'Compare HELOC options', 'Comparar opciones HELOC']],
  homes: [
    ['/residential/jumbo-loans', 'Jumbo mortgage options', 'Opciones de hipotecas jumbo'],
    ['/bank-statement-loans', 'Bank statement mortgages', 'Hipotecas con estados de cuenta'],
    ['/interest-only-loans', 'Interest-only mortgages', 'Hipotecas con pagos de solo intereses'],
  ],
};
const summaries = {
  building: ['Compare construction loan terms, see how land equity affects cash at closing and plan for the weeks between paying a contractor and receiving a draw.',
    'Compare préstamos de construcción, calcule cómo influye el valor neto del terreno en el cierre y planifique los pagos antes de cada desembolso.'],
  apartments: ['Compare bridge loans with permanent financing, explore HUD options and plan the refinance of an apartment building after construction.',
    'Compare crédito puente y permanente, conozca las opciones de HUD y planifique cómo refinanciar un edificio de apartamentos al terminar la obra.'],
  rental: ['Check which rent counts toward DSCR, estimate reserves and compare rental property financing by state.',
    'Consulte qué alquiler se usa para calcular el DSCR, estime las reservas y compare opciones de financiamiento por estado.'],
  equity: ['Compare a HELOC with a cash-out refinance. Check how fees, the draw period and your current mortgage affect the cost.',
    'Compare una HELOC con un refinanciamiento con retiro de efectivo. Revise cómo influyen los cargos, el plazo de disposición y su hipoteca actual.'],
  business: ['Explore business financing and SBA loans.', 'Conozca las opciones de crédito empresarial y los préstamos de la SBA.'],
  homes: ['Plan a home purchase, compare jumbo down payments and learn how to document income from self-employment.',
    'Planifique la compra de una vivienda, compare pagos iniciales para hipotecas jumbo y vea cómo documentar sus ingresos por cuenta propia.'],
};
const covers = {building:'timber-frame', apartments:'architecture-mobile', rental:'courtyard', equity:'residence', homes:'residence'};
function coverPhoto(key, sizes) {
  const photo = covers[key];
  if (!photo) return '';
  const path = '/assets/design/'+photo;
  return '<img src="'+path+'-480.webp" srcset="'+path+'-480.webp 480w, '+path+'-800.webp 800w" sizes="'+sizes+'" width="480" height="320" alt="" loading="lazy">';
}
const pageSize = 12;
const directory = 'https://stonehavencre.com';
const pathFor = (prefix, key, n) => prefix + '/resources/guides-' + key + (n > 1 ? '-' + n : '');
const escape = value => value.replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const anchor = (href,label) => '<a href="'+href+'">'+label+'</a>';

function pageLinks(prefix, key, name, count, current) {
  if (count < 2) return '';
  const label = prefix ? 'Página ' : 'Page ';
  const links = Array.from({length: count}, (_, i) => {
    const n = i + 1;
    return n === current ? '<span aria-current="page">'+n+'</span>'
      : '<a href="'+pathFor(prefix,key,n)+'" aria-label="'+label+n+'">'+n+'</a>';
  });
  return '<nav class="library-pages" aria-label="'+name+'"><span>'+(prefix?'Páginas':'Pages')+'</span>'+links.join('')+'</nav>';
}

const jsonLd = data => '<script type="application/ld+json">'+JSON.stringify(data).replaceAll('<','\\u003c')+'</script>';

function visibleBlogPosts(html) {
  const urls = new Set(Array.from(html.matchAll(/<a\b[^>]*href="(\/(?:es\/)?blog\/[^"#?]+)/g), m => directory+m[1]));
  return html.replace(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g, (tag,text) => {
    const data = JSON.parse(text);
    if (data['@type'] !== 'Blog') return tag;
    data.blogPost = data.blogPost.filter(post => urls.has(post.url));
    return jsonLd(data);
  });
}

export function buildGuideLibrary(out) {
  if (!existsSync(join(out,'blog.html'))) return;
  const sitemap = join(out,'sitemap.xml');
  const entries = [];
  for (const lang of ['en','es']) {
    const es = lang === 'es', prefix = es ? '/es' : '';
    const file = join(out,es ? 'es/blog.html' : 'blog.html');
    const source = readFileSync(file,'utf8');
    const posts = source.match(/<!-- POSTS:START -->([\s\S]*?)<!-- POSTS:END -->/);
    if (!posts) throw new Error('Missing blog index markers in '+file);
    const groups = new Map(topics.map(([key]) => [key,[]]));
    for (const match of posts[1].matchAll(/<article\b[\s\S]*?<\/article>/g)) {
      const item = match[0].match(/<h2\b[^>]*><a href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/);
      if (!item) throw new Error('Missing article link in '+file);
      const key = topics.find(topic=>topic[3].test(item[1].split('/').pop()))[0];
      groups.get(key).push({href:item[1],title:item[2],description:match[0].match(/<p\b[^>]*>(.*?)<\/p>/s)?.[1] || ''});
    }
    const sections = [];
    for (const [key,en,spanish] of topics) {
      const items = groups.get(key);
      if (!items.length) continue;
      const name = es ? spanish : en;
      const count = Math.ceil(items.length/pageSize);
      sections.push('<section class="library-topic"><h2>'+anchor(pathFor(prefix,key,1),name)+'</h2><ul>'+items.slice(0,3).map(i=>'<li>'+anchor(i.href,i.title)+'</li>').join('')+'</ul>'+anchor(pathFor(prefix,key,1),es?'Ver las '+items.length+' guías':'Browse all '+items.length+' guides')+pageLinks(prefix,key,name,count,0)+'</section>');
      for (let n=1;n<=count;n++) {
        const route = pathFor(prefix,key,n), suffix = n===1?'':(es?' · Página ':' · Page ')+n;
        const heading = name+suffix;
        const title = heading+' | Stonehaven Lending';
        const summary = summaries[key][es ? 1 : 0];
        const desc = summary+suffix;
        const related = (resources[key] || []).map(([href, english, spanish]) => {
          const tracking = href.endsWith('#quick-inquiry') ? ' data-sh-inquiry-cta="product-inquiry"' : '';
          return '<li><a href="'+prefix+href+'"'+tracking+'>'+(es ? spanish : english)+'</a></li>';
        }).join('');
        const toolLabel = es ? 'Herramientas y opciones' : 'Tools and financing options';
        const tools = related ? '<aside id="guide-tools">'+coverPhoto(key,'(max-width:899px) 92vw, 320px')+'<h2>'+toolLabel+'</h2><ul>'+related+'</ul></aside>' : '';
        const page = items.slice((n-1)*pageSize,n*pageSize);
        const articles = page.map(i=>'<article><h2>'+anchor(i.href,i.title)+'</h2><p>'+i.description+'</p></article>').join('');
        const trail = [[prefix+'/',es?'Inicio':'Home'],[prefix+'/blog',es?'Guías':'Financing guides'],[route,heading]];
        const crumbs = '<nav class="search-breadcrumb wrap" aria-label="'+(es?'Ruta de navegación':'Breadcrumb')+'"><ol>'+
          trail.map(([url,label])=>'<li>'+(url===route?'<span aria-current="page">'+label+'</span>':anchor(url,label))+'</li>').join('')+'</ol></nav>';
        const list = rows => rows.map(([url,name],i)=>({'@type':'ListItem',position:i+1,item:directory+url,name}));
        const schema = jsonLd({'@context':'https://schema.org','@type':'CollectionPage',name:heading,url:directory+route,
          inLanguage:lang,description:desc,breadcrumb:{'@type':'BreadcrumbList',itemListElement:list(trail)},
          mainEntity:{'@type':'ItemList',itemListElement:list(page.map(i=>[i.href,i.title.replace(/<[^>]*>/g,'')
            .replaceAll('&amp;','&').replaceAll('&#39;',"'").replaceAll('&quot;','"')]))}});
        const jump = tools ? '<a class="library-jump" href="#guide-tools">'+toolLabel+'</a>' : '';
        const main = '<main><section class="funnel-hero"><h1>'+heading+'</h1><p>'+summary+'</p>'+jump+'</section>'+crumbs+
          '<div class="wrap library-archive"><div>'+articles+pageLinks(prefix,key,name,count,n)+'</div>'+tools+'</div></main>';
        // Reuse the public document shell, shared scripts and local visual assets.
        let html = source.replace(/<main\b[\s\S]*?<\/main>/,()=>main)
          .replace(/(<a href="(?:\/es)?\/blog") aria-current="page"/g,'$1')
          .replace(/((?:href|src)=")(?:\.\.\/)*(js\/|assets\/)/g,'$1/$2')
          .replace(/(<title>).*?(<\/title>)/,'$1'+escape(title)+'$2')
          .replace(/(<meta (?:property|name)="(?:og:title|twitter:title)" content=")[^"]*/g,'$1'+escape(title))
          .replace(/(<meta (?:property|name)="(?:description|og:description|twitter:description)" content=")[^"]*/g,'$1'+escape(desc))
          .replace(/https:\/\/stonehavencre\.com(\/es)?\/blog(?=["<])/g,(_,esPrefix)=>directory+pathFor(esPrefix||'',key,n))
          .replace(/<a (href=")(\/es)?\/blog(" hreflang=)/g,(_,a,esPrefix,b)=>'<a '+a+pathFor(esPrefix||'',key,n)+b)
          .replace('href="' + (es ? '' : '/es') + '/blog" style="color:var(--stone-400);"',
            'href="' + pathFor(es ? '' : '/es', key, n) + '" style="color:var(--stone-400);"')
          .replace(/<script type="application\/ld\+json">[\s\S]*?<\/script>/g,'')
          .replace('</head>',()=>schema+'</head>');
        const dest = join(out,route.slice(1)+'.html');
        mkdirSync(dirname(dest),{recursive:true}); writeFileSync(dest,html);
        const alternates = ['en','es','x-default'].map(code=>'<xhtml:link rel="alternate" hreflang="'+code+
          '" href="'+directory+pathFor(code==='es'?'/es':'',key,n)+'"/>').join('');
        entries.push('<url><loc>'+directory+route+'</loc>'+alternates+'</url>');
      }
    }
    const selected = ['construction-loan-property-already-owned-mortgage-payoff','construction-loan-interest-reserve-draw-schedule','subdivision-loan-lot-release-prices'];
    const builders = groups.get('building');
    const picks = selected.map(slug=>builders.find(i=>i.href.endsWith('/'+slug))).filter(Boolean);
    const library = '<section id="posts" class="wrap library-index"><div class="library-spread">'+coverPhoto('building','(max-width:760px) 92vw, 480px')+
      '<div class="library-spotlight"><span class="eyebrow">'+(es?'Para constructores':'For builders')+'</span><h2>'+(es?'Planifique su próxima obra':'Plan your next build')+'</h2><ul class="library-featured">'+picks.map(i=>'<li>'+anchor(i.href,i.title)+'</li>').join('')+'</ul></div></div><h2 class="library-heading">'+(es?'Guías por tema':'Browse by topic')+
      '</h2><div class="library-grid">'+sections.join('')+'</div></section>';
    // The state directory and existing product resources stay available below the topic choices.
    const compact = source.replace(/<!-- SEARCH-NAV:TOPICS:START -->[\s\S]*?<!-- SEARCH-NAV:TOPICS:END -->/,()=>library)
      .replace(/<section class="tight">\s*<div class="wrap">\s*<div style="max-width:860px;margin:0 auto;">[\s\S]*?<!-- POSTS:END -->[\s\S]*?<\/section>/,'');
    if (compact.includes('<!-- POSTS:START -->') || !compact.includes('class="library-grid"')) throw new Error('Library layout did not match '+file);
    writeFileSync(file,visibleBlogPosts(compact));
  }
  writeFileSync(sitemap,readFileSync(sitemap,'utf8').replace('</urlset>',entries.join('\n')+'\n</urlset>'));
}
