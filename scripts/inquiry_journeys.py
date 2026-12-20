"""Short, optional first-contact paths and reported-deal context on existing pages."""
from html import escape
from builder_tools import GUIDES as TOOL_GUIDES
from construction_review import review_routes, review_example
import re

RESERVE_GUIDE = '/blog/construction-loan-interest-reserve-vs-contingency'
BUILDER_CASH_GUIDE = '/blog/100-ltc-construction-loans-builder-cash-needed'
ARTICLE_GUIDES = {**TOOL_GUIDES, RESERVE_GUIDE: 'interest-reserve', BUILDER_CASH_GUIDE: 'builder-cash'}

PRIORITY = {
 '/commercial/spec-home-construction-loans': ('Commercial','Spec home construction financing','Financiamiento de casas sin preventa'),
 '/commercial/hud-financing': ('Commercial','HUD financing review','Revisión de financiamiento HUD'),
 '/commercial/hud-223f-loans': ('Commercial','HUD 223(f) apartment financing','Financiamiento de apartamentos HUD 223(f)'),
 '/commercial/hud-221d4-construction-loans': ('Commercial','HUD 221(d)(4) construction financing','Financiamiento de construcción HUD 221(d)(4)'),
 '/commercial/hud-build-to-rent-financing': ('Commercial','HUD build-to-rent financing','Financiamiento HUD para comunidades de alquiler'),
 '/commercial/hud-232-healthcare-financing': ('Commercial','HUD 232 facility financing','Financiamiento de centros HUD 232'),
 '/commercial/construction-loans': ('Commercial','Construction financing','Financiamiento de construcción'),
 '/commercial/land-development-loans': ('Commercial','Land development financing','Financiamiento de desarrollo de terrenos'),
 '/commercial/multifamily-acquisition': ('Commercial','Multifamily acquisition','Compra de inmuebles multifamiliares'),
 '/sba': ('SBA','SBA financing','Financiamiento SBA'),
 '/residential/jumbo-loans': ('Residential','High-value home financing','Financiamiento de viviendas de alto valor'),
 '/dscr': ('DSCR','Rental property financing','Financiamiento de propiedades de alquiler'),
}
STYLE='<link rel="stylesheet" href="/inquiry-journeys.css?v=1"/>'

def block(kind, content):
 return f'<!-- INQUIRY-JOURNEY:{kind}:START -->'+content+f'<!-- INQUIRY-JOURNEY:{kind}:END -->'

def quick_form(product,purpose,es,path,full):
 prefix='/es' if es else ''
 source='quick-'+path.strip('/').replace('/','-')
 t=lambda en,sp:sp if es else en
 details=t('Add a few deal details (optional)','Añadir detalles de la operación (opcional)')
 consent=t('By submitting, you ask Stonehaven to respond by your selected method about this inquiry. Consent is not a condition of service. For texts, message and data rates may apply; reply STOP to opt out.','Al enviar, solicita que Stonehaven responda por el medio seleccionado sobre esta consulta. El consentimiento no es condición del servicio. Para mensajes de texto pueden aplicarse cargos; responda STOP para cancelar.')
 note=t('Initial inquiry only. Financing is subject to underwriting, documentation and program availability.','Consulta inicial. El financiamiento está sujeto a evaluación, documentación y disponibilidad.')
 if path.removeprefix('/es').startswith('/commercial/hud-'):
  note=t('Stonehaven acts as your mortgage broker. This is an initial inquiry; financing is subject to underwriting, documentation and program availability.','Stonehaven actúa como su intermediario hipotecario. Esta es una consulta inicial; el financiamiento está sujeto a evaluación, documentación y disponibilidad.')
 calculator = path.endswith('/construction-loan-calculator')
 guide = ARTICLE_GUIDES.get(path.removeprefix('/es'))
 if guide:
  source = 'quick-' + ('es-' if es else '') + 'construction-' + guide
 builder = calculator or guide is not None or path.endswith(('/commercial/construction-loans','/commercial/spec-home-construction-loans','/commercial/land-development-loans'))
 service = path.endswith('/commercial/construction-loans')
 submit = t('Send my inquiry','Enviar mi consulta')
 heading = t('Discuss your financing','Hablemos de su financiamiento')
 intro = escape(purpose) + '. ' + t('Start with your name and email. Deal details are optional; we will review your inquiry and explain the next step.','Empiece con su nombre y correo. Los detalles son opcionales; revisaremos su consulta y explicaremos el siguiente paso.')
 about_label = t('What would you like to finance?','¿Qué desea financiar?')
 if builder:
  submit = t('Review my build budget', 'Revisar mi presupuesto')
  heading = t('How much cash will you need before the first draw?', '¿Cuánto efectivo necesitará antes del primer desembolso?')
  intro = t('Our construction team can map cash due at closing, bills you may have to advance and the effect of a delayed draw. Start with your name and email.',
            'Nuestro equipo puede estimar cuánto necesitará al cierre, qué pagos deberá adelantar y cómo le afectaría una demora. Empiece con su nombre y correo.')
  note = t('Stonehaven acts as your mortgage broker. This planning review is an estimate. Financing is subject to documentation, underwriting and availability.',
           'Stonehaven actúa como intermediario hipotecario. La revisión es una estimación. El financiamiento depende de la documentación, la evaluación y la disponibilidad.')
  about_label = t('Where are you building? Tell us about the lot, rough budget and target start date.', '¿Dónde va a construir? Cuéntenos sobre el terreno, el presupuesto y la fecha de inicio.')
 if calculator:
  heading = t('Check my cash before the first draw', 'Revisar mi efectivo antes del primer desembolso')
  intro = t('We can check your funding gap against the first contractor payment and an inspection delay. You can request a review without sharing your figures.',
            'Podemos comparar el déficit con la primera factura y una demora en la inspección. Puede pedir la revisión sin enviar sus cifras.')
 if guide == 'draw-gap':
  heading = t('Which bills come due first?', '¿Qué facturas vencen primero?')
  submit = t('Review my draw schedule', 'Revisar mis desembolsos')
  intro = t('We can check your invoice dates against inspections, holdbacks and expected reimbursements.', 'Podemos comparar las fechas de pago con las inspecciones, las retenciones y los reembolsos previstos.')
  about_label = t('Where is the build and when do you expect the next payment and draw?', '¿Dónde está la obra y cuándo prevé el próximo pago y desembolso?')
 if path.endswith('/commercial/spec-home-construction-loans'):
  heading = t('Can you start the next home before the first sale?', '¿Puede empezar la próxima casa antes de la primera venta?')
  submit = t('Review my next three starts', 'Revisar mis próximas tres obras')
  intro = t('We can compare one start with several and check what happens if your first sale closes 60 days late.', 'Podemos comparar una sola obra con varias y revisar qué pasa si la primera venta se retrasa 60 días.')
  about_label = t('Where are the lots, how many homes will overlap and when do you want to start?', '¿Dónde están los lotes, cuántas obras coincidirán y cuándo quiere empezar?')
 if path.endswith('/commercial/land-development-loans'):
  heading = t('Will the next lot sale cover site work?', '¿La próxima venta cubrirá la urbanización?')
  submit = t('Review my subdivision', 'Revisar mi subdivisión')
  intro = t('We can map upcoming site costs against release payments and your next lot closing.', 'Podemos comparar los costos de urbanización con los pagos de liberación y la próxima venta de lotes.')
  about_label = t('Where is the site, how many lots are planned and which approvals are in hand?', '¿Dónde está el terreno, cuántos lotes prevé y qué autorizaciones tiene?')
 if guide == 'lot-release':
  heading = t('Plan the next start around your lot sales', 'Planifique la obra según sus ventas de lotes')
  submit = t('Review my release schedule', 'Revisar mi calendario de liberaciones')
  intro = t('We can check what each closing leaves for construction and how a delayed sale affects your next start.', 'Podemos revisar cuánto queda para construir tras cada cierre y cómo afectaría una demora a la siguiente obra.')
  about_label = t('Where is the project, how many lots are left and when is the next sale?', '¿Dónde está el proyecto, cuántos lotes quedan y cuándo es la próxima venta?')
 if guide == 'owned-land':
  heading = t('How far will your land equity go?', '¿Cuánto cubrirá el capital de su terreno?')
  submit = t('Review my land equity and payoff', 'Revisar mi terreno y la deuda')
  intro = t('We can separate the payoff due at closing from the cash you may need to advance for the first contractor invoice.', 'Podemos separar la deuda que debe liquidar al cierre del efectivo que necesitará adelantar para la primera factura.')
  about_label = t('Where are you building, what must be paid off before demolition or site work, and when do you start?', '¿Dónde construirá, qué deuda debe liquidar antes de la demolición o preparación del terreno y cuándo empieza?')
 if guide == 'term-sheet':
  heading = t('Which offer fits your payment schedule?', '¿Qué oferta se ajusta a sus pagos?')
  submit = t('Compare my loan offers', 'Comparar mis ofertas')
  intro = t('Compare the first advance, reserve, fees, draw delays and cost of extending both offers on one calendar. Ask us for a secure way to share documents.', 'Compare el anticipo, la reserva, los cargos, las demoras y el costo de prórroga en un solo calendario. Pídanos un medio seguro para enviar documentos.')
  about_label = t('Where is the project, when do you need to close and which terms are you weighing?', '¿Dónde está el proyecto, cuándo necesita cerrar y qué condiciones está comparando?')
 if guide == 'builder-cash':
  heading = t('How much cash will your build need?', '¿Cuánto efectivo necesitará para su obra?')
  intro = t('We can review what your land equity may cover, what you may need at closing and which bills come due before the first construction draw.',
            'Podemos revisar qué parte podría cubrir con el capital de su terreno, cuánto efectivo podría necesitar al cierre y qué gastos vencerán antes del primer desembolso.')
  details = t('Add your land and budget details (optional)', 'Añadir datos del terreno y del presupuesto (opcional)')
  about_label = t('Where are you building? Include your estimated build cost and whether you own the lot or plan to buy it.',
                  '¿Dónde va a construir? Indique el costo estimado de la obra y si ya tiene el terreno o piensa comprarlo.')
 if guide == 'interest-reserve':
  submit = t('Check my interest reserve', 'Revisar mi reserva de intereses')
  heading = t('Review the reserve for my build','Revisar la reserva de mi obra')
  intro = t('Share your name and email. We can review how a later sale or refinance would change your cash needs.',
            'Comparta su nombre y correo. Podemos revisar cuánto efectivo necesitaría si se retrasa la venta o el refinanciamiento.')
  details = t('Add a project location or expected completion date (optional)','Añadir la ubicación o la fecha prevista de terminación (opcional)')
 eyebrow = '' if builder else '<span class="eyebrow">'+t('Start a conversation','Inicie una conversación')+'</span>'
 estimate = ''
 if calculator:
  estimate = f'''<div id="estimate-choice" class="lf-field full" hidden>
  <label class="estimate-opt-in"><input type="checkbox" id="include-estimate" autocomplete="off" disabled/> {t('Include my planning estimate','Incluir mi estimación en la consulta')}</label>
  <small id="estimate-help">{t('Change a project figure to share a sizing estimate. The example and the separate invoice and interest checks stay private.', 'Cambie una cifra del proyecto para compartir la estimación. El ejemplo y los cálculos de facturas e intereses quedan privados.')}</small>
  <div id="estimate-preview" hidden><label for="estimate-summary">{t('Figures included with this inquiry','Cifras que se enviarán con esta consulta')}</label>
  <textarea id="estimate-summary" name="estimate_summary" rows="3" readonly disabled></textarea>
  <a href="#construction-planner">{t('Edit calculator inputs','Editar los datos de la calculadora')}</a></div></div>'''
 booking = '' if guide else f' · <a href="{prefix}/book?product={product}">{t("Book a conversation","Reserve una conversación")}</a>'
 example = review_example(t, prefix) if service else ''
 layout = ' review-pair' if service else ''
 if builder:
  eyebrow = '<span class="review-kicker">'+t('Construction cash review','Revisión del efectivo para la obra')+'</span>'
 markup = f'''<section class="lead inquiry-quick" id="quick-inquiry"><div class="wrap{layout}"><div class="lead-card">
 {eyebrow}<h2>{heading}</h2>
 <p class="sub">{intro}</p>
 <form class="lead-form" data-sh-form="{source}" data-sh-product="{product}" data-sh-event="lead" data-sh-lang="{t('en','es')}" data-sh-about-prefix="{escape(purpose,quote=True)}" method="POST" action="{prefix}/thanks-quote" data-netlify="true" netlify-honeypot="company_website" novalidate>
 <input type="hidden" name="product" value="{product}"/><input type="hidden" name="page" value="{source}"/><input type="hidden" name="lang" value="{t('en','es')}"/><input type="hidden" name="form-name" value="lead"/><input type="hidden" name="loan_program" value="{escape(purpose,quote=True)}"/><input type="hidden" name="inquiry_path" value="quick-v1"/>
 <input type="text" name="company_website" class="hp-field" tabindex="-1" autocomplete="off" aria-hidden="true"/>
 <div class="lf-field"><label for="quick-name">{t('Full name','Nombre completo')}</label><input id="quick-name" name="name" type="text" autocomplete="name" required maxlength="120"/></div>
 <div class="lf-field"><label for="quick-email">{t('Email','Correo electrónico')}</label><input id="quick-email" name="email" type="email" autocomplete="email" required maxlength="254"/></div>
 <div class="lf-field"><label for="quick-contact">{t('How should we reply?','¿Cómo prefiere la respuesta?')}</label><select id="quick-contact" name="contact_preference"><option value="Email">{t('Email','Correo electrónico')}</option><option value="Text">{t('Text message','Mensaje de texto')}</option></select></div>
 <div class="lf-field"{" data-text-contact" if builder else ""}><label for="quick-phone">{t('Mobile number (needed for text)','Celular (necesario para texto)')}</label><input id="quick-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" aria-describedby="quick-phone-help"/><small id="quick-phone-help">{t('Optional if you prefer email.','Opcional si prefiere correo.')}</small></div>
 {estimate}<details class="quick-details"><summary>{details}</summary><div class="lf-field"><label for="quick-about">{about_label}</label><textarea id="quick-about" name="about" rows="3" maxlength="1000" aria-describedby="quick-privacy"></textarea><small id="quick-privacy">{t('A location, financing goal or timing is enough. No SSNs, account numbers or private documents.','Basta con ubicación, objetivo o plazo. No incluya SSN, números de cuenta ni documentos privados.')}</small></div></details>
 <div class="lead-actions"><span class="note">{consent} <a href="{prefix}/privacy">{t('Privacy policy','Privacidad')}</a>.</span><button class="lead-submit" type="submit">{submit}</button></div>
 </form><div class="lead-success" role="status" aria-live="polite"><div class="ok">{t('Thank you. Your inquiry was submitted.','Gracias. Su consulta fue enviada.')}</div><p>{t('Our team will review it and respond by your preferred method. This is not an approval or a rate quote.','Nuestro equipo la revisará y responderá por el medio elegido. No es una aprobación ni una cotización.')}</p></div>
 <p class="quick-alternatives"><a href="{full}">{t('Ready with the numbers? Use the detailed review','¿Tiene las cifras? Use la revisión detallada')}</a>{booking}</p>
 <p class="quick-note">{note}</p>
 </div>{example}</div></section>'''
 return markup if calculator else block('QUICK',markup)

def evidence(kind,es,cta,level=3):
 prefix='/es' if es else ''
 if kind=='dscr':
  title='Un préstamo DSCR para liquidar deuda puente' if es else 'A DSCR loan to retire bridge debt'
  copy='En agosto de 2026, Stonehaven reportó haber gestionado aproximadamente $225,000 de financiamiento sobre un alquiler unifamiliar en Florida valorado en unos $300,000, al 75% LTV, para liquidar un préstamo de dinero privado próximo a vencer.' if es else 'In August 2026, Stonehaven reported arranging approximately $225,000 against a Florida single-family rental valued at about $300,000, at 75% LTV, to pay off a maturing hard-money loan.'
  slug='florida-dscr-cash-out-refinance-75-ltv-hard-money-payoff'
  limit='El plazo y los términos fueron específicos de esa operación y su expediente preparado; no son una oferta actual ni una promesa de cierre.' if es else 'The timing and terms belonged to that transaction and its prepared file. They are not current pricing or a standard closing promise.'
 else:
  title='Construcción con capital aportado en el terreno' if es else 'Construction with equity already in the land'
  copy='En septiembre de 2026, Stonehaven reportó haber gestionado financiamiento para el 100% del presupuesto de construcción declarado de un proyecto de demolición y reconstrucción en Brookhaven, Georgia, con capital del constructor en el terreno.' if es else 'In September 2026, Stonehaven reported arranging financing for 100% of the stated construction budget on a Brookhaven, Georgia teardown and rebuild, with the builder’s equity in the land.'
  slug='brookhaven-ga-100-ltc-ground-up-construction'
  limit='No equivale al 100% de todos los costos del proyecto ni establece que otro constructor no necesite efectivo.' if es else 'This is not 100% of every project cost and does not establish that another builder needs no cash.'
 return '<article class="inquiry-evidence"><span class="eyebrow">'+('Operación reportada por Stonehaven' if es else 'Company-reported transaction')+'</span><h'+str(level)+'>'+title+'</h'+str(level)+'><p>'+copy+'</p><p class="quick-note">'+limit+'</p><p><a href="'+prefix+'/blog/'+slug+'">'+(('Lea el caso DSCR' if kind=='dscr' else 'Lea el caso de construcción') if es else ('Read the DSCR case study' if kind=='dscr' else 'Read the construction case study'))+'</a> · <a href="'+cta+'">'+('Hable de su proyecto' if es else 'Discuss your project')+'</a></p></article>'

def clean(text):
 return re.sub(r'<!-- INQUIRY-JOURNEY:[A-Z]+:START -->.*?<!-- INQUIRY-JOURNEY:[A-Z]+:END -->','',text,flags=re.S).replace(STYLE,'')

def transform(text,path):
 es=path.startswith('/es/');local=path[3:] if es else path
 text=clean(text)
 if 'noindex' in text or '<main>' not in text:return text
 if local in ARTICLE_GUIDES:
  prefix='/es' if es else ''
  if local in TOOL_GUIDES:
   purposes = {
    'draw-gap': ('Construction draw and working capital review', 'Revisión de desembolsos y capital de trabajo'),
    'lot-release': ('Subdivision lot release review', 'Revisión de liberación de lotes'),
    'owned-land': ('Construction on owned land', 'Construcción en terreno propio'),
    'term-sheet': ('Construction term sheet comparison', 'Comparación de propuestas de construcción'),
   }
   purpose=purposes[TOOL_GUIDES[local]][int(es)]
   marker='<div id="builder-review-placement"></div>'
  elif local == BUILDER_CASH_GUIDE:
   purpose='Revisión del efectivo para obra nueva' if es else 'Ground-up construction cash review'
   marker='<div id="builder-cash-review-placement"></div>'
  else:
   purpose='Reserva de intereses para construcción' if es else 'Construction interest reserve review'
   marker='<div id="reserve-review-placement"></div>'
  form=quick_form('Commercial',purpose,es,path,prefix+'/commercial/construction-loans#inquire')
  if text.count(marker) != 1:
   raise ValueError('Expected one article inquiry location: '+path)
  return text.replace(marker,form).replace('</head>',STYLE+'</head>')
 persona=local.startswith('/dscr/')
 home=local=='/'
 if not home and local not in PRIORITY and not persona:return text
 prefix='/es' if es else ''
 if home:
  home_anchor='#enquire' if es else '#inquire'
  proof=block('PROOF','<section class="wrap inquiry-proof"><h2>'+('De la estructura al cierre' if es else 'From financing structure to closing')+'</h2><div class="inquiry-proof-grid">'+evidence('construction',es,prefix+'/commercial/construction-loans#quick-inquiry')+evidence('dscr',es,home_anchor)+'</div></section>')
  pos=text.index('</section>',text.index('positioning-guides'))+len('</section>');text=text[:pos]+proof+text[pos:]
 else:
  if persona:
   product='DSCR';m=re.search(r'<span class="eyebrow">DSCR · (.*?)</span>',text);purpose=m[1] if m else 'Rental property financing'
  else:product,en,spanish=PRIORITY[local];purpose=spanish if es else en
  # Primary hero links jump to the short path; detailed tools remain available.
  start=text.index('<main>');end=text.index('</section>',start)
  hero=text[start:end]
  action_label=('Revisar mi presupuesto' if es else 'Review my build budget') if local=='/commercial/construction-loans' else ('Hablemos de su financiamiento' if es else 'Discuss your financing')
  if local=='/commercial/spec-home-construction-loans':
   action_label='Revisar mis obras' if es else 'Review my spec builds'
  if local=='/commercial/land-development-loans':
   action_label='Revisar mi subdivisión' if es else 'Review my subdivision'
  hero=re.sub(r'(<a class="btn-primary" href=")[^"]+(">).*?(</a>)',lambda m:m[1]+'#quick-inquiry'+m[2]+action_label+m[3],hero,count=1,flags=re.S)
  if local=='/commercial/construction-loans':
   hero = re.sub(r'<a class="btn-quiet" href="#example">.*?</a>', '', hero)
  text=text[:start]+hero+text[end:]
  if local in ['/dscr','/dscr/cash-out-refinance','/dscr/bridge-loan-refinance','/commercial/construction-loans']:
   kind='construction' if product=='Commercial' else 'dscr'
   anchor=text.find('id="answer"');anchor=anchor if anchor>=0 else text.index('<main>')
   pos=text.index('</section>',anchor)+len('</section>')
   text=text[:pos]+block('PROOF','<section class="wrap inquiry-proof">'+evidence(kind,es,'#quick-inquiry',level=2)+'</section>')+text[pos:]
  if local=='/commercial/construction-loans':
   pos=text.index('</section>',start)+len('</section>')
   text=text[:pos]+block('ROUTES',review_routes(es))+text[pos:]
  # Insert above the existing detailed form/review, or at the end of main.
  match=re.search(r'<section\b[^>]*id="(?:inquire|enquire|review)"',text)
  pos=match.start() if match else text.index('</main>')
  full=prefix+'/dscr-review' if product=='DSCR' else ('#enquire' if 'id="enquire"' in text else '#inquire')
  if product=='Commercial' and not match:full=prefix+'/commercial'+('#enquire' if es else '#inquire')
  text=text[:pos]+quick_form(product,purpose,es,path,full)+text[pos:]
 return text.replace('</head>',STYLE+'</head>')
