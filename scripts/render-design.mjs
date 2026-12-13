import {financePresentation} from './finance-presentation.mjs';
// Apply the shared visual design to the finished public document. Page generators
// continue to own financing copy, inquiry forms, campaign attribution and scripts.
import {renderHeader} from './design-header.mjs';

const photographs = new Map([
  ['commercial/construction-loans', 'timber-frame'],
  ['commercial/hud-221d4-construction-loans', 'timber-frame'],
  ['commercial', 'courtyard'],
  ['commercial/multifamily', 'courtyard'],
  ['commercial/multifamily-acquisition', 'courtyard'],
  ['commercial/hud-financing', 'courtyard'],
  ['residential', 'residence'],
  ['residential/jumbo-loans', 'residence'],
]);

const symbols = [
  // Roof frame and construction crane.
  'M3 45H61 M6 39V25L22 13 38 25V45 M6 25H38 M22 13V45 M12 45V31H32V45 M15 25L22 13 29 25 M45 45V4H50V45 M29 13V9H60V13Z M29 9L45 4 M50 4L60 9 M34 13V18 M45 15L50 20 45 25 50 30 45 35 50 40',
  // Office buildings.
  'M3 45H61 M10 45V18L29 10V45 M29 10L43 15V45 M43 24L55 28V45 M17 20V40 M23 17V40 M35 18V40 M39 20V40 M48 30V40 M13 14V9L26 4V11',
  // A detached home.
  'M2 45H62 M6 25L23 8 40 25 M10 21V45 M36 21V45 M23 8H43L58 25H40 M53 25V45 M18 45V29H28V45 M20 19H26V24H20Z M42 30H48V38H42Z M43 8V4H48V13'
];
function projectSymbols(html) {
  let i = 0;
  return html.replace(/(<div class="design-choices-grid">)([\s\S]*?)(<\/article><\/div>)/,
    (_,start,cards,end)=>start+cards.replace(/<article>/g,()=>'<article><svg aria-hidden="true" class="project-symbol" viewBox="0 0 64 49" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"><path d="'+symbols[i++]+'"/></svg>')+end);
}

export function renderDesign(html, file) {
  if (!html.includes('</head>') || html.includes('data-stonehaven-design')) return html;
  const route = file.replaceAll('\\', '/').replace(/^es\//, '').replace(/\.html$/, '');
  const secure = route === 'heloc-application';
  const layout = secure ? 'private' : route === 'index' ? 'home' :
    route.startsWith('blog/') ? 'article' : 'interior';
  html = renderHeader(html, file).replace(/<body\b/, '<body data-stonehaven-design="' + layout + '"');
  // Keep the application within its script-integrity, same-origin CSS and
  // no-font/no-analytics policy. Public pages use local fonts.
  html = html.replace(/<link\b[^>]*>/gi, tag =>
    /rel="preload"/.test(tag) && /as="font"/.test(tag) && /\/assets\/fonts\/(inter|cormorant)-/.test(tag) ? '' : tag);
  const font = secure ? '' : '<link rel="preload" as="font" type="font/woff2" href="/assets/design/dm-sans.woff2" crossorigin>\n';
  const theme = secure ? 'application' : 'theme';
  const styles = `<link rel="stylesheet" href="/assets/design/${theme}.css">\n<link rel="stylesheet" href="/assets/design/header.css">\n`;
  html = html.replace('</head>', font + styles + '</head>');
  if (layout === 'home') html = projectSymbols(html);
  const photo = photographs.get(route);
  if (photo) {
    html = html.replace(/(<section class="page-hero(?: cre-hero)?")([^>]*>)([\s\S]*?)<\/section>/, (_, start, end, contents) =>
      start + ' data-design-split' + end + '<div class="design-split-copy">' + contents +
      '</div><img class="design-split-photo" src="/assets/design/' + photo + '.webp" srcset="/assets/design/' + photo + '-480.webp 480w, /assets/design/' + photo + '-800.webp 800w, /assets/design/' + photo + '.webp 1040w" sizes="(max-width:840px) 100vw, 48vw" width="1040" height="693" alt="" fetchpriority="high"></section>');
  }
  if (!secure && !/name="robots"[^>]+noindex/i.test(html) && !/(?:family|parents|adult-child|disabilit)/.test(route)) {
    html = financePresentation(html,route,file.startsWith('es/'));
  }
  return html;
}
