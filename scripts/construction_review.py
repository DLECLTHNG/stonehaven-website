"""Public construction cash review. Amounts are local to the worksheet."""
from html import escape


def timing_fields(t):
    def field(id_, label, value):
        return f'<label for="{id_}">{escape(label)}<input type="number" inputmode="decimal" id="{id_}" min="0" max="1000000000000" step="0.01" required value="{value}"/></label>'

    return f'''<div class="cash-timing" id="first-draw" hidden>
    <h3>{t('What if the first draw comes late?', '¿Y si se retrasa el primer desembolso?')}</h3>
    <p>{t('Assume you set aside the full funding gap at closing. Enter only bills you expect to pay first and recover from construction draws. These bills are already in your budget.', 'Suponga que aparta al cierre todo el efectivo que falta para el proyecto. Indique solo facturas ya presupuestadas que pagará antes de recibir el reembolso de la obra.')}</p>
    <div class="timing-fields">
    {field('first-invoice',t('First bill you advance ($)', 'Primera factura que anticipa ($)'),120000)}
    {field('next-invoice',t('Next bill if the draw is late ($)', 'Otra factura si hay demora ($)'),60000)}
    </div>
    <div class="cash-band" role="status" aria-atomic="true">
    <dl><div><dt>{t('Funding gap', 'Déficit del proyecto')}</dt><dd id="cash-permanent"></dd></div>
    <div><dt>{t('First bill', 'Primera factura')}</dt><dd id="cash-advance"></dd></div></dl>
    <dl class="cash-totals"><div><dt>{t('Before the first draw', 'Antes del desembolso')}</dt><dd id="cash-first"></dd></div>
    <div><dt>{t('With the delay', 'Con demora')}</dt><dd id="cash-late"></dd></div></dl>
    <p id="cash-warning" hidden>{t('Check the two bills. Use nonnegative amounts that together fit within the financing left for the build.', 'Revise las dos facturas. Use importes no negativos cuya suma no supere los fondos disponibles para la obra.')}</p>
    </div>
    <p class="timing-limit">{t('Assumes full reimbursement later. Check the actual first advance, inspection date and any holdback. Required reserves may be extra.', 'Supone reembolso total posterior. Confirme el anticipo inicial, la inspección y las retenciones. Podrían exigirse reservas adicionales.')}</p>
    </div>'''


def review_routes(es):
    prefix = '/es' if es else ''
    t = lambda en, sp: sp if es else en
    links = [
        ('lot', '/construction-loan-calculator?example=purchase#construction-planner',
         t('Buying a lot', 'Comprar un lote'), t('Estimate cash for land and construction', 'Calcule el efectivo para terreno y obra')),
        ('land', '/blog/construction-loan-property-already-owned-mortgage-payoff#land-equity-calculator',
         t('Land already owned', 'Terreno propio'), t('Check equity after the mortgage payoff', 'Revise el capital tras liquidar la deuda')),
        ('starts', '/commercial/spec-home-construction-loans#example',
         t('Building several homes', 'Construir varias casas'), t('See what a late sale does to the next start', 'Evalúe una venta tardía y la siguiente obra')),
    ]
    return '<nav class="review-routes" aria-label="'+t('Plan your build','Planifique su obra')+'">'+''.join(
        f'<a href="{prefix}{href}" data-sh-inquiry-cta="review-{tag}"><strong>{title} <span aria-hidden="true">↗</span></strong>{label}</a>'
        for tag, href, title, label in links)+'</nav>'


def review_example(t, prefix):
    return f'''<aside class="review-example" aria-labelledby="review-sample">
    <span class="review-kicker">{t('Sample cash review', 'Ejemplo de revisión')}</span>
    <h3 id="review-sample">{t('The build is covered. Can you pay the crew?', 'La obra está cubierta. ¿Puede pagar a la cuadrilla?')}</h3>
    <p>{t('In this hypothetical build, a $1.6 million loan pays off $200,000 on the land. The remaining $1.4 million covers the build, but the contractor needs payment before reimbursement.', 'En este ejemplo hipotético, un préstamo de $1.6 millones liquida $200,000 de deuda del terreno. Los $1.4 millones restantes cubren la obra, pero hay que pagar al contratista antes del reembolso.')}</p>
    <dl><div><dt>{t('Unfinanced closing costs','Gastos de cierre sin financiar')}</dt><dd>$35,000</dd></div>
    <div><dt>{t('First invoice advanced','Primera factura anticipada')}</dt><dd>$120,000</dd></div>
    <div class="review-total"><dt>{t('Cash before the first draw','Efectivo antes del desembolso')}</dt><dd>$155,000</dd></div></dl>
    <p>{t('If another $60,000 invoice falls due first, you need <strong>$215,000</strong> until reimbursement. Both invoices are in the build budget. Any required reserves are extra.', 'Si vence otra factura de $60,000 antes del reembolso, necesitaría <strong>$215,000</strong>. Ambas facturas ya están en el presupuesto. Las reservas que se exijan serían adicionales.')}</p>
    <a href="{prefix}/construction-loan-calculator?example=owned-land#construction-planner">{t('Change the numbers','Cambiar las cifras')} <span aria-hidden="true">→</span></a>
    </aside>'''


def offer_sheet(t):
    fields = [
        ('Site price or payoff', 'Precio o deuda del terreno'),
        ('Total commitment', 'Importe del préstamo'),
        ('First advance at closing', 'Anticipo al cierre'),
        ('Cash due at closing', 'Efectivo al cierre'),
        ('Reserve inside the loan', 'Reserva dentro del préstamo'),
        ('Points, fees and other costs', 'Puntos, cargos y otros gastos'),
        ('First invoice and due date', 'Primera factura y vencimiento'),
        ('Inspection and draw date', 'Inspección y desembolso'),
        ('Retainage and release date', 'Retención y fecha de liberación'),
        ('Peak cash before reimbursement', 'Efectivo antes del reembolso'),
        ('Maturity and planned payoff', 'Vencimiento y liquidación prevista'),
        ('Extension conditions and cost', 'Condiciones y costo de prórroga'),
        ('If the sale slips 60 days', 'Si la venta se retrasa 60 días'),
    ]
    rows = ''.join(f'<tr><th scope="row">{t(*item)}</th><td></td><td></td></tr>' for item in fields)
    return f'''<details id="tc-blank">
    <summary>{t('Print a blank comparison sheet', 'Imprimir una hoja de comparación en blanco')}</summary>
    <div class="offer-sheet">
    <h3>{t('Construction financing comparison', 'Comparación de financiamiento de obra')}</h3>
    <p>{t('Use one budget and the same planned sale date for both offers. Mark anything still to confirm.', 'Use el mismo presupuesto y la misma fecha de venta para ambas ofertas. Marque lo que falta confirmar.')}</p>
    <table><thead><tr><th scope="col">{t('Amount or date', 'Importe o fecha')}</th><th scope="col">A</th><th scope="col">B</th></tr></thead><tbody>{rows}</tbody></table>
    <p>Stonehaven Lending · stonehavencre.com · {t('Planning worksheet only', 'Hoja de planificación')}</p>
    <button type="button" id="tc-print">{t('Print this sheet', 'Imprimir esta hoja')}</button>
    </div></details>'''
