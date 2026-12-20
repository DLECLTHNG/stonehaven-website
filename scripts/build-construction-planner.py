#!/usr/bin/env python3
"""Build the bilingual, ungated construction sizing tool from its retained brief."""
from pathlib import Path
from html import escape as e
from inquiry_journeys import quick_form
from construction_review import timing_fields
from site_presentation import preserve_native_lead_validation
import json,re
R=Path(__file__).resolve().parent.parent
DATA=json.loads((R/'docs/construction-growth/calculator.json').read_text())
SOURCE='https://www.occ.treas.gov/publications-and-resources/publications/comptrollers-handbook/files/commercial-real-estate-lending/pub-ch-commercial-real-estate.pdf'
DEFAULTS={'land':400000,'payoff':0,'hard':1200000,'soft':200000,'contingency':100000,'finance':100000,'excluded':0,'value':3000000,'ltc':75,'ltv':65}
def field(k,c):
 label,help=c['fields'][k]; pct=k in ['ltc','ltv']; minimum='0.1' if pct else ('1' if k=='value' else '0'); maximum=' max="100"' if pct else ''
 return f'<div class="planner-field" id="cp-{k}-field"><label for="cp-{k}">{e(label)}</label><input id="cp-{k}" type="number" min="{minimum}"{maximum} step="any" inputmode="decimal" value="{DEFAULTS[k]}" aria-describedby="cp-{k}-help" required/><small id="cp-{k}-help">{e(help)}</small></div>'
def draw_worksheet(c, prefix):
 d = c['draw']
 phases = []
 for i, balance in enumerate([400000, 900000, 1400000, 1800000], start=1):
  phase = e(d['phases'][i - 1])
  phases.append(f'''<div class="draw-phase" data-draw-phase>
   <h3 id="draw-phase-{i}">{phase}</h3>
   <div class="planner-field"><label id="draw-balance-label-{i}" for="draw-balance-{i}">{e(d['balance'])}</label>
   <input data-balance id="draw-balance-{i}" aria-labelledby="draw-phase-{i} draw-balance-label-{i}" type="number" min="0" step="any" inputmode="decimal" value="{balance}"/></div>
   <div class="planner-field"><label id="draw-months-label-{i}" for="draw-months-{i}">{e(d['months'])}</label>
   <input data-months id="draw-months-{i}" aria-labelledby="draw-phase-{i} draw-months-label-{i}" type="number" min="1" step="1" inputmode="numeric" value="3"/></div>
   <p class="draw-monthly">{e(d['monthly'])}<strong></strong></p></div>''')
 totals = ''.join(f'<div><dt>{e(label)}</dt><dd id="cp-draw-out-{key}"></dd></div>' for key,label in d['totals'].items())
 return f'''<section id="draw-interest" class="planner-copy draw-interest" aria-labelledby="draw-title">
 <h2 id="draw-title">{e(d['heading'])}</h2><p>{e(d['intro'])} <a href="{prefix}/blog/construction-loan-interest-reserve-draw-schedule">{e(d['guide'])}</a>.</p>
 <div id="cp-draw-editor" hidden><fieldset disabled><legend>{e(d['assumptions'])}</legend>
 <div class="planner-fields"><div class="planner-field"><label for="cp-draw-rate">{e(d['rate'])}</label><input id="cp-draw-rate" type="number" min="0" max="100" step="any" inputmode="decimal" value="8"/></div>
 <div class="planner-field"><label for="cp-draw-delay">{e(d['delay'])}</label><input id="cp-draw-delay" type="number" min="0" step="1" inputmode="numeric" value="2"/></div></div>
 {''.join(phases)}</fieldset>
 <div role="status" aria-live="polite" aria-atomic="true"><p id="cp-draw-error" class="planner-error" hidden>{e(d['error'])}</p>
 <dl class="draw-totals" id="cp-draw-totals">{totals}</dl></div></div>
 <noscript><p>{e(d['fallback'])}</p></noscript>
 <p class="planner-note">{e(d['method'])} {e(d['privacy'])}</p>
 <p>{e(d['ask'])}</p><a class="btn-primary" data-sh-inquiry-cta="draw-interest-review" href="#quick-inquiry">{e(d['cta'])}</a></section>'''

for lang,c in DATA.items():
 t=lambda en,sp:sp if lang=='es' else en
 es=lang=='es';prefix='/es' if es else '';route=prefix+'/construction-loan-calculator'; url='https://stonehavencre.com'+route
 shell=(R/'commercial-loan-calculator.html').read_text()
 shared=(R/('es/commercial.html' if es else 'commercial.html')).read_text()
 shell=shell.replace('<html lang="en">',f'<html lang="{lang}">')
 shell=re.sub(r'<header\b.*?</header>',lambda _:re.search(r'<header\b.*?</header>',shared,re.S)[0],shell,count=1,flags=re.S)
 if es:
  shell=re.sub(r'<footer\b.*?</footer>',lambda _:re.search(r'<footer\b.*?</footer>',shared,re.S)[0],shell,count=1,flags=re.S)
 head=shell[:shell.index('<main>')]
 head=re.sub(r'<script type="application/ld\+json">.*?</script>','',head,flags=re.S)
 head=re.sub(r'<title>.*?</title>',lambda _:f'<title>{e(c["title"])}</title>',head)
 for name,value in [('description',c['desc']),('og:title',c['title']),('og:description',c['desc']),('og:url',url),('twitter:title',c['title']),('twitter:description',c['desc'])]:
  head=re.sub(r'(<meta (?:name|property)="'+name+r'" content=")[^"]*("\s*/?>)',lambda m:m[1]+e(value)+m[2],head)
 head=re.sub(r'<link rel="canonical"[^>]+>',f'<link rel="canonical" href="{url}"/>',head)
 head=re.sub(r'<link rel="alternate"[^>]+>','',head)
 head=head.replace('js/commercial-calc.js?v=1','/js/construction-math.js?v=3')
 # Root-relative assets work on both language paths.
 head=re.sub(r'((?:href|src)=")(?:\.\./)*(styles\.css|funnel\.css|js/)',r'\1/\2',head)
 head=head.replace('src="//js/','src="/js/')
 def language_link(m):
  return re.sub(r'href="[^"]*"', 'href="'+('/es' if m[2]=='ES' else '')+'/construction-loan-calculator"',m[0])
 head=re.sub(r'<a\b([^>]*class="lang-opt[^>]*)>(EN|ES)</a>',language_link,head)
 schema={'@context':'https://schema.org','@type':'WebPage','@id':url+'#webpage','url':url,'name':c['heading'],'description':c['desc'],'inLanguage':lang,'datePublished':'2026-10-28','dateModified':'2026-12-20','author':{'@type':'Organization','name':'Stonehaven Lending','url':'https://stonehavencre.com/management'},'citation':SOURCE}
 extras=''.join(f'<link rel="alternate" hreflang="{l}" href="https://stonehavencre.com{p}/construction-loan-calculator"/>' for l,p in [('en',''),('es','/es'),('x-default','')])
 extras+='<link rel="stylesheet" href="/inquiry-journeys.css?v=1"/><link rel="stylesheet" href="/construction-planner.css?v=3"/><link rel="stylesheet" href="/construction-review.css?v=1"/><script src="/js/construction-timing.js?v=1" defer></script><script src="/js/construction-planner.js?v=5" defer></script><script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False)+'</script>'
 head=head.replace('</head>',extras+'</head>')
 footer=re.search(r'<footer\b.*?</footer>',shell,re.S)[0]
 mode=f'<div class="planner-field full"><label for="cp-mode">{e(c["mode"])}</label><select id="cp-mode"><option value="owned">{e(c["modes"][0])}</option><option value="purchase">{e(c["modes"][1])}</option></select></div>'
 preset_title = 'Ejemplo de terreno propio' if es else 'Owned-land example'
 preset_text = ('Partimos de un terreno de $600,000, una deuda de $200,000 y un presupuesto de obra de $1.4 millones. Para probar el límite del 80% sobre costo, suponemos un valor terminado de $3 millones y un límite del 65% sobre ese valor. Añadimos $35,000 de gastos de cierre sin financiar. Puede cambiar cada cifra.' if es else 'The guide starts with a $600,000 land basis, a $200,000 payoff and $1.4 million left to build. To test its 80% cost limit, this worksheet assumes a $3 million completed value and a 65% value limit. We added $35,000 in unfunded closing costs. Change any figure to model your project.')
 preset = f'<aside class="planner-preset" id="cp-preset" hidden><h2>{preset_title}</h2><p>{preset_text}</p><button type="button" id="cp-defaults">{"Usar los valores iniciales de la calculadora" if es else "Use standard calculator defaults"}</button></aside>'
 inputs=''
 for i,keys in enumerate([['land','payoff'],['hard','soft','contingency','finance','excluded'],['value','ltc','ltv']]):
  inputs+=f'<fieldset><legend>{e(c["groups"][i])}</legend><div class="planner-fields">'+(mode if i==0 else '')+''.join(field(k,c) for k in keys)+'</div></fieldset>'
 rows=''.join(f'<div'+(' id="cp-land-equity-row"' if k=='landEquity' else '')+f'><dt>{e(v)}</dt><dd id="cp-{k}">-</dd></div>' for k,v in c['rows'].items())
 stress='<div class="planner-table" role="region" tabindex="0" aria-label="'+e(c['stress_title'])+'"><table><caption>'+e(c['stress_title'])+'</caption><thead><tr>'+''.join('<th scope="col">'+e(x)+'</th>' for x in c['stress_headers'])+'</tr></thead><tbody>'
 stress+=''.join(f'<tr><th scope="row">{e(label)}</th><td id="cp-stress-loan-{i}">-</td><td id="cp-stress-gap-{i}">-</td></tr>' for i,label in enumerate(c['stress_rows']))+'</tbody></table></div>'
 questions=''.join('<h3>'+e(q)+'</h3><p>'+e(a)+'</p>' for q,a in c['qa'])
 review = quick_form('Commercial', 'Financiamiento de construcción' if es else 'Construction financing', es, route, prefix+'/commercial/construction-loans#inquire')
 main=f'''<main class="construction-planner-page"><section class="funnel-hero"><span class="eyebrow">{'Planificación de obra nueva' if es else 'Ground-up construction planning'}</span><h1>{e(c['heading'])}</h1><p>{e(c['desc'])}</p></section>
 <div class="wrap"><div class="planner-intro"><p>{e(c['intro'])}</p><p class="planner-note">{e(c['scope'])}</p><a class="planner-result-link" href="#draw-interest">{e(c['draw']['jump'])}</a></div>
 <div id="construction-planner">{preset}<div class="planner-layout"><div class="planner-inputs">{inputs}<a class="planner-result-link" href="#cp-summary">{e("Ver mi resultado" if es else "See my result")}</a></div><aside id="cp-summary"><div id="cp-error" class="planner-error" role="status" hidden>{e(c['error'])}</div><div id="cp-results" class="planner-results" aria-live="polite" aria-atomic="true"><h2>{e(c['result'])}</h2><h3>{e(c['loan_label'])}</h3><p class="planner-result-number" id="cp-loan">-</p><p id="cp-binding"></p><h3>{e(c['gap_label'])}</h3><p class="planner-result-number" id="cp-gap">-</p><p class="planner-note">{e(c['result_note'])}</p><dl>{rows}</dl><p id="cp-actual-ratios"></p></div><div class="planner-next-step"><p id="cp-takeaway"></p><a class="planner-result-link" id="cp-timing-link" href="#first-draw" hidden>{t("Test a delayed draw","Simular un desembolso tardío")}</a><a class="btn-primary" data-sh-inquiry-cta="construction-result" href="#quick-inquiry">{e(c['cta'])}</a></div><p class="planner-note">{e(c['privacy'])}</p></aside></div>
 {timing_fields(t)}</div>
 {review}
 {draw_worksheet(c, prefix)}
 <noscript><p class="planner-error">{'Active JavaScript para cambiar los supuestos. El ejemplo y las fórmulas siguen disponibles abajo.' if es else 'Enable JavaScript to change assumptions. The worked example and formulas remain available below.'}</p></noscript>
 <section class="planner-copy" id="cp-stress"><h2>{e(c['stress_title'])}</h2><p>{e(c['stress_intro'])}</p>{stress}</section>
 <article class="planner-copy"><h2 id="methodology">{e(c['method_title'])}</h2>{c['method_body']}<h2>{e(c['example_title'])}</h2>{c['example_body']}<h2>{'Preguntas sobre el resultado' if es else 'Questions about your result'}</h2>{questions}
 <h2>{e(c['sources_title'])}</h2><p>{e(c['sources'])} <a href="{SOURCE}">OCC: Commercial Real Estate Lending</a>.</p><p class="planner-note">{e(c['reviewed'])} · <a href="{prefix}/editorial-policy">{'Criterios editoriales' if es else 'Editorial standards'}</a> · <a href="/management">{'Nuestro equipo' if es else 'Meet the team'}</a></p></article>
 <section class="planner-copy"><h2>{'Más calculadoras para constructores' if es else 'More construction calculators'}</h2>
 <ul><li><a href="{prefix}/blog/ground-up-construction-draw-schedule-cash-flow#draw-calculator">{'Calcular el efectivo entre desembolsos' if es else 'Calculate working capital between draws'}</a></li>
 <li><a href="{prefix}/blog/subdivision-loan-lot-release-prices#lot-release-example">{'Planificar las ventas de lotes' if es else 'Model subdivision sales and lot releases'}</a></li>
 <li><a href="{prefix}/blog/construction-loan-property-already-owned-mortgage-payoff#land-equity-calculator">{'Estimar el efectivo para construir en terreno propio' if es else 'Estimate cash to build on land you own'}</a></li>
 <li><a href="{prefix}/blog/construction-loan-term-sheet-comparison#term-sheet-calculator">{e(c['guide'])}</a></li></ul></section>
 <div class="planner-actions"><a class="btn-primary" data-sh-inquiry-cta="calculator-footer" href="#quick-inquiry">{e(c['cta'])}</a></div></div></main>'''
 (R/route.lstrip('/')).with_suffix('.html').write_text(preserve_native_lead_validation(head+main+footer+'</body></html>'))
print('Built EN and ES construction planners.')
