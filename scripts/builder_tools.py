"""Render the bilingual worksheets in their existing construction guides."""
from html import escape
import re
from construction_review import timing_fields, offer_sheet

GUIDES = {
    '/blog/ground-up-construction-draw-schedule-cash-flow': 'draw-gap',
    '/blog/subdivision-loan-lot-release-prices': 'lot-release',
    '/blog/construction-loan-property-already-owned-mortgage-payoff': 'owned-land',
    '/blog/construction-loan-term-sheet-comparison': 'term-sheet',
}


def number(key, label, value, *, minimum=0, maximum=1000000000000, integer=False, optional=False):
    mode, step = ('numeric', '1') if integer else ('decimal', '0.01')
    required = '' if optional else ' required'
    return (f'<label for="{key}">{escape(label)}<input id="{key}" type="number" inputmode="{mode}" '
            f'min="{minimum}" max="{maximum}" step="{step}" value="{value}"{required}/></label>')


def metrics(prefix, items):
    return '<dl>' + ''.join(f'<div><dt>{escape(label)}</dt><dd id="{prefix}-{key}"></dd></div>'
                            for key, label in items) + '</dl>'


def lot_editor(t):
    fields = [
        ('sale', 180000, t('Lot sale price ($)', 'Precio de venta por lote ($)')),
        ('costs', 9000, t('Selling costs per lot ($)', 'Gastos por venta ($)')),
        ('release', 125000, t('Release payment per lot ($)', 'Pago de liberación por lote ($)')),
        ('start', 60000, t('Cash set aside per sale for new builds ($)', 'Efectivo por venta para nuevas obras ($)')),
    ]
    base = number('lr-debt', t('Development loan balance ($)', 'Deuda de urbanización ($)'), 2000000)
    base += number('lr-count', t('Lots to sell', 'Lotes por vender'), 20, minimum=1, maximum=500, integer=True)
    base += ''.join(number('lr-' + key, label, default) for key, default, label in fields)
    custom = ''.join(number('lr-custom-' + key, label, '', optional=True) for key, _, label in fields)
    summary = metrics('lr', [
        ('net', t('First sale after costs and debt', 'Primera venta neta de gastos y deuda')),
        ('gap', t('After the first build allocation', 'Tras el primer aporte a la obra')),
        ('funding', t('Peak cash shortfall', 'Déficit máximo de efectivo')),
        ('cash', t('Ending cash before outside funding', 'Saldo final antes de aportes externos')),
    ])
    heads = [t('Sale', 'Venta'), t('Lot', 'Lote'), t('Paydown', 'Abono'), t('Loan left', 'Deuda restante'),
             t('Net sale', 'Venta neta'), t('Cash to date', 'Saldo acumulado')]
    return f'''
    <div class="bt-grid">{base}</div>
    <details id="lr-custom"><summary>{t('Edit individual lots and sale order', 'Editar lotes y orden de venta')}</summary>
    <p>{t('Select a sale. Blank fields use the amounts above. Move the selected lot to test another sequence.', 'Elija una venta. Los campos vacíos usan los importes anteriores. Mueva el lote para probar otro orden.')}</p>
    <label for="lr-selected">{t('Sale and lot', 'Venta y lote')}<select id="lr-selected"></select></label>
    <div class="bt-grid">{custom}</div>
    <div class="bt-controls"><button type="button" id="lr-up">{t('Sell earlier', 'Vender antes')}</button>
    <button type="button" id="lr-down">{t('Sell later', 'Vender después')}</button></div></details>''', f'''
    {summary}<p id="lr-comment" role="status"></p>
    <div class="cash-timing" id="late-sale">
    <h3>{t('Will the first sale fund the next house?', '¿Alcanzará la primera venta para la próxima casa?')}</h3>
    <p>{t('Test starting before that sale closes. Keep the same first build allocation and add only the extra cost of waiting. This check leaves the sale schedule above unchanged.', 'Pruebe iniciar la obra antes de cerrar la venta. Mantenga el primer aporte y añada solo el costo adicional de la espera. El calendario anterior no cambia.')}</p>
    <div class="timing-fields">
    {number('lr-delay', t('Months late', 'Meses de demora'), 2, maximum=120, integer=True)}
    {number('lr-carry', t('Extra monthly cost ($)', 'Costo mensual adicional ($)'), 3000)}
    </div>
    <div class="cash-band" role="status" aria-atomic="true">
    <dl><div><dt>{t('Shortfall if sold on time', 'Faltante sin demora')}</dt><dd id="lr-ontime"></dd></div>
    <div><dt>{t('Extra cost of waiting', 'Costo de la espera')}</dt><dd id="lr-extra"></dd></div></dl>
    <dl class="cash-totals"><div><dt>{t('Needed before late sale','Antes de la venta tardía')}</dt><dd id="lr-before"></dd></div>
    <div><dt>{t('Shortfall after late sale','Faltante después de vender')}</dt><dd id="lr-after"></dd></div></dl>
    <p id="lr-warning" hidden>{t('Use 0 to 120 whole months and a nonnegative monthly cost.', 'Use entre 0 y 120 meses enteros y un costo mensual no negativo.')}</p></div>
    <p class="timing-limit">{t('Assumes the first build allocation is due before the delayed sale, with no new advances. A zero shortfall means the sale covers the modeled costs.', 'El primer aporte vence antes de la venta tardía y no hay nuevos desembolsos. Un faltante de cero significa que la venta cubre los costos previstos.')}</p></div>
    <details><summary>{t('See the sale-by-sale schedule', 'Ver el calendario de ventas')}</summary>
    <div class="bt-scroll" role="region" tabindex="0" aria-label="{t('Lot sales', 'Ventas de lotes')}">
    <table><thead><tr>{''.join('<th scope="col">'+h+'</th>' for h in heads)}</tr></thead><tbody id="lr-sales"></tbody></table></div></details>'''


def land_editor(t):
    fields = [
        number('le-land', t('Recognized land basis ($)', 'Valor del terreno aceptado ($)'), 600000),
        number('le-payoff', t('Debt to pay off ($)', 'Deuda por liquidar ($)'), 200000),
        number('le-hard', t('Remaining eligible budget ($)', 'Presupuesto elegible pendiente ($)'), 1400000),
        number('le-excluded', t('Other unfunded costs ($)', 'Otros costos sin financiar ($)'), 35000),
        number('le-value', t('Completed value ($)', 'Valor al terminar ($)'), 3000000, minimum=1),
        number('le-ltc', t('Loan-to-cost limit (%)', 'Límite sobre costo (%)'), 80, minimum=0.1, maximum=100),
        number('le-ltv', t('Completed-value limit (%)', 'Límite sobre valor final (%)'), 65, minimum=0.1, maximum=100),
    ]
    summary = metrics('le', [
        ('landEquity', t('Land basis less payoff', 'Valor aceptado menos deuda')),
        ('loan', t('Estimated loan', 'Préstamo estimado')),
        ('byCost', t('Cost ceiling', 'Límite según costo')),
        ('byValue', t('Value ceiling', 'Límite según valor')),
        ('available', t('Loan left for construction', 'Préstamo disponible para la obra')),
        ('gap', t('Funding gap including other costs', 'Déficit con otros gastos')),
    ])
    return '<div class="bt-grid">' + ''.join(fields) + '</div>', summary + '<p id="le-comment" role="status"></p>' + timing_fields(t)


def term_editor(t):
    common = [
        number('tc-cost', t('Eligible project cost ($)', 'Costo elegible del proyecto ($)'), 2000000, minimum=1),
        number('tc-uses', t('Uses still to fund ($)', 'Gastos por financiar ($)'), 1700000),
        number('tc-value', t('Completed value ($)', 'Valor final ($)'), 3000000, minimum=1),
        number('tc-months', t('Months to payoff', 'Meses hasta liquidar'), 12, minimum=1, maximum=600, integer=True),
    ]
    offers = [
        ('loan', t('Commitment ($)', 'Préstamo ($)'), 1500000, 1600000),
        ('average', t('Average drawn ($)', 'Saldo promedio ($)'), 900000, 960000),
        ('rate', t('Annual rate (%)', 'Tasa anual (%)'), 9, 10),
        ('points', t('Points (%)', 'Puntos (%)'), 2, 1),
        ('reserve', t('Interest reserve inside loan ($)', 'Reserva dentro del préstamo ($)'), 75000, 90000),
        ('fees', t('Other fees ($)', 'Otros cargos ($)'), 0, 0),
    ]
    comparisons = [
        ('ltc', t('Loan to cost', 'Préstamo sobre costo')),
        ('ltv', t('Loan to completed value', 'Préstamo sobre valor final')),
        ('gap', t('Budget gap before adjustments', 'Déficit antes de ajustes')),
        ('unreserved', t('Commitment outside reserve', 'Importe sin la reserva')),
        ('charge', t('Origination points', 'Costo de los puntos')),
        ('interest', t('Estimated interest', 'Intereses estimados')),
        ('uncovered', t('Interest beyond reserve', 'Intereses sin reserva')),
        ('total', t('Interest, points and fees', 'Intereses, puntos y cargos')),
    ]
    columns = ''
    results = ''
    for letter, index in [('A', 2), ('B', 3)]:
        prefix = 'tc-' + letter
        title = t('Proposal ', 'Propuesta ') + letter
        fields = ''.join(number(prefix + '-' + row[0], row[1], row[index],
                               minimum=1 if row[0] == 'loan' else 0,
                               maximum=100 if row[0] in ('rate', 'points') else 1000000000000) for row in offers)
        columns += f'<fieldset><legend>{title}</legend>{fields}</fieldset>'
    for key, label in comparisons:
        results += f'<div><dt>{label}</dt><dd><span class="bt-sr">A </span><span id="tc-A-{key}"></span></dd><dd><span class="bt-sr">B </span><span id="tc-B-{key}"></span></dd></div>'
    return ('<div class="bt-grid">' + ''.join(common) + '</div><div class="bt-offers">' + columns + '</div>',
            '<div class="bt-compare"><div aria-hidden="true"><span></span><b>A</b><b>B</b></div><dl>' + results + '</dl></div><p id="tc-comment" role="status"></p>')


def draw_editor(t):
    common = number('wc-cash', t('Starting cash ($)', 'Efectivo inicial ($)'), 100000)
    common += number('wc-hold', t('Retainage on each draw (%)', 'Retención por desembolso (%)'), 10, maximum=100)
    common += number('wc-delay', t('Extra days to test on all draws', 'Días extra para cada desembolso'), 14, maximum=3650, integer=True)
    common += number('wc-count', t('Payments to model (1 to 12)', 'Pagos a simular (1 a 12)'), 2, minimum=1, maximum=12, integer=True)
    inputs = f'<div class="bt-grid">{common}</div>'
    for i in range(1,13):
        key = f'wc-{i}-'
        amount = [90000,70000][i-1] if i <= 2 else 0
        fields = number(key+'bill', t('Bill paid ($)', 'Factura pagada ($)'), amount)
        fields += number(key+'paid', t('Day paid', 'Día del pago'), 1+(i-1)*14, maximum=3650, integer=True)
        fields += number(key+'gross', t('Draw before retainage ($)', 'Desembolso antes de retención ($)'), amount)
        fields += number(key+'received', t('Day funds arrive', 'Día de cobro'), 10+(i-1)*14, maximum=3650, integer=True)
        inputs += f'<fieldset class="wc-phase" id="wc-row-{i}" hidden disabled><legend>{t("Payment","Pago")} {i}</legend><div class="bt-grid">{fields}</div></fieldset>'
    summary = metrics('wc', [
        ('base', t('Extra cash needed on schedule', 'Déficit sin demora')),
        ('gap', t('Extra cash needed with delay', 'Déficit con demora')),
        ('held', t('Total retained', 'Total retenido')),
        ('end', t('Cash after all listed draws', 'Saldo tras los desembolsos')),
    ])
    heads = [t('Day','Día'),t('Paid','Pagado'),t('Net draw','Desembolso neto'),t('Cash after payments','Saldo tras pagar'),t('End of day','Saldo al cierre')]
    outputs = summary + f"""
    <p role="status" id="wc-comment"></p>
    <details><summary>{t('See cash by day with the delay','Ver saldos diarios con demora')}</summary>
    <div class="bt-scroll" role="region" tabindex="0" aria-label="{t('Cash by day','Saldos diarios')}"><table>
    <thead><tr>{''.join('<th scope="col">'+h+'</th>' for h in heads)}</tr></thead><tbody id="wc-days"></tbody></table></div></details>"""
    return inputs, outputs



def add_tools(html, path):
    es = path.startswith('/es/')
    guide = GUIDES.get(path.removeprefix('/es'))
    if not guide:
        return html
    def t(en, sp):
        return sp if es else en

    if guide == 'draw-gap':
        anchor = 'draw-calculator'
        heading = t('Will a late draw leave you short?', '¿Le faltará efectivo si se retrasa un desembolso?')
        intro = t('Use day 0 as the start of your schedule. Enter each bill and its expected reimbursement. For a deposit you cannot draw against, enter zero for the draw.',
                  'Use el día 0 como inicio. Indique cada pago y su reembolso previsto. Si un anticipo no es reembolsable, indique cero como desembolso.')
        inputs, outputs = draw_editor(t)
        note = t('Bills go out before same-day receipts. The delay shifts all receipts, leaving bills in place. Retainage stays withheld. The ending balance excludes any extra cash you might add. Include interest and fees as separate bills if applicable.',
                 'Los pagos preceden a los cobros del mismo día. La demora aplaza todos los cobros, sin cambiar los pagos. La retención no se libera. El saldo final excluye aportes adicionales. Anote intereses y cargos por separado si corresponde.')
        error = t('Check each payment. Use 1 to 12 payments, days 0 to 3650, nonnegative amounts and 0% to 100% retainage. A draw cannot exceed its bill or arrive before payment.',
                  'Revise cada pago. Use de 1 a 12 pagos, días de 0 a 3650, importes no negativos y retención del 0% al 100%. El desembolso no puede superar la factura ni preceder al pago.')
    elif guide == 'lot-release':
        anchor = 'lot-release-example'
        heading = t('Will lot sales fund your next builds?', '¿Alcanzan las ventas para las próximas obras?')
        intro = t('Start with the same terms for each lot. Adjust individual sales below to test which lots should close first.',
                  'Comience con los mismos importes para cada lote. Ajuste las ventas para probar qué lotes conviene vender primero.')
        inputs, outputs = lot_editor(t)
        note = t('Start with zero cash. Each sale pays costs and debt, then sets cash aside for construction. The last lot repays all remaining principal. Negative balances show cash needed. Include any site work in the cash set aside. Excludes new advances and interest.',
                 'El saldo inicial es cero. Cada venta cubre gastos y deuda antes de apartar efectivo para obras. La última liquida la deuda restante. Los saldos negativos indican faltantes. Incluya la urbanización en el efectivo reservado. Se excluyen nuevos desembolsos e intereses.')
        error = t('Enter 1 to 500 whole lots and nonnegative dollar amounts. Check any individual sale edits.',
                  'Indique de 1 a 500 lotes enteros e importes no negativos. Revise los cambios de cada venta.')
    elif guide == 'owned-land':
        anchor = 'land-equity-calculator'
        heading = t('How much cash will I need if I own the land?', '¿Cuánto efectivo necesito si ya tengo el terreno?')
        intro = t('Use the land basis accepted for financing. Include all remaining eligible costs once, including financing and contingency.',
                  'Use el valor del terreno aceptado para financiar. Incluya una sola vez los costos elegibles pendientes, el financiamiento y los imprevistos.')
        inputs, outputs = land_editor(t)
        note = t('The estimate caps the loan at the lowest of the cost limit, value limit and remaining eligible uses. The cash gap includes unfunded costs. Closing cash and money needed between draws can differ.',
                 'El préstamo se limita al menor de los topes por costo, valor y usos elegibles pendientes. El déficit incluye gastos sin financiar. El efectivo al cierre y entre desembolsos puede variar.')
        error = t('Use nonnegative amounts, a positive cost and completed value, and limits from 0.1% to 100%.',
                  'Use importes no negativos, costo y valor final positivos y límites de 0.1% a 100%.')
    else:
        anchor = 'term-sheet-calculator'
        heading = t('Compare two construction loan offers', 'Compare dos ofertas de construcción')
        intro = t('Use the same budget for both offers. Include the financing allowance once in costs and remaining uses. Enter each offer’s average outstanding balance over the loan term.',
                  'Use el mismo presupuesto para ambas ofertas. Incluya una vez la provisión financiera en los costos y gastos pendientes. Indique el saldo promedio de cada préstamo durante el plazo.')
        inputs, outputs = term_editor(t)
        note = t('The gap compares remaining uses with each commitment. Reconcile the budget allowance with actual charges before relying on it. Interest uses the average balance and months divided by 12. Points apply to the commitment. The reserve is earmarked for interest inside the loan and adds no separate fee.',
                 'El déficit compara los gastos pendientes con cada préstamo. Ajuste la provisión a los cargos reales. Los intereses usan el saldo promedio y los meses divididos entre 12. Los puntos se calculan sobre el préstamo. La reserva dentro del préstamo cubre intereses y no suma otro cargo.')
        error = t('Check both offers. Average balance and reserve cannot exceed the loan. Use positive costs, value and loans, 1 to 600 whole months, and rates and points from 0% to 100%.',
                  'Revise las dos ofertas. El saldo promedio y la reserva no pueden superar el préstamo. Use costos, valor y préstamos positivos, de 1 a 600 meses enteros y tasas y puntos del 0% al 100%.')
    actions = {
        'owned-land': t('Review my land equity and payoff', 'Revisar mi terreno y la deuda'),
        'lot-release': t('Review my release schedule', 'Revisar mi calendario de liberaciones'),
        'term-sheet': t('Compare my loan offers', 'Comparar mis ofertas'),
        'draw-gap': t('Review my draw schedule', 'Revisar mis desembolsos'),
    }
    marker = '<div id="builder-worksheet"></div>'
    if html.count(marker) != 1:
        raise ValueError('Missing worksheet location: ' + path)
    section = f'''<div id="{anchor}" class="bt-anchor">
    <noscript><p>{t('Enable JavaScript to edit the calculator. The worked example and inquiry form are available below.', 'Active JavaScript para editar la calculadora. El ejemplo y la consulta están disponibles a continuación.')}</p></noscript>
    <section class="builder-tool" data-builder-tool="{guide}" aria-labelledby="bt-heading" hidden>
    <h2 id="bt-heading">{heading}</h2><p>{intro}</p>
    {inputs.strip()}
    <p class="bt-error" role="alert" hidden>{error}</p>
    <div class="bt-results">{outputs}
    <a class="btn-primary cash-cta" data-sh-inquiry-cta="construction-result" href="#quick-inquiry">{actions[guide]}</a></div>
    <p class="bt-note">{note}</p>
    <p class="bt-note">{t('These examples use hypothetical terms. Calculator amounts stay in your browser.', 'Los ejemplos usan condiciones hipotéticas. Las cifras de la calculadora se quedan en su navegador.')}</p>
    {offer_sheet(t) if guide == "term-sheet" else ""}<button type="button" id="bt-reset">{t('Reset example', 'Restablecer el ejemplo')}</button></section></div>'''
    assets = '<link rel="stylesheet" href="/builder-tools.css?v=2"/><script src="/js/builder-math.js?v=2" defer></script>'
    if guide == 'owned-land':
        assets += '<script src="/js/construction-math.js?v=3" defer></script><script src="/js/construction-timing.js?v=1" defer></script>'
    assets += '<script src="/js/builder-tools.js?v=2" defer></script>'
    if guide in ('owned-land', 'lot-release'):
        assets += '<link rel="stylesheet" href="/construction-review.css?v=1"/>'
    # Existing generated articles can contain older cache versions.
    html = re.sub(r'<link rel="stylesheet" href="/(?:builder-tools|construction-review)\.css\?v=\d+"/>|<script src="/js/(?:builder-math|builder-tools|construction-math|construction-timing)\.js\?v=\d+" defer></script>', '', html)
    html = html.replace('</head>', assets + '</head>')
    html = re.sub(r'<!-- TOOL-ENTRY -->.*?<!-- /TOOL-ENTRY -->', '', html, flags=re.S)
    html = re.sub(r' · ((?:Updated|Actualizado) <time[^>]*>[^<]+</time>)',
                  lambda m: ' <span class="bt-updated">' + m[1] + '</span>', html, count=1)
    links = f'''<!-- TOOL-ENTRY --><div class="inquiry-hero-actions bt-entry">
    <a class="btn-primary" id="bt-open" hidden href="#{anchor}">{t('Use the calculator', 'Usar la calculadora')}</a>
    <a data-sh-inquiry-cta="construction-article" href="#quick-inquiry">{actions[guide]}</a></div><!-- /TOOL-ENTRY -->'''
    html = html.replace('</section>', links + '</section>', 1)
    return html.replace(marker, section)
