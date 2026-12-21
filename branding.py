import base64, html, json, os, re
from pathlib import Path

assets = {
    '/favicon.svg': (Path('favicon.svg').read_bytes(), 'image/svg+xml'),
    '/favicon.ico': (base64.b64decode(Path('favicon.ico.b64').read_bytes()), 'image/x-icon'),
    '/apple-touch-icon.png': (base64.b64decode(Path('icon.png.b64').read_bytes()), 'image/png'),
    '/og.jpg': (base64.b64decode(Path('card.jpg.b64').read_bytes()), 'image/jpeg'),
}

def metadata(page, d, host):
    origin = os.getenv('SITE_URL','').strip().rstrip('/')
    if not origin:
        if not re.fullmatch(r'[a-zA-Z0-9.-]+(:[0-9]{1,5})?', host):
            raise ValueError('Invalid host')
        origin = ('http://' if host.split(':')[0] in ('localhost','127.0.0.1') else 'https://') + host
    url = origin + '/'
    image = d.get('Imagem social','').strip()
    custom = image.startswith('https://')
    if not custom:
        image = url + 'og.jpg'
    esc = html.escape
    title = esc(d['Título'])
    desc = esc(d['Descrição'])
    alt = esc(d.get('Texto alternativo social') or 'Lorena Modas — Moda feminina em Santana do Livramento, RS')
    schema = {'@context':'https://schema.org','@type':'ClothingStore','name':'Lorena Modas',
              'url':url,'image':image,'description':d['Descrição'],'sameAs':[d['Instagram']]}
    structured = json.dumps(schema,ensure_ascii=False).replace('<',r'\u003c')
    dimensions = '' if custom else '''<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">'''
    tags = f'''<link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">
<link rel="icon" type="image/svg+xml" href="/favicon.svg" sizes="any">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="canonical" href="{esc(url)}">
<meta name="theme-color" content="#140e10">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="Lorena Modas">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{esc(url)}">
<meta property="og:image" content="{esc(image)}">
<meta property="og:image:alt" content="{alt}">
{dimensions}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{esc(image)}">
<meta name="twitter:image:alt" content="{alt}">
<script type="application/ld+json">{structured}</script>'''
    return page.replace('<link rel="icon" href="data:,">','',1).replace('</head>',tags+'\n</head>',1)
