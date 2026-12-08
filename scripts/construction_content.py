"""Connect construction guides to the existing builder inquiry journey."""
import json
import re
from html import escape
from pathlib import Path
from inquiry_journeys import ARTICLE_GUIDES, BUILDER_CASH_GUIDE, RESERVE_GUIDE, TOOL_GUIDES

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / 'docs/construction-growth/posts.json').read_text())
POSTS = DATA['posts']
SOURCES = DATA['sources']
EXISTING_ARTICLES = {
    'atlanta-teardown-rebuild-construction-financing',
    'subdivision-loan-lot-release-prices',
    '100-ltc-construction-loans-builder-cash-needed',
    'construction-loan-property-already-owned-mortgage-payoff',
    'construction-loan-interest-reserve-vs-contingency',
    'brookhaven-ga-100-ltc-ground-up-construction',
}
ENTRY_PAGES = {
    '/commercial', '/resources/commercial', '/blog', '/commercial/construction-loans',
    '/commercial/land-development-loans', '/commercial/spec-home-construction-loans',
    '/commercial/construction-financing-for-architects',
    '/commercial/development-financing-for-architects',
}


def clean(text):
    return re.sub(r'<!-- CONSTRUCTION-CONTENT:START -->.*?<!-- CONSTRUCTION-CONTENT:END -->', '', text, flags=re.S).replace(
        '<link rel="stylesheet" href="/construction-guides.css?v=1"/>', '').replace(
        '<link rel="stylesheet" href="/construction-guides.css?v=2"/>', '')


def transform(text, path):
    text = clean(text)
    es = path.startswith('/es/')
    prefix = '/es' if es else ''
    local = path[3:] if es else path
    article = next((p for p in POSTS if local == '/blog/' + p['slug']), None)
    old_article = local in {'/blog/' + slug for slug in EXISTING_ARTICLES}
    if not (article or old_article or local in ENTRY_PAGES):
        return text
    links = [(prefix + '/commercial/construction-loans', 'Financiamiento de obra nueva' if es else 'Ground-up construction financing')]
    links.append((prefix + '/construction-loan-calculator', 'Calculadora: terreno, LTC y capital faltante' if es else 'Construction calculator: land equity, LTC and funding gap'))
    links += [(prefix + '/blog/' + p['slug'], p['esTitle'] if es else p['title']) for p in POSTS if local != '/blog/' + p['slug']]
    if local in ['/commercial/construction-loans', '/blog/financing-multiple-spec-homes-builder-exposure', '/blog/spec-home-construction-loans-without-presales']:
        links.insert(0, (prefix + '/commercial/spec-home-construction-loans', 'Financiar varias viviendas sin preventa' if es else 'Financing for multiple spec homes'))
    if local in ['/blog/subdivision-loan-lot-release-prices','/blog/lot-release-first-construction-draw','/blog/bulk-lot-sale-release-price-cash-flow','/commercial/construction-loans']:
        links.insert(0, (prefix + '/commercial/land-development-loans', 'Financiar una urbanización' if es else 'Subdivision and horizontal development loans'))
    links = [(url, label) for url, label in links if url != path]
    heading = 'Planifique su próxima obra' if es else 'Plan your next ground-up build'
    intro = 'Revise terreno, desembolsos, varias obras y la salida de alquiler antes de comprometer capital.' if es else 'Work through land, draws, multiple starts and the rental exit before committing capital.'
    section = '<!-- CONSTRUCTION-CONTENT:START --><section class="wrap search-topics"><h2>' + heading + '</h2><p>' + intro + '</p><ul class="search-program-links">'
    section += ''.join('<li><a href="' + route + '">' + escape(label) + '</a></li>' for route, label in links)
    section += '</ul></section><!-- CONSTRUCTION-CONTENT:END -->'
    text = text.replace('</main>', section + '</main>')
    if article or old_article:
        # Offer a next step after the opening explanation, without interrupting
        # the answer or making readers finish the entire guide first.
        prompt = '¿Está planificando una obra?' if es else 'Planning a build?'
        copy = ('Comparta ubicación y objetivo. Empiece con su nombre y correo; los detalles del proyecto son opcionales.' if es else
                'Tell us where you are building and what you need to finance. Start with your name and email; project details are optional.')
        label = 'Hablemos de mi proyecto' if es else 'Discuss my project'
        destination = prefix + '/commercial/construction-loans#quick-inquiry'
        if local in TOOL_GUIDES:
            destination = '#quick-inquiry'
        if local == RESERVE_GUIDE:
            prompt = '¿Alcanzará la reserva si se retrasa la venta?' if es else 'Would your reserve cover a later sale?'
            copy = ('Podemos revisar cuánto afectaría el retraso a la reserva de intereses de su obra.' if es else
                    'We can walk through what a delay would mean for your interest reserve and remaining cash.')
            label = 'Consultar sobre mi reserva' if es else 'Ask about my construction budget'
            destination = '#quick-inquiry'
        elif local.endswith('/construction-loan-property-already-owned-mortgage-payoff'):
            label = 'Revisar mi terreno y el saldo por liquidar' if es else 'Review my land equity and payoff'
        elif local == BUILDER_CASH_GUIDE:
            destination = '#quick-inquiry'
            prompt = '¿Ya tiene un presupuesto de obra?' if es else 'Do you have a build budget?'
            copy = ('Podemos revisar los costos del terreno y de la obra para estimar cuánto efectivo necesitaría aportar.' if es else
                    'Share your land and construction costs for a review of what you may need to contribute.')
            label = 'Revisar el efectivo que requiere mi obra' if es else 'Review the cash needed for my build'
        early = '<!-- CONSTRUCTION-CONTENT:START --><aside class="construction-inline-inquiry"><p><strong>' + prompt + '</strong> ' + copy + '</p><a class="btn-primary" data-sh-inquiry-cta="construction-article" href="' + destination + '">' + label + '</a></aside><!-- CONSTRUCTION-CONTENT:END -->'
        def early_cta(m):
            return re.sub(r'<h2\b', lambda _: early + '<h2', m[0], count=1)
        if local not in TOOL_GUIDES:
            text = re.sub(r'<article\b[^>]*class="blog-article"[^>]*>.*?</article>', early_cta, text, flags=re.S)
        text = text.replace('</head>', '<link rel="stylesheet" href="/construction-guides.css?v=2"/></head>')
        if local == BUILDER_CASH_GUIDE:
            text = text.replace('Share your project for follow-up by text.', 'Choose an email or text reply.').replace(
                'Comparta su proyecto para recibir seguimiento por mensaje de texto.', 'Elija una respuesta por correo o mensaje de texto.')
        cta = 'Revisar mi proyecto de construcción' if es else 'Discuss my construction project'
        title = 'Hablemos de su próxima obra' if es else 'Let’s look at your next build'
        desc = ('Stonehaven actúa como su intermediario hipotecario. Comparta ubicación, presupuesto, terreno, monto solicitado y plazo. Empiece con una consulta breve, sin documentos privados.' if es else
                'Stonehaven acts as your mortgage broker. Share the location, budget, land position, requested financing and timing. Start with a short inquiry, without private documents.')
        def replace_cta(m):
            block = re.sub(r'<h2>.*?</h2>', '<h2>' + title + '</h2>', m[0], count=1, flags=re.S)
            block = re.sub(r'<p class="sub">.*?</p>', '<p class="sub">' + desc + '</p>', block, count=1, flags=re.S)
            if local in ARTICLE_GUIDES:
                block = block.replace('<a class="btn-primary" href="', '<a class="btn-primary" data-sh-inquiry-cta="article-footer" href="')
            return re.sub(r'(<a class="btn-primary"(?: data-sh-inquiry-cta="article-footer")? href=")[^"]+(">).*?(</a>)',
                          lambda a: a[1] + destination + a[2] + cta + a[3],
                          block, count=1, flags=re.S)
        text = re.sub(r'<section class="lead">.*?</section>', replace_cta, text, flags=re.S)
    if article:
        def enrich(m):
            data = json.loads(m[1])
            if data.get('@type') == 'BlogPosting':
                data['citation'] = [SOURCES[k] for k in article['source_keys']]
                data['about'] = {'@type': 'Thing', 'name': 'Ground-up construction financing',
                                 'url': 'https://stonehavencre.com' + prefix + '/commercial/construction-loans'}
            return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>'
        text = re.sub(r'<script type="application/ld\+json">(.*?)</script>', enrich, text, flags=re.S)
    return text
