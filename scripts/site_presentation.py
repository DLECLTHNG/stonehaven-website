"""Maintain visible reading navigation without changing financing disclosures."""
from html import escape, unescape
import re
import unicodedata


# A closed native select has one line. Keep submission values intact, including
# options that use their text as the value, by shortening only the display label.
SELECT_LABELS = {
    'Ground-up / spec construction': 'New build / spec home',
    'Permitted / ready for site work': 'Permitted for site work',
    'Terminado o en arrendamiento': 'Terminado o en alquiler',
    'SBA 504 - buy or build your building': 'SBA 504: buy or build',
    'SBA 7(a) - building, business, or both': 'SBA 7(a): property/business',
    'Vencimiento próximo de un préstamo puente': 'Préstamo puente por vencer',
    'Refinanciamiento de tasa y plazo': 'Refinanciar tasa y plazo',
    'Otro financiamiento de inversión': 'Otro crédito de inversión',
    'Liberar capital para el próximo negocio': 'Capital para otra inversión',
    'Profesional de diseño y construcción': 'Diseño y construcción',
    'Desarrollador/a o propietario/a': 'Desarrollador o propietario',
    'Commercial renovation / adaptive reuse': 'Commercial rehab or reuse',
    'Obra nueva o construcción para venta': 'Obra nueva o para venta',
    'Renovación comercial o cambio de uso': 'Reforma o cambio de uso',
    'Signed lot purchase / takedown agreements': 'Signed lot contracts',
    'Builder discussions underway': 'In talks with builders',
    'Acuerdos de compra de lotes firmados': 'Contratos de lotes firmados',
    'En conversaciones con constructores': 'En diálogo con constructores',
    'Aún sin contratos con constructores': 'Sin contratos aún',
    'Autorizado, permisos pendientes': 'Aprobado, faltan permisos',
    'Horizontal / subdivision development': 'Site work or subdivision',
    'Land development plus home construction': 'Site work and homebuilding',
    'Land acquisition and development': 'Land purchase and site work',
    'Finished-lot acquisition / inventory': 'Finished lots or inventory',
    'Other business-purpose project': 'Other business project',
    'Compra, remodelación y reventa': 'Compra, reforma y reventa',
    'Compra o inventario de lotes terminados': 'Lotes listos para construir',
    'Desarrollo de terrenos y construcción de viviendas': 'Urbanización y viviendas',
    'Adquisición y desarrollo de terrenos': 'Compra y urbanización',
    'Otro proyecto con fines comerciales': 'Otro proyecto comercial',
    'ChatGPT or another AI assistant': 'ChatGPT or other AI',
    'ChatGPT u otro asistente de IA': 'ChatGPT u otra IA',
    'Comparar FHA vs convencional': 'FHA vs. convencional',
    'VA refinance (IRRRL / cash-out)': 'VA refi (IRRRL / cash-out)',
    'SBA - owner-occupied / business': 'SBA business financing',
    'SBA - ocupado por el propietario / negocio': 'SBA para empresas',
    'DSCR - propiedad de alquiler': 'DSCR para alquiler',
    'Residencial - préstamo de vivienda': 'Hipoteca residencial',
    'Financiamiento para mi proyecto': 'Financiar mi proyecto',
    'Primera propiedad de inversión': 'Mi primera inversión',
    'Refinanciamiento con retiro de efectivo': 'Refinanciar y retirar efectivo',
    'Refinanciamiento VA (IRRRL / retiro de efectivo)': 'VA: IRRRL o retiro de efectivo',
}


def fit_select_label(match):
    attrs, text = match.groups()
    label = SELECT_LABELS.get(text)
    if not label or re.search(r'\blabel\s*=', attrs, re.I):
        return match[0]
    return f'<option{attrs} label="{escape(label, quote=True)}">{text}</option>'


def preserve_native_lead_validation(text):
    # Keep required fields active before funnel.js loads or when it is blocked.
    # Only the shared handler may opt into custom errors, after it is attached.
    def form(match):
        tag = match[0]
        if not re.search(r'\bdata-sh-form=', tag):
            return tag
        return re.sub(r'\snovalidate(?:\s*=\s*(?:"[^"]*"|\x27[^\x27]*\x27|[^\s>]+))?(?=\s|>)',
                      ' data-sh-custom-validation="1"', tag, flags=re.I)
    return re.sub(r'<form\b[^>]*>', form, text, flags=re.I)


def normalize_presentation(text, path):
    text = preserve_native_lead_validation(text)
    text = re.sub(r'<option\b([^>]*)>([^<]*)</option>', fit_select_label, text, flags=re.I)
    es = path.startswith('/es/')
    # A hidden mobile line break still needs a word boundary.
    text = re.sub(r'<h1\b[^>]*>.*?</h1>', lambda m: re.sub(r'(?<=\S)(<br\s*/?>)', r' \1', m[0]), text, flags=re.S)
    text = re.sub(r'(src="(?:/|\.\./)js/funnel\.js\?v=)\d+', r'\g<1>16', text)
    # Older translated templates appended the shared scripts a second time.
    # Keep the first execution and its position. Never deduplicate unrelated
    # scripts or add marketing to a page that did not already have it.
    seen = set()
    def shared_script(match):
        src = re.search(r'\bsrc="([^"]+)"', match[0])
        if not src:
            return match[0]
        key = re.sub(r'^(?:\.\./)+', '', src[1].split('?')[0]).lstrip('/')
        if key not in {'js/site-config.js', 'js/funnel.js', 'js/home-vendors.js'}:
            return match[0]
        if key in seen:
            return ''
        seen.add(key)
        return match[0]
    text = re.sub(r'<script\b[^>]*src="[^"]+"[^>]*>\s*</script>', shared_script, text)
    text = re.sub(r'(<a\b[^>]*href="/(?:es/)?blog"[^>]*>)(?:Closings|Cierres)(</a>)',
                  lambda m: m[1] + ('Guías y artículos' if es else 'Guides and articles') + m[2], text)
    if '/blog/' not in path and path not in ['/blog', '/es/blog']:
        return text
    # Link the existing organization byline without inventing a named reviewer
    # or changing publication dates. Preserve the paused Family article scope.
    if '/blog/' in path and 'funnel.js' in text and not any(word in path for word in ('family', 'parents', 'parent-', 'adult-child', 'disabled-child', 'disability', 'co-sign')):
        text = re.sub(r'(<p style="font-size:13px;[^>]*>)Stonehaven Lending( · )',
                      r'\1<a href="/management">Stonehaven Lending</a>\2', text)
        # Older FAQs put the question in bold inside the answer paragraph.
        # Make that visible hierarchy navigable without generating FAQ claims.
        def questions(match):
            return re.sub(r'<p([^>]*)><strong>([^<]+\?)</strong>\s*(?:<br\s*/?>)?\s*',
                          lambda q: '<h3 style="margin-top:24px;font-size:18px;">' + q[2] + '</h3><p' + q[1] + '>', match[0])
        text = re.sub(r'<article\b[^>]*class="blog-article"[^>]*>.*?</article>', questions, text, flags=re.S)
    text = text.replace('A 15-minute call is enough to tell you what structure fits - honestly, and before you go looking elsewhere.',
                        'Share your financing question for follow-up by text. An initial review is not approval.')
    text = text.replace('Una llamada de 15 minutos basta para decirle qué estructura encaja, con honestidad y antes de que busque en otro lado.',
                        'Comparta su pregunta de financiamiento para recibir seguimiento por mensaje de texto. La revisión inicial no constituye aprobación.')

    # Older educational posts inherited the closed-deal call-booking invitation.
    # Keep each disclosure verbatim and send readers to the relevant review form.
    def cta(match):
        block = match[0]
        if not re.search(r'<h2>(?:Have a Similar Deal\?|¿Tiene [^<]*similar\?|Share your financing scenario|Review your rental property financing|Revise su propiedad de alquiler|Comparta su escenario de financiamiento)</h2>', block, re.I):
            return block
        heading = re.search(r'<h1\b[^>]*>(.*?)</h1>', text, re.S)
        dscr = bool(heading and re.search(r'\bDSCR\b', heading[1], re.I))
        prefix = '/es' if es else ''
        destination = prefix + ('/dscr-review' if dscr else '/contact')
        title = ('Revise su propiedad de alquiler' if dscr else 'Comparta su escenario de financiamiento') if es else ('Review your rental property financing' if dscr else 'Share your financing scenario')
        intro = ('Comparta la propiedad, el financiamiento solicitado y su plan. Le daremos seguimiento por mensaje de texto.' if es else 'Share the property, requested financing and your plan. We follow up by text.')
        button = 'Solicitar una revisión' if es else 'Request a review by text'
        disclosure = re.search(r'<span class="eyebrow">(.*?)</span>', block, re.S)
        if disclosure:
            return '<section class="lead"><div class="wrap"><div class="lead-card"><h2>' + title + '</h2><p class="sub">' + intro + '</p><p><a class="btn-primary" href="' + destination + '">' + button + '</a></p><p class="fine">' + disclosure[1] + '</p></div></div></section>'
        block = re.sub(r'<h2>.*?</h2>', '<h2>' + title + '</h2>', block, count=1, flags=re.S)
        block = re.sub(r'<p class="sub">.*?</p>', '<p class="sub">' + intro + '</p>', block, count=1, flags=re.S)
        block = re.sub(r'(<a class="btn-primary" href=")[^"]+(">)[^<]+</a>', lambda m: m[1] + destination + m[2] + button + '</a>', block, count=1)
        return block
    text = re.sub(r'<section class="lead">.*?</section>', cta, text, flags=re.S)

    def article(match):
        body = re.sub(r'<!-- ARTICLE-TOC:START -->.*?<!-- ARTICLE-TOC:END -->\n?', '', match[0], flags=re.S)
        headings = list(re.finditer(r'<h2\b([^>]*)>(.*?)</h2>', body, re.S))
        if len(headings) < 4:
            return body
        used = set(re.findall(r'\bid="([^"]+)"', body))
        entries = []
        def anchor(h):
            label = ' '.join(unescape(re.sub(r'<[^>]*>', '', h[2])).split())
            existing = re.search(r'\bid="([^"]+)"', h[1])
            if existing:
                ident = existing[1]
                out = h[0]
            else:
                slug = unicodedata.normalize('NFKD', label).encode('ascii', 'ignore').decode().lower()
                base = 'article-' + re.sub(r'[^a-z0-9]+', '-', slug).strip('-')[:80]
                ident, count = base, 2
                while ident in used:
                    ident = base + '-' + str(count); count += 1
                used.add(ident)
                out = '<h2' + h[1] + ' id="' + ident + '">' + h[2] + '</h2>'
            entries.append((ident, label))
            return out
        body = re.sub(r'<h2\b([^>]*)>(.*?)</h2>', anchor, body, flags=re.S)
        label = 'En esta guía' if es else 'In this guide'
        toc = '<!-- ARTICLE-TOC:START --><nav class="article-toc" aria-label="' + label + '"><details><summary>' + label + '</summary><ol>'
        toc += ''.join('<li><a href="#' + escape(ident, quote=True) + '">' + escape(label) + '</a></li>' for ident, label in entries)
        toc += '</ol></details></nav><!-- ARTICLE-TOC:END -->\n'
        return re.sub(r'(<article\b[^>]*>)\s*', lambda m: m[1] + '\n' + toc, body, count=1)
    return re.sub(r'<article\b[^>]*class="blog-article"[^>]*>.*?</article>', article, text, flags=re.S)
