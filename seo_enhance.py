"""Add public-search metadata without changing visible editorial content."""
from pathlib import Path
import re,json,html,urllib.parse,xml.etree.ElementTree as ET

def plain(value):
    value=re.sub(r'<(script|style)\b.*?</\1>','',value,flags=re.I|re.S)
    return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]*>',' ',value))).strip()

def enhance(root,base):
    root=Path(root);base=base.rstrip('/')+'/'
    # base must be the genuinely deployed origin/path, never an unpurchased name.
    assert urllib.parse.urlsplit(base).scheme=='https'
    canonical_pages={}
    for p in sorted(root.glob('*.html')):
        s=p.read_text(encoding='utf-8-sig')
        if '</head>' not in s:continue
        m=re.search(r'<title>(.*?)</title>',s,re.S|re.I)
        title=plain(m.group(1)) if m else '三维商业观察'
        existing=re.search(r'<link\b[^>]*rel=["\']canonical["\'][^>]*href=["\']([^"\']+)',s,re.I)
        url=base if p.name=='index.html' else base+p.name
        if p.name in ['business.html','tech.html'] and existing:
            target=urllib.parse.urlsplit(html.unescape(existing.group(1))).path.rsplit('/',1)[-1]
            if re.fullmatch(r'(?:tech-)?20\d\d-\d\d-\d\d\.html',target):url=base+target
        desc_match=re.search(r'<meta\b[^>]*name=["\']description["\'][^>]*content=["\']([^"\']*)',s,re.I)
        desc=html.unescape(desc_match.group(1)) if desc_match else ''
        if not desc:
            summary=re.search(r'<section\b[^>]*class=["\'](?:tldr|summary)["\'][^>]*>(.*?)</section>',s,re.S|re.I)
            if summary:desc=' '.join(plain(x) for x in re.findall(r'<li[^>]*>(.*?)</li>',summary.group(1),re.S))[:165]
            if not desc:
                paras=[plain(x) for x in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S|re.I)]
                desc=next((x[:165] for x in paras if len(x)>35),'三维扫描、三维打印与AI研究的公开资料、产品变化和用户反馈。')
        s=re.sub(r'<link\b[^>]*rel=["\']canonical["\'][^>]*>','',s,flags=re.I)
        s=re.sub(r'<meta\b[^>]*(?:name=["\'](?:description|robots|twitter:[^"\']+)["\']|property=["\']og:[^"\']+["\'])[^>]*>','',s,flags=re.I)
        s=re.sub(r'<script\b[^>]*id=["\']seo-schema["\'][^>]*>.*?</script>','',s,flags=re.I|re.S)
        is_date=re.fullmatch(r'(?:tech-)?(20\d\d-\d\d-\d\d)\.html',p.name)
        schema={'@context':'https://schema.org','@type':'Article' if is_date else 'CollectionPage','headline':title,'description':desc,'url':url,'inLanguage':'zh-CN','publisher':{'@type':'Organization','name':'三维商业观察','url':base}}
        if is_date:schema['datePublished']=is_date.group(1)
        e=lambda x:html.escape(x,quote=True)
        metadata=f'<link rel="canonical" href="{e(url)}"><meta name="description" content="{e(desc)}"><meta name="robots" content="'+('noindex,follow' if p.name=='search.html' else 'index,follow,max-image-preview:large')+'">'
        for key,val in [('og:title',title),('og:description',desc),('og:type','article' if is_date else 'website'),('og:url',url),('og:site_name','三维商业观察'),('og:locale','zh_CN')]:metadata+=f'<meta property="{key}" content="{e(val)}">'
        metadata+='<meta name="twitter:card" content="summary"><script id="seo-schema" type="application/ld+json">'+json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')+'</script>'
        s=s.replace('</head>',metadata+'</head>',1)
        p.write_text(s,encoding='utf-8')
        if p.name not in ['search.html','business.html','tech.html']:canonical_pages[url]=p
    ns='http://www.sitemaps.org/schemas/sitemap/0.9';ET.register_namespace('',ns)
    tree=ET.Element('{'+ns+'}urlset')
    for url in sorted(canonical_pages):ET.SubElement(ET.SubElement(tree,'{'+ns+'}url'),'{'+ns+'}loc').text=url
    ET.ElementTree(tree).write(root/'sitemap.xml',encoding='utf-8',xml_declaration=True)
    # A robots file only governs crawlers when served at the domain root.
    if urllib.parse.urlsplit(base).path=='/':
        (root/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+base+'sitemap.xml\n',encoding='utf-8')
    return len(canonical_pages)
