"""Build the public portal from dated commercial and technical HTML editions."""
from pathlib import Path
import re,json,html,datetime,hashlib,xml.etree.ElementTree as ET
from urllib.parse import quote as urllib_quote

ROOT=Path(__file__).parent
BASE='https://flow-specter.github.io/3d-business-daily/'
def clean(s):
    s=re.sub(r'<(script|style)\b.*?</\1>','',s,flags=re.S|re.I)
    return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',s))).strip()
def esc(s):return html.escape(str(s),quote=True)
def get(pattern,s,default=''):
    m=re.search(pattern,s,re.S|re.I)
    return m.group(1) if m else default

NAV=[('index.html','首页'),('business.html','行业日报'),('basics.html','基础知识'),('scanning.html','三维扫描'),('printing.html','三维打印'),('papers.html','论文前沿'),('interviews.html','人物访谈'),('companies.html','公司索引')]
CSS='''
:root{--paper:#faf8f3;--ink:#302e2b;--muted:#776f65;--line:#ded7cb;--accent:#a34e36;--wash:#f0ebe2;--green:#546a55}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.8 system-ui,-apple-system,"Segoe UI","Microsoft YaHei",sans-serif}a{color:inherit;text-underline-offset:4px}a:hover{color:var(--accent)}a:focus-visible,input:focus-visible,button:focus-visible,select:focus-visible{outline:2px solid var(--accent);outline-offset:4px}.skip{position:absolute;left:-9999px}.skip:focus{left:15px;top:5px;background:white}.mast{max-width:1180px;margin:auto;padding:25px 28px 0}.mast-top{display:flex;align-items:baseline;justify-content:space-between;gap:20px}.wordmark{font:600 22px/1.4 Georgia,"Songti SC",serif;text-decoration:none}.wordmark small{font:10px monospace;letter-spacing:2px;color:var(--muted);display:block;margin-top:5px}.date,.eyebrow,.label{font:11px/1.6 ui-monospace,Consolas,monospace;letter-spacing:.5px;color:var(--muted)}.eyebrow,.label{color:var(--accent)}.site-nav{display:flex;gap:25px;margin-top:22px;padding:12px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line);overflow:auto;white-space:nowrap}.site-nav a{font-size:13px;text-decoration:none}.site-nav a[aria-current]{color:var(--accent);font-weight:650}.site-nav .search-link{margin-left:auto}main{max-width:1180px;margin:auto;padding:35px 28px 65px}h1,h2,h3{line-height:1.4}h1{font:500 clamp(29px,4vw,44px)/1.35 Georgia,"Songti SC",serif;margin:10px 0 13px}h2{font-size:23px;font-weight:550;margin:0}h3{font-size:19px;font-weight:550;margin:7px 0 12px}p{margin:9px 0}.lede{color:var(--muted);max-width:680px;font-size:15px}.hero{display:grid;grid-template-columns:1.45fr 1fr;gap:55px;padding:12px 0 35px}.hero aside{border-left:1px solid var(--line);padding-left:28px}.hero aside strong{display:block;font-size:16px;margin:8px 0}.hero aside p{font-size:13px;color:var(--muted)}.quick{display:flex;gap:15px;flex-wrap:wrap;margin-top:20px}.button{display:inline-block;border:1px solid var(--line);padding:8px 15px;text-decoration:none;border-radius:4px;font-size:13px;background:transparent;color:var(--ink);cursor:pointer}.button.primary{background:var(--ink);color:var(--paper);border-color:var(--ink)}.section-head{display:flex;justify-content:space-between;gap:15px;align-items:baseline;border-top:1px solid var(--line);padding-top:23px;margin:12px 0 23px}.section-head a{font-size:12px;color:var(--muted)}.twins{display:grid;grid-template-columns:1fr 1fr;gap:35px;margin-bottom:45px}.feature{min-width:0}.feature .visual{height:230px;width:100%;object-fit:contain;background:var(--wash);border-radius:4px;display:block}.feature ul{padding-left:18px;font-size:14px}.feature .meta{margin:13px 0 5px}.meta,.source,.footer,.note{font-size:12px;color:var(--muted)}.feature h2 a,.entry h3 a{text-decoration:none}.read{color:var(--accent);font-size:13px}.digest-visual{height:230px;background:var(--wash);padding:25px;display:flex;flex-direction:column;justify-content:center;border-radius:4px}.digest-visual .big{font:500 28px/1.5 Georgia,"Songti SC",serif;margin-top:13px}.digest-visual .rule{margin-top:18px;height:4px;background:var(--line);max-width:75%}.digest-visual .rule:nth-child(3){max-width:54%;background:#b17a63}.digest-visual .rule:nth-child(4){max-width:88%;background:#72816f}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 28px}.entry{border-bottom:1px solid var(--line);padding:19px 0;min-width:0}.entry p{font-size:14px;color:var(--muted)}.entry .date{margin-bottom:8px}.entry h3{font-size:17px}.entry .tags{font-size:11px;color:var(--accent);margin-top:14px}.topics{display:flex;gap:9px;flex-wrap:wrap;margin:17px 0 25px}.topics a{border:1px solid var(--line);border-radius:25px;padding:5px 13px;font-size:12px;text-decoration:none}.tools{display:flex;gap:12px;margin:24px 0 10px}.tools input{flex:1;min-width:0}.tools input,.tools select{border:1px solid var(--line);background:#fffdf9;border-radius:4px;padding:12px;font:inherit;font-size:14px;color:var(--ink)}.results-count{font-size:12px;color:var(--muted)}.company-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:0 28px}.company{padding:20px 0;border-bottom:1px solid var(--line)}.company a{text-decoration:none}.company small{display:block;color:var(--muted)}.reading{max-width:780px}.reading h2{font-size:22px;margin-top:25px}.reading ul{padding-left:20px}.reading section{border-bottom:1px solid var(--line);padding:20px 0}.video{width:100%;aspect-ratio:16/9;border:0;background:var(--wash)}.footer{max-width:1124px;margin:auto;border-top:1px solid var(--line);padding:24px 0 35px;display:flex;justify-content:space-between;gap:22px}.footer a{margin-right:15px}.archive-list{list-style:none;padding:0}.archive-list li{border-bottom:1px solid var(--line);padding:14px 0}.archive-list time{font:12px monospace;color:var(--accent);margin-right:22px}[hidden]{display:none!important}@media(max-width:760px){.mast{padding:19px 18px 0}main{padding:25px 18px 45px}.date{font-size:10px}.mast-top{align-items:center}.wordmark{font-size:20px}.site-nav{gap:21px;margin-top:18px}.hero{grid-template-columns:1fr;gap:20px;padding-bottom:25px}.hero aside{border-left:0;padding:15px 0 0;border-top:1px solid var(--line)}.twins{grid-template-columns:1fr;gap:30px}.grid{grid-template-columns:1fr}.company-grid{grid-template-columns:1fr 1fr;gap:0 18px}.footer{margin:0 18px;flex-direction:column}.tools{flex-wrap:wrap}.tools select{width:100%}.feature .visual,.digest-visual{height:200px}h1{font-size:31px}.site-nav .search-link{margin-left:0}}@media print{.site-nav,.tools,.quick,.footer,.skip{display:none}main{padding:0}.hero{display:block}body{background:white}.entry{break-inside:avoid}}
'''
CSS += ".paper-figure{margin:0 0 14px}.paper-image-link{display:flex;align-items:center;justify-content:center;background:#f0ebe2;border:1px solid #ded7cb;border-radius:4px;aspect-ratio:16/10;overflow:hidden;text-decoration:none}.paper-image-link img{display:block;width:100%;height:100%;object-fit:contain;background:#fff}.paper-image-link img[hidden]{display:none}.paper-figure figcaption{font-size:11px;color:var(--muted);margin-top:5px}.paper-image-fallback{padding:18px;font-size:12px;color:var(--muted)}"

CSS += ".learning-start{padding:22px;background:var(--wash);border-radius:5px;margin:25px 0 35px}.learning-start h2{margin:6px 0}.learning-start p{font-size:14px;color:var(--muted)}.lesson-figure{margin:24px 0}.lesson-flow{display:flex;flex-wrap:wrap;gap:10px;align-items:stretch}.lesson-flow>div{flex:1 1 140px;padding:16px;border:1px solid var(--line);background:var(--wash);border-radius:4px;font-size:14px;text-align:center}.lesson-key{border-left:3px solid var(--accent);padding:14px 18px!important;background:var(--wash);margin:24px 0}.reading section{scroll-margin-top:20px}"


CSS += """
body{font-size:16px;line-height:1.85}h1,h2,h3{text-wrap:balance}p{overflow-wrap:anywhere}img{max-width:100%}.mast{padding-top:24px}.site-nav{overflow:visible;gap:30px;align-items:center}.site-nav a,.nav-more summary{padding:8px 0;min-height:44px;display:inline-flex;align-items:center}.nav-more{position:relative;margin-left:auto;font-size:13px}.nav-more summary{cursor:pointer;color:var(--muted)}.nav-more>div{position:absolute;right:0;top:100%;z-index:5;width:190px;padding:10px 20px;background:var(--paper);border:1px solid var(--line);box-shadow:0 8px 20px #302e2b12}.nav-more>div a{display:block;padding:8px 0}.news-lead{display:grid;grid-template-columns:1.4fr 1fr;gap:48px;padding:4px 0 34px}.news-lead h1{font:550 clamp(27px,3.4vw,39px)/1.5 system-ui,'Microsoft YaHei',sans-serif;max-width:760px}.issue-date{color:var(--accent);font-size:13px;font-variant-numeric:tabular-nums}.lead-lines{padding-left:20px;margin:16px 0;font-size:15px}.lead-lines li{padding:5px 0}.lead-side{border-left:1px solid var(--line);padding-left:28px}.lead-side h2{font-size:17px}.lead-side p{font-size:14px;color:var(--muted);margin:14px 0}.lead-side a{text-decoration:none}.feature figure{margin:0 0 15px}.feature figcaption{font-size:12px;color:var(--muted);margin-top:7px}.feature .visual{height:245px;background:#fff}.feature ul{font-size:14px;line-height:1.85}.feature h2{font-size:23px}.entry h3{font-size:18px;line-height:1.65}.entry p{line-height:1.85}.entry{padding:23px 0}.entry .date{font-size:12px;letter-spacing:0}.reading{max-width:720px;margin-inline:auto}.reading p{margin:16px 0}.reading h1{font-size:34px}.source,.meta,.note{line-height:1.75}.paper-image-link{aspect-ratio:16/10}.site-nav summary:focus-visible{outline:2px solid var(--accent);outline-offset:4px}a,button,summary{touch-action:manipulation}.tools input{min-height:46px}.section-head h2{font-size:22px}.learning-start{background:transparent;border-left:3px solid var(--accent);border-radius:0;padding:10px 22px}.footer p{max-width:40ch}.study-preview{padding:24px 0;border-top:1px solid var(--line);margin-top:25px}.study-preview h2{font-size:22px}.study-preview p{max-width:660px;font-size:14px;color:var(--muted)}
@media(min-width:761px) and (max-width:1000px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:760px){.news-lead{grid-template-columns:1fr;gap:22px}.news-lead h1{font-size:28px}.lead-side{padding:18px 0 0;border-left:0;border-top:1px solid var(--line)}.site-nav{gap:0;justify-content:space-between}.nav-more{margin-left:0}.site-nav a,.nav-more summary{font-size:13px}.mast-top{gap:8px}.date{font-size:11px}.feature .visual{height:210px}.reading h1{font-size:28px}.section-head{align-items:center}.section-head h2{font-size:20px}.company-grid{grid-template-columns:1fr}.footer a{display:inline-block;padding:6px 0}.reading{width:100%}.nav-more>div{width:170px}.lead-lines{font-size:14px}.wordmark{font-size:21px}}
@media print{.nav-more{display:none}.news-lead{display:block}.lead-side{display:none}}
"""

def nav(active):
    if active.startswith('basics-'):active='basics.html'
    if active.startswith('paper-'):active='papers.html'
    industries=[('index.html','首页'),('scanning.html','三维扫描'),('printing.html','三维打印')]+[(sector['file'],sector['nav']) for sector in sector_definitions()]
    contents=[('business.html','行业日报'),('papers.html','论文前沿'),('basics.html','基础知识'),('interviews.html','人物访谈'),('companies.html','公司索引'),('voices.html','用户声音'),('archive.html','历史归档'),('about.html','关于我们'),('search.html','搜索')]
    def row(label,items,kind):
        links=''.join('<a href="'+u+'"'+(' aria-current="page"' if u==active else '')+'>'+t+'</a>' for u,t in items)
        return '<nav class="site-nav '+kind+'" aria-label="'+label+'导航"><span class="nav-label">'+label+'</span>'+links+'</nav>'
    return '<a class="skip" href="#main">跳至正文</a><header class="mast"><div class="mast-top"><a class="wordmark" href="index.html">三维商业观察</a><span class="date">三维产业 · 产品 · 研究</span></div>'+row('行业',industries,'industry-nav')+row('内容',contents,'content-nav')+'</header>'

def page(name,title,body,description='三维扫描、三维打印、公开行业资料与前沿论文。'):
    document=f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} · 三维商业观察</title><meta name="description" content="{esc(description)}"><link rel="canonical" href="{BASE+name}"><meta property="og:title" content="{esc(title)} · 三维商业观察"><meta property="og:description" content="{esc(description)}"><meta property="og:type" content="website"><meta property="og:url" content="{BASE+name}"><meta name="theme-color" content="#faf8f3"><link rel="alternate" type="application/rss+xml" title="三维商业观察更新" href="feed.xml"><style>{CSS}</style></head><body>{nav(name)}<main id="main">{body}</main><footer class="footer"><div><strong>三维商业观察</strong><p>整理公开信息，连接产品、研究与行业人物。</p></div><div><a href="about.html">关于我们</a><a href="archive.html">历史日报</a><a href="tech-archive.html">论文归档</a><a href="feed.xml">RSS订阅</a></div></footer></body></html>'
    document=document.replace('</body>',interaction_script()+'</body>')
    (ROOT/name).write_text(document,encoding='utf-8')

def interaction_script():
    asset=ROOT/'water-flow.js'
    if not asset.exists():return ''
    version=hashlib.sha256(asset.read_bytes()).hexdigest()[:10]
    return f'<script data-water-flow="true" src="water-flow.js?v={version}" defer></script>'

def business_directory(paths):
    from datetime import date
    months={}
    for p in paths:
        months.setdefault(p.stem[:7],[]).append(p)
    style="""<style>
    .editions{max-width:960px;margin:auto}.editions h1{margin:0 0 12px}
    .months{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0 24px}
    .months a{padding:6px 12px;border:1px solid #c9bba9;border-radius:6px;color:#753814;text-decoration:none}
    .editions section{scroll-margin-top:190px;margin:0 0 36px}.editions h2{font-size:21px;margin:0 0 8px}
    .editions small{font-size:14px;color:#6c6156;font-weight:400}
    .editions .issue-link{display:grid;align-items:center;grid-template-columns:125px 1fr auto;gap:16px;border-top:1px solid #d6cbbc;padding:16px 10px;color:#202522;text-decoration:none;line-height:1.55}
    .issue-link time{font-size:18px;font-weight:700;font-variant-numeric:tabular-nums}.issue-link b{color:#9d4b21}
    .editions .issue-link:hover,.editions .issue-link:focus-visible,.months a:hover{background:#f6e2cb}
    .issue-link em{background:#e58a49;color:#202522;padding:2px 7px;font:600 13px sans-serif;border-radius:4px}
    @media(max-width:620px){.editions .issue-link{grid-template-columns:1fr auto;gap:4px 8px;padding:13px 2px}.issue-link span{grid-column:1/-1;grid-row:2;font-size:15px}.issue-link b{grid-area:1/2}}
    </style>"""
    def label(m):return f'{m[:4]}年{int(m[5:])}月'
    body=f'<div class="editions"><h1>行业日报</h1><small>共 {len(paths)} 期</small><div class="months">'+''.join(f'<a href="#month-{m}">{label(m)}</a>' for m in months)+'</div>'
    for m,items in months.items():
        body+=f'<section id="month-{m}"><h2>{label(m)} <small> · {len(items)} 期</small></h2>'
        for p in items:
            d=date.fromisoformat(p.stem)
            text=p.read_text(encoding='utf8')
            summary=get(r'<section class="(?:tldr|summary)[^"]*"[^>]*>(.*?)</section>',text)
            lead=clean(get(r'<li[^>]*>(.*?)</li>',summary)) or '扫描与打印行业日报'
            tag='<em>最新</em>' if p==paths[0] else '→'
            body+=f'<a class="issue-link" href="{p.name}"><time datetime="{d}" aria-label="{d.year}年{d.month}月{d.day}日">{d.month}月{d.day}日 <small>周{"一二三四五六日"[d.weekday()]}</small></time><span>{esc(teaser(lead))}</span><b>{tag}</b></a>'
        body+='</section>'
    page('business.html','行业日报',style+body+'</div>','按日期查阅扫描与打印行业日报，浏览每期要闻。')

def edition_paths(tech=False):return sorted(ROOT.glob('tech-20??-??-??.html' if tech else '20??-??-??.html'),reverse=True)

def teaser(text):
    """Short index previews; the linked article retains the complete wording."""
    sentences=re.split(r'(?<=[。！？])',text)
    result=''
    for sentence in sentences:
        if len(result+sentence)>100:break
        result+=sentence
        if len(result)>=45:break
    return result or (text[:96].rstrip('，；：、 ')+'…' if len(text)>100 else text)

def records():
    out=[]
    paper_meta=paper_catalog();seen_papers=set()
    for tech in [False,True]:
        for p in edition_paths(tech):
            data=p.read_text(encoding='utf-8-sig')
            for aid,content in re.findall(r'<article\b[^>]*id=["\']([^"\']+)["\'][^>]*>(.*?)</article>',data,re.S|re.I):
                title=clean(get(r'<h2[^>]*>(.*?)</h2>',content))
                if not title:continue
                paras=re.findall(r'<p\b[^>]*>(.*?)</p>',content,re.S|re.I)
                text=clean(content)
                summary=teaser(next((clean(x) for x in paras if len(clean(x))>35),''))
                image=get(r'<img\b[^>]*src=["\']([^"\']+)["\']',content) if tech else ''
                image=html.unescape(image) if image.startswith('https://') else ''
                image_alt=clean(get(r'<img\b[^>]*alt=["\']([^"\']*)["\']',content,title+'作者主图')) if image else ''
                cat='论文前沿' if tech else '行业动态'
                if not tech:
                    if aid in ['voices','users','feedback']:cat='用户声音'
                    elif '扫描' in title or 'MIRACO' in title or 'EZ GO' in title:cat='三维扫描'
                    elif '打印' in title:cat='三维打印'
                    elif aid in ['ai','meshy','tripo']:cat='AI与软件'
                    elif aid in ['overview','sales','baseline']:cat='经营与数据'
                entry={'title':title,'summary':summary,'text':text,'url':p.name+'#'+aid,'date':re.search(r'20\d\d-\d\d-\d\d',p.name).group(),'category':cat,'tech':tech,'image':image,'image_alt':image_alt}
                if tech:
                    key=get(r'arxiv.org/(?:abs|html|pdf)/(\d{4}\.\d{4,5})',content)
                    if key:
                        if key in seen_papers:continue
                        seen_papers.add(key)
                        meta=paper_meta.get(key,{})
                        topic={'3dgs':'三维高斯','4dgs':'四维高斯','world':'世界模型','completion':'三维补全','generation':'三维生成','mesh2cad':'Mesh2CAD'}.get(aid,'其他研究')
                        entry.update(paper_id=key,edition_url=entry['url'],url='paper-'+key.replace('.','-')+'.html',industries=meta.get('industries',[]),use=meta.get('use',''),topic=topic,category=topic)
                        entry['text']+=' '+topic+' '+' '.join(entry['industries'])
                out.append(entry)
    for lesson in knowledge_lessons():
        text=' '.join([lesson['title'],lesson['lead'],lesson['takeaway']]+[s['title']+' '+s['text'] for s in lesson['sections']])
        out.append({'title':lesson['title'],'summary':lesson['lead'],'text':text,'url':'basics-'+lesson['slug']+'.html','date':'2026-12-08','category':lesson['category'],'tech':False,'kind':'knowledge','image':'','image_alt':''})
    for brand in json.loads((ROOT/'product-matrix.json').read_text(encoding='utf-8')).get('scanning_software',[]):
        text=' '.join([brand['brand'],brand['focus'],brand['summary'],brand['note']]+[p['name']+' '+p['description'] for p in brand['products']])
        out.append({'title':brand['brand']+'：扫描与重建软件','summary':brand['summary'],'text':text,'url':'scanning.html#software-'+brand['id'],'date':brand['reviewed'],'category':'扫描软件目录','tech':False,'kind':'product','image':'','image_alt':''})
    return sorted(out,key=lambda x:x['date'],reverse=True)

def paper_catalog():
    p=ROOT/'paper-index.json'
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}

def industry_tags(r):
    if not r.get('industries'):return ''
    return '<div class="paper-industries">'+''.join('<a href="papers.html?industry='+urllib_quote(name)+'">'+esc(name)+'</a>' for name in r.get('industries',[]))+'</div>'

def build_paper_pages(papers):
    for r in papers:
        if not r.get('paper_id'):continue
        edition,aid=r['edition_url'].split('#',1)
        source=(ROOT/edition).read_text(encoding='utf-8')
        content=get(r'<article\b[^>]*id=["\']'+re.escape(aid)+r'["\'][^>]*>(.*?)</article>',source)
        content=re.sub(r'<h2\b([^>]*)>(.*?)</h2>',r'<h1\1>\2</h1>',content,count=1,flags=re.S)
        body='<article class="reading paper-detail">'+content
        if r.get('industries'):
            body+='<section class="research-fit"><h2>相关行业</h2>'+industry_tags(r)+'<p>'+esc(r.get('use',''))+'</p></section>'
        body+='<p class="meta">收录于 '+esc(r['date'])+' · <a href="'+esc(r['edition_url'])+'">查看原期论文日报</a></p><p><a class="button" href="papers.html">返回论文前沿</a></p></article>'
        page(r['url'],r['title'],body,r.get('use') or r['summary'])

def related_research(industry,papers):
    relevant=[r for r in papers if industry in r.get('industries',[])]
    body='<section id="related-research" class="related-research"><div class="section-head"><h2>相关研究</h2><a href="papers.html?industry='+urllib_quote(industry)+'">浏览全部相关论文</a></div>'
    if industry=='三维打印':body+='<p class="note">关注建模、几何修复与CAD设计；打印尺寸和可打印性仍需另做检查。</p>'
    if not relevant:return body+'<p class="note">暂未收录与本行业直接相关的论文。</p></section>'
    body+='<div class="grid">'
    for r in relevant[:4]:
        display={**r,'summary':r.get('use') or r['summary']}
        body+=card(display)
    return body+'</div></section>'

def sector_definitions():
    return json.loads((ROOT/'industry-sectors.json').read_text(encoding='utf-8'))

def build_industry_sectors(news,papers):
    for sector in sector_definitions():
        body='<h1>'+esc(sector['title'])+'</h1><p class="lede">'+esc(sector['description'])+'</p>'
        body+='<nav class="page-sections" aria-label="本页内容"><span>本页内容</span><a href="#industry-scope">行业范围</a><a href="#industry-players">主要玩家</a><a href="#sector-news">已收录动态</a><a href="#related-research">相关研究</a></nav>'
        body+='<section id="industry-scope"><div class="section-head"><h2>关注哪些方向</h2></div><div class="sector-directions">'
        for direction in sector['directions']:
            body+='<article><h3>'+esc(direction['title'])+'</h3><p>'+esc(direction['text'])+'</p></article>'
        body+='</div></section><section id="industry-players"><div class="section-head"><h2>主要玩家与官方入口</h2></div><div class="company-grid">'
        for company in sector['players']:
            body+='<article class="company"><h3><a href="'+esc(company['url'])+'">'+esc(company['name'])+'</a></h3><p>'+esc(company['focus'])+'</p><a class="read" href="'+esc(company['url'])+'">查看官方产品与资料</a></article>'
        body+='</div></section><section id="sector-news"><div class="section-head"><h2>已收录动态</h2></div>'
        matches=[r for r in news if re.search(sector['news_pattern'],r['text'],re.I)]
        specific=[r for r in matches if re.search(sector['news_pattern'],r['title'],re.I) or r['url'].endswith(('#pico','#kiri','#remy'))]
        matches=specific or matches
        if matches:body+='<div class="grid">'+''.join(card(r) for r in matches[:6])+'</div>'
        else:body+='<p class="note">本栏目暂无已归档的行业动态，可先浏览玩家官网和相关研究。</p>'
        body+='</section>'+related_research(sector['industry'],papers)
        page(sector['file'],sector['title'],body,sector['description'])
def card(r):
    picture=''
    if r.get('image'):
        picture=f'<figure class="paper-figure"><a class="paper-image-link" href="{esc(r["url"])}"><img src="{esc(r["image"])}" alt="{esc(r["image_alt"])}" width="760" height="475" loading="lazy" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="paper-image-fallback" hidden>原图暂未加载，点击阅读论文</span></a><figcaption>作者原图 · <a href="{esc(r["image"])}" target="_blank" rel="noopener">查看原图 ↗</a></figcaption></figure>'
    read_label='阅读科普' if r.get('kind')=='knowledge' else '阅读原期'
    if r.get('tech'):read_label='阅读论文导读'
    if r.get('kind')=='product':read_label='查看产品介绍'
    date_label=('核对于 ' if r.get('kind')=='product' else '收录于 ' if r.get('tech') else '')+r['date']
    return f'<article class="entry"><div class="date">{esc(date_label)} / {esc(r["category"])}</div>{picture}<h3><a href="{esc(r["url"])}">{esc(r["title"])}</a></h3><p>{esc(r["summary"])}</p>'+industry_tags(r)+f'<a class="read" href="{esc(r["url"])}">{read_label} →</a></article>'

SEARCH_JS='''<script>
const records=DATA; const input=document.getElementById('q'), category=document.getElementById('category'), results=document.getElementById('results'), count=document.getElementById('count'), industry=document.getElementById('industry');let limit=24;
function draw(){let q=input.value.trim().toLowerCase(),cat=category.value,sector=industry?industry.value:'';const found=records.filter(r=>(!cat||r.category===cat)&&(!sector||(r.industries||[]).includes(sector))&&(!q||(r.title+' '+r.text).toLowerCase().includes(q)));results.replaceChildren();for(const [index,r] of found.slice(0,limit).entries()){let el=document.createElement('article');el.className='entry';let date=document.createElement('div');date.className='date';date.textContent=(r.kind==='product'?'核对于 ':r.tech?'收录于 ':'')+r.date+' / '+r.category;el.append(date);if(r.image){let figure=document.createElement('figure');figure.className='paper-figure';let target=document.createElement('a');target.href=r.url;target.className='paper-image-link';let image=document.createElement('img');image.src=r.image;image.alt=r.image_alt||r.title+'作者主图';image.loading=index<6?'eager':'lazy';image.decoding='async';image.width=760;image.height=475;let fallback=document.createElement('span');fallback.className='paper-image-fallback';fallback.textContent='原图暂未加载，点击阅读论文';fallback.hidden=true;image.addEventListener('error',()=>{image.hidden=true;fallback.hidden=false});target.append(image,fallback);let caption=document.createElement('figcaption');caption.append(document.createTextNode('作者原图 · '));let original=document.createElement('a');original.href=r.image;original.textContent='查看原图 ↗';original.target='_blank';original.rel='noopener';caption.append(original);figure.append(target,caption);el.append(figure);}let h=document.createElement('h3'),a=document.createElement('a');a.href=r.url;a.textContent=r.title;h.append(a);let p=document.createElement('p');p.textContent=r.summary;el.append(h,p);if(r.industries&&r.industries.length){let tags=document.createElement('div');tags.className='paper-industries';for(const name of r.industries){let link=document.createElement('a');link.href='papers.html?industry='+encodeURIComponent(name);link.textContent=name;tags.append(link)}el.append(tags)}results.append(el);}count.textContent='找到 '+found.length+' 条资料 · 显示 '+Math.min(limit,found.length)+' 条';document.getElementById('more').hidden=found.length<=limit;}
function syncFilters(){let u=new URL(location.href);input.value?u.searchParams.set('q',input.value):u.searchParams.delete('q');category.value?u.searchParams.set('category',category.value):u.searchParams.delete('category');if(industry){industry.value?u.searchParams.set('industry',industry.value):u.searchParams.delete('industry')}history.replaceState(null,'',u)}input.addEventListener('input',()=>{limit=24;syncFilters();draw()});category.addEventListener('change',()=>{limit=24;syncFilters();draw()});if(industry)industry.addEventListener('change',()=>{limit=24;syncFilters();draw()});document.getElementById('more').addEventListener('click',()=>{limit+=24;draw()});let params=new URLSearchParams(location.search);input.value=params.get('q')||'';if(params.has('category'))category.value=params.get('category');if(industry&&params.has('industry'))industry.value=params.get('industry');draw();
</script>'''
def catalogue(name,title,desc,items,intro='',research=None):
    data=json.dumps(items,ensure_ascii=False).replace('<','\\u003c')
    cats=sorted(set(x['category'] for x in items))
    placeholder='搜索术语、概念或问题…' if name=='basics.html' else '搜索公司、型号、关键词…'
    section_nav=''
    if name in ['scanning.html','printing.html']:
        section_nav='<nav class="page-sections" aria-label="本页内容"><span>本页内容</span><a href="#product-matrix">产品矩阵</a><a href="#brand-overview">品牌速览</a><a href="#news-index">新闻动态</a><a href="#user-feedback">用户反馈</a><a href="#related-research">相关研究</a></nav>'
        if name=='scanning.html':
            section_nav=section_nav.replace('>产品矩阵</a>', '>硬件扫描仪</a><a href="#scanning-software">扫描与重建软件</a>')
    body=f'<div class="eyebrow">资料索引</div><h1>{title}</h1><p class="lede">{desc}</p>{section_nav}{intro}<div class="tools"><input id="q" type="search" aria-label="搜索标题或全文" name="q" autocomplete="off" placeholder="{placeholder}"><select id="category" aria-label="按内容类型筛选"><option value="">全部类型</option>'+''.join(f'<option>{esc(c)}</option>' for c in cats)+'</select></div><p id="count" class="results-count" aria-live="polite"></p><div id="results" class="grid">'+''.join(card(r) for r in items[:24])+'</div><p><button class="button" id="more">加载更多资料</button></p>'+SEARCH_JS.replace('DATA',data)
    if section_nav:
        feedback=[r for r in items if r['category']=='用户声音'][:4]
        body+='<section id="user-feedback"><div class="section-head"><h2>用户反馈</h2><a href="'+name+'?category='+urllib_quote('用户声音')+'#news-index">查看全部反馈</a></div>'
        body+='<div class="grid">'+''.join(card(r) for r in feedback)+'</div>' if feedback else '<p class="note">本栏暂无已收录的用户反馈。</p>'
        body+='</section>'
    if name=='papers.html':
        sectors=sorted({sector for r in items for sector in r.get('industries',[])})
        sector_select='<select id="industry" name="industry" aria-label="按相关行业筛选"><option value="">全部行业</option>'+''.join('<option>'+esc(sector)+'</option>' for sector in sectors)+'</select>'
        body=body.replace('</select></div><p id="count"','</select>'+sector_select+'</div><p id="count"',1)
    if section_nav:
        body+=related_research('三维扫描' if name=='scanning.html' else '三维打印',research or [])
    page(name,title,body,desc)

def matrix_picture(photo):
    return f'<figure class="matrix-product"><a class="matrix-image" href="{esc(photo["source"])}" aria-label="查看{esc(photo["model"])}官方来源"><img src="{esc(photo["src"])}" alt="{esc(photo["model"])}，{esc(photo["credit"])}" width="640" height="480" loading="lazy" decoding="async" onerror="this.hidden=true;this.nextElementSibling.hidden=false"><span class="matrix-image-error" hidden>图片暂未加载<br>点击查看官方原图</span></a><figcaption><strong>{esc(photo["model"])}</strong><a href="{esc(photo["source"])}">{esc(photo["credit"])}</a></figcaption></figure>'

def product_matrix(kind):
    data=json.loads((ROOT/'product-matrix.json').read_text(encoding='utf-8'))
    brands=data[kind]
    label='扫描' if kind=='scanning' else '打印'
    body=f'<section class="product-matrix" id="product-matrix" aria-label="{label}产品矩阵"><div class="section-head"><h2>主要玩家与产品矩阵</h2><a href="#news-index">跳到新闻与用户反馈</a></div><p class="meta">核对于 {esc(data["reviewed"])} · {len(brands)}组品牌 · '+('覆盖消费、专业与工业扫描。' if kind=='scanning' else '首批覆盖桌面FDM、树脂及部分专业系统。')+'</p><p class="matrix-note">按产品线查看型号；展开可读分类、发布状态和官方来源。目录列示不等同当地现货。</p><div class="matrix-brands">'
    body=body.removesuffix('<div class="matrix-brands">')+'<div id="brand-overview" class="brand-overview"><p class="meta">品牌速览 · 点击跳到对应产品陈列</p><div class="topics">'+''.join(f'<a href="#matrix-{kind}-{i}">{esc(b["brand"].split(" / ")[0])}</a>' for i,b in enumerate(brands))+'</div></div><div class="matrix-brands">'
    for i,b in enumerate(brands):
        body+=f'<article class="matrix-brand" id="matrix-{kind}-{i}"><h3>{esc(b["brand"])}</h3><p class="matrix-focus">{esc(b["focus"])}</p><p class="matrix-models">{esc(b["summary"])}</p><p class="meta">{len(b.get("gallery",[]))}张配图</p>'
        gallery=b.get('gallery',[])
        if gallery:
            body+='<div class="matrix-gallery" aria-label="代表型号配图">'
            for photo in gallery[:2]:
                body+=matrix_picture(photo)
            body+='</div>'
        if b.get('image_pending'):
            body+='<p class="matrix-pending">待补配图：'+esc('、'.join(b['image_pending']))+'。</p>'
        toggle=f'展开全部产品（共{len(gallery)}张配图）' if len(gallery)>2 else '查看完整型号与分类'
        body+='<details class="matrix-expand"><summary><span class="matrix-show">'+toggle+'</span><span class="matrix-hide">收起产品陈列</span></summary>'
        if len(gallery)>2:
            body+='<div class="matrix-gallery" aria-label="其他型号配图">'+''.join(matrix_picture(photo) for photo in gallery[2:])+'</div>'
        body+=f'<table><caption class="sr-only">{esc(b["brand"])}产品线</caption><thead><tr><th scope="col">产品线</th><th scope="col">型号与系列</th></tr></thead><tbody>'
        for f in b['families']:
            body+=f'<tr><th scope="row">{esc(f["category"])}</th><td>{esc(f["models"])}<small>{esc(f["status"])}</small></td></tr>'
        body+='</tbody></table>'
        if b.get('note'):body+='<p class="matrix-note">'+esc(b['note'])+'</p>'
        body+='<p class="matrix-sources">'+ '　'.join('<a href="'+esc(source['url'])+'">'+esc(source['title'])+'</a>' for source in b['sources'])+'</p></details></article>'
    body+='</div></section>'
    if kind=='scanning':
        body=body.replace('<h2>主要玩家与产品矩阵</h2>', '<h2>硬件扫描仪</h2>', 1)
        body+=scanning_software(data.get('scanning_software',[]))
    body+='<div class="section-head" id="news-index"><h2>新闻与用户反馈</h2></div>'
    return body

def scanning_software(brands):
    body='<section id="scanning-software" class="software-matrix"><div class="section-head"><h2>扫描与重建软件</h2></div><p class="lede">用手机、相机或已有影像采集真实物体与空间，生成网格、高斯场景或空间资料。也收录硬件厂商提供的专业重建、编辑与发布平台，按产品功能和输入数据区分。</p><div class="matrix-brands">'
    for brand in brands:
        body+='<article class="matrix-brand" id="software-'+esc(brand['id'])+'"><p class="eyebrow">'+esc(brand.get('group','扫描与重建软件'))+'</p><h3>'+esc(brand['brand'])+'</h3><p class="matrix-focus">'+esc(brand['focus'])+'</p><p class="matrix-models">'+esc(brand['summary'])+'</p><p class="meta">核对于 '+esc(brand['reviewed'])+'</p>'
        gallery=brand.get('gallery',[])
        if gallery:body+='<div class="matrix-gallery">'+''.join(matrix_picture(p) for p in gallery[:2])+'</div>'
        body+='<details class="matrix-expand"><summary><span class="matrix-show">'+('展开全部产品（共'+str(len(gallery))+'张配图）' if len(gallery)>2 else '查看产品与使用方式')+'</span><span class="matrix-hide">收起产品介绍</span></summary>'
        if len(gallery)>2:body+='<div class="matrix-gallery">'+''.join(matrix_picture(p) for p in gallery[2:])+'</div>'
        for item in brand['products']:
            body+='<h4>'+esc(item['name'])+'</h4><p>'+esc(item['description'])+'</p>'
        body+='<p class="matrix-note">'+esc(brand['note'])+'</p><p class="matrix-sources">'+' · '.join('<a href="'+esc(source['url'])+'">'+esc(source['title'])+'</a>' for source in brand['sources'])+'</p></details></article>'
    return body+'</div></section>'

CSS += '.matrix-brands{align-items:start}.matrix-expand .matrix-hide{display:none}.matrix-expand[open] .matrix-show{display:none}.matrix-expand[open] .matrix-hide{display:inline}'

CSS += '''.matrix-gallery{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:18px 0}.matrix-product{margin:0;min-width:0}.matrix-image{display:flex;align-items:center;justify-content:center;aspect-ratio:4/3;background:#fff;border:1px solid #e8e1d6;border-radius:3px;overflow:hidden;text-decoration:none}.matrix-image img{width:100%;height:100%;object-fit:contain;display:block}.matrix-image img[hidden]{display:none}.matrix-product figcaption{padding:9px 0 6px;line-height:1.6;font-size:12px}.matrix-product figcaption strong{display:block;font-size:13px;font-weight:550}.matrix-product figcaption a{font-size:11px;color:var(--muted)}.matrix-image-error{text-align:center;font-size:12px;color:var(--muted);padding:15px}.matrix-gallery:has(>.matrix-product:only-child){grid-template-columns:1fr}.matrix-gallery:has(>.matrix-product:only-child) .matrix-image{aspect-ratio:16/8}.matrix-gallery:has(>.matrix-product:only-child) img{max-height:220px}.matrix-gallery+.matrix-brand{margin-top:10px}@media(max-width:760px){.matrix-gallery{gap:10px}.matrix-product figcaption strong{font-size:12px}.matrix-gallery:has(>.matrix-product:only-child) .matrix-image{aspect-ratio:16/10}}'''

CSS += '''.product-matrix{margin:28px 0 45px}.matrix-brands{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px 28px}.matrix-brand{min-width:0;padding:20px 22px;border:1px solid var(--line);border-radius:4px;background:#fffdf9}.matrix-brand h3{font-size:18px;margin:0 0 5px}.matrix-focus,.matrix-note{font-size:13px;color:var(--muted)}.matrix-models{font-size:14px;margin:12px 0;line-height:1.8}.matrix-brand summary{color:var(--accent);font-size:13px;cursor:pointer;min-height:44px;padding:10px 0}.matrix-brand table{width:100%;border-collapse:collapse;font-size:13px;table-layout:fixed;margin:12px 0}.matrix-brand th,.matrix-brand td{text-align:left;vertical-align:top;padding:12px 6px;border-bottom:1px solid var(--line);overflow-wrap:anywhere}.matrix-brand th:first-child{width:28%;font-weight:550}.matrix-brand td small{display:block;color:var(--muted);font-size:12px;margin-top:7px}.matrix-brand thead th{color:var(--muted);font-size:12px}.matrix-sources{font-size:12px;line-height:2}.matrix-sources a{display:inline-block}.matrix-brand details:open{margin-top:4px}.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}#news-index{scroll-margin-top:20px}@media(max-width:760px){.matrix-brands{grid-template-columns:1fr;gap:14px}.matrix-brand{padding:17px}.product-matrix>.section-head{align-items:flex-start;flex-direction:column;gap:8px}.matrix-brand table{font-size:12px}.matrix-brand th:first-child{width:26%}}@media print{.matrix-brands{display:block}.matrix-brand{break-inside:avoid;margin-bottom:15px}}'''

def article_nav():
    snippet=nav('').replace('<header class="mast">','<header class="mast" data-portal-nav="true">',1)
    for p in edition_paths()+edition_paths(True):
        s=p.read_text(encoding='utf-8-sig')
        s=re.sub(r'<nav data-portal-nav="true".*?</nav>','',s,flags=re.S)
        s=re.sub(r'<a class="skip" href="#main">跳至正文</a><header class="mast" data-portal-nav="true">.*?</header>','',s,flags=re.S)
        if not re.search(r'id=["\']main["\']',s):
            s=s.replace('<main', '<span id="main" tabindex="-1"></span><main',1)
        s=re.sub(r'(<body\b[^>]*>)',lambda m:m.group(1)+snippet,s,count=1,flags=re.I)
        s=s.replace('当日固定快照','按日期归档的日报').replace('第三方快照','查询记录').replace('固定快照','按日期归档').replace('快照','记录')
        s=s.replace('href="index.html">行业日报','href="business.html">行业日报')
        if 'rel="canonical"' not in s:s=s.replace('</head>',f'<link rel="canonical" href="{BASE+p.name}"></head>',1)
        s=re.sub(r'<style data-site-theme="black-orange">.*?</style>','',s,flags=re.S)
        s=s.replace('</head>','<style data-site-theme="black-orange">'+THEME_CSS+NAV_CSS+'</style></head>',1)
        s=re.sub(r'<script data-water-flow="true"[^>]*></script>','',s)
        s=s.replace('</body>',interaction_script()+'</body>')
        p.write_text(s,encoding='utf-8')

def build_ai_people():
    entries=[
        {'file':'interview-feifei-li.html','name':'李飞飞','title':'空间智能：从视觉理解到真实世界行动','date':'2024年4月','type':'TED演讲 · 历史收录','source':'TED2024','url':'https://www.ted.com/talks/fei_fei_li_with_spatial_intelligence_ai_will_understand_the_real_world','desc':'TED官方介绍将空间智能概括为处理视觉数据、作出预测并据此行动，并讨论机器与人在真实世界中的交互。','note':'本页为官方节目简介导读，未取得完整逐字稿，不提供逐段摘要或时间戳。','themes':['计算机视觉','空间智能','机器人'], 'summary':['关注点从识别图像中的对象延伸到预测与行动。','节目围绕空间智能如何连接AI与真实世界展开。'], 'video':''},
        {'file':'interview-sam-altman.html','name':'Sam Altman','title':'ChatGPT、AI代理与超级智能','date':'2025年4月11日录制','type':'TED现场对话 · 历史收录','source':'TED2025 · 主持Chris Anderson','url':'https://www.ted.com/talks/sam_altman_openai_s_sam_altman_talks_chatgpt_ai_agents_and_superintelligence_live_at_ted2025','desc':'TED官方简介称，对话讨论AI增长、ChatGPT与个人的关系，以及安全、权力和责任。','note':'本页依据TED官方简介整理主题，未取得完整逐字稿；不是三维建模能力实测。','themes':['通用AI','AI代理','产品与安全'], 'summary':['讨论ChatGPT等模型如何更深入地参与个人工作与生活。','主持人追问AI发展中的安全、权力与责任问题。'], 'video':''},
        {'file':'interview-jensen-huang.html','name':'黄仁勋','title':'AI计算与全栈协同设计','date':'2026年3月23日发布','type':'Lex Fridman Podcast #494 · 历史收录','source':'Lex Fridman · 官方节目页与文字稿','url':'https://lexfridman.com/jensen-huang/','desc':'对话从GPU、CPU、存储、网络与电力的协同设计展开，延伸到CUDA开发者生态、AI扩展瓶颈和编程。','note':'中文摘要覆盖已读取的官方文字稿片段；受访者观点归于本人。节目页与文字稿的时间轴存在偏移，下列章节进入文字稿，不混用视频时间戳。','themes':['算力','系统工程','开发者生态'], 'summary':['黄仁勋认为，大规模加速不能只优化GPU，还要同时处理数据分布、网络和系统瓶颈。','他回顾把CUDA放入GeForce的决策，将装机基础与开发者生态视为计算平台扩展的重要条件。'], 'video':'vif8NQcjVf0'}
    ]
    cards=''
    for e in entries:
        cards+=f'<article class="entry"><div class="date">{esc(e["date"])} / {esc(e["type"])}</div><h3><a href="{e["file"]}">{esc(e["name"])}：{esc(e["title"])}</a></h3><p>{esc(e["desc"])}</p><div class="tags">'+ ' · '.join(e['themes'])+f'</div><a class="read" href="{e["file"]}">查看导读与原节目 →</a></article>'
        body=f'<article class="reading"><div class="eyebrow">AI PEOPLE / 公开访谈与演讲</div><h1>{esc(e["name"])}：<br>{esc(e["title"])}</h1><p class="meta">{esc(e["source"])} · {esc(e["date"])} · {esc(e["type"])}</p><p class="lede">{esc(e["desc"])}</p><section><h2>主题导读</h2><ul>'+''.join('<li>'+esc(s)+'</li>' for s in e['summary'])+'</ul><p class="note">'+esc(e['note'])+'</p></section>'
        if e['video']:
            body+=f'<section><h2>原视频</h2><iframe class="video" loading="lazy" src="https://www.youtube-nocookie.com/embed/{e["video"]}" title="黄仁勋与Lex Fridman公开访谈" allowfullscreen></iframe><p><a href="https://www.youtube.com/watch?v={e["video"]}">在YouTube观看原视频 ↗</a></p></section><section><h2>文字稿章节</h2><p><a href="https://lexfridman.com/jensen-huang-transcript/">阅读官方逐字稿与章节导航 ↗</a></p><p>重点章节：Extreme co-design、How Jensen runs NVIDIA、AI scaling laws、Future of programming。</p></section>'
        body+=f'<section><a class="button primary" href="{esc(e["url"])}">阅读官方节目与原始来源 ↗</a></section><p><a href="interviews.html">← 返回人物专辑</a></p></article>'
        page(e['file'],e['name']+'：'+e['title'],body)
    body='<div class="eyebrow">PEOPLE / 行业与AI人物</div><h1>听行业与AI人物的原话</h1><p class="lede">三维产业与AI领域的公开访谈、演讲和原始资料。优先关注空间智能、世界模型、算力、代理与产品落地，保留真实日期和来源。</p><div class="topics"><a href="#ai-people">AI人物</a><a href="#industry-people">三维行业人物</a><a href="#video-index">视频收藏</a></div><div class="section-head" id="ai-people"><h2>AI人物</h2><span class="meta">历史内容按真实日期收录</span></div><div class="grid">'+cards+'</div><section class="reading" id="industry-people"><div class="section-head"><h2>三维行业人物</h2></div><h3><a href="interview-kiri-wang.html">王正男：KIRI Engine与Remy的两条产品路径</a></h3><p class="meta">新京报 · 2026-09-24 · 记者韦英姿</p><p>专业工具的收入、大众空间记录的用户与商业化阶段。</p><a class="read" href="interview-kiri-wang.html">阅读摘要与原文 →</a></section><section class="reading" id="video-index"><div class="section-head"><h2>YouTube访谈收藏</h2></div><h3><a href="https://www.youtube.com/watch?v=qn1QDDBnTA0">李飞飞、Justin Johnson、Ben Mildenhall与Martin Casado：Why Fei-Fei Li Is Betting on Spatial Intelligence ↗</a></h3><p class="meta">a16z公开节目 · 视频索引</p><p>原频道介绍聚焦World Labs、世界模型与空间智能；尚未取得完整字幕及核实精确发布日期，暂不列逐段摘要。</p><h3><a href="https://www.youtube.com/watch?v=4ZEKw97zEUk">陶冶：Chat with Dr. Tao about the H2C at Formnext ↗</a></h3><p>视频索引；未取得完整字幕，保留原视频入口。</p><p class="note">原节目、图片与视频版权归原作者。本栏目概括公开资料，观点归于原受访者，演讲、访谈与节目简介分别标注。</p></section>'
    page('interviews.html','行业与AI人物',body)
    return entries

def knowledge_lessons():
    p=ROOT/'knowledge.json'
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else []

def build_basics():
    for lesson in knowledge_lessons():
        filename='basics-'+lesson['slug']+'.html'
        body=f'<article class="reading"><div class="eyebrow">BASICS / {esc(lesson["category"])}</div><h1>{esc(lesson["title"])}</h1><p class="meta">入门科普 · 约{lesson["minutes"]}分钟阅读 · 更新于2026年12月8日</p><p class="lede">{esc(lesson["lead"])}</p><figure class="lesson-figure"><div class="lesson-flow">'+''.join('<div>'+esc(label)+'</div>' for label in lesson['diagram'])+'</div><figcaption class="source">本站绘制的概念关系示意，非产品实测。</figcaption></figure><details open><summary>这篇会讲什么</summary><ul>'+''.join(f'<li><a href="#concept-{i}">{esc(s["title"])}</a></li>' for i,s in enumerate(lesson['sections'],1))+'</ul></details>'
        for i,s in enumerate(lesson['sections'],1):body+=f'<section id="concept-{i}"><h2>{esc(s["title"])}</h2><p>{esc(s["text"])}</p></section>'
        body+='<section class="lesson-key"><div class="eyebrow">记住这一点</div><p>'+esc(lesson['takeaway'])+'</p></section><section><h2>原始资料与延伸阅读</h2><p class="note">依据下列公开技术资料概括，产品特定能力以相应文档为准。</p><ul>'+''.join(f'<li><a href="{esc(s["url"])}">{esc(s["title"])} ↗</a></li>' for s in lesson['sources'])+'</ul></section><p><a class="button" href="basics.html">← 返回基础知识</a> <a class="button" href="search.html">检索行业资料</a></p></article>'
        page(filename,lesson['title'],body,lesson['lead'])
    lessons=[r for r in records() if r.get('kind')=='knowledge']
    intro='<section class="learning-start"><div class="eyebrow">从这里开始</div><h2>先搞懂流程，再读参数与新闻。</h2><p>扫描获取三维数据，模型处理决定怎样使用，切片把模型交给打印机。AI三维还需要分清外观、几何和制造要求。</p><div class="topics"><a href="basics-scanning-basics.html">01 扫描怎样工作</a><a href="basics-point-mesh-cad.html">02 三维数据与文件</a><a href="basics-slicer-basics.html">03 切片到打印</a><a href="basics-gaussians-mesh.html">04 认识3DGS</a></div></section>'
    catalogue('basics.html','基础知识','用短文章解释三维扫描、打印、模型文件与AI三维的常见概念。按四个方向阅读，也可搜索具体问题。',lessons,intro)

def build_market_context():
    path=ROOT/'market-context.json'
    if not path.exists():return
    data=json.loads(path.read_text(encoding='utf-8'))
    body='<article class="market-context"><p class="eyebrow">行业资料 / 按披露更新</p><h1>行业经营参考</h1><p class="lede">'+esc(data['description'])+'</p><p class="meta">最近整理：'+esc(data['reviewed'])+'；每项统计期与披露日期见对应来源。</p><p><a class="button" href="business.html">按日期查看日报</a> <a class="button" href="companies.html">按公司查找</a></p><section><h2>市场统计</h2>'+data['chart_html']+data['chart_sources_html']+'</section><section><h2>公司最近公开数据</h2><div class="context-table">'+data['company_table_html']+'</div></section><p class="note">'+esc(data['note'])+'</p></article>'
    page('market-context.html','行业经营参考',body,data['description'])

def main():
    article_nav()
    build_market_context()
    commercial=edition_paths();technical=edition_paths(True)
    latest=commercial[0]; lt=technical[0] if technical else None
    business_directory(commercial)
    if lt:(ROOT/'tech.html').write_text(lt.read_text(encoding='utf-8'),encoding='utf-8')
    rs=records(); news=[r for r in rs if not r['tech'] and r.get('kind') not in ['knowledge','product']];papers=[r for r in rs if r['tech']]
    build_paper_pages(papers)
    build_industry_sectors(news,papers)
    latest_body=latest.read_text(encoding='utf-8'); bullets=[clean(x) for x in re.findall(r'<li>(.*?)</li>',get(r'<section class="tldr[^"]*">(.*?)</section>',latest_body),re.S)][:3]
    tech_body=lt.read_text(encoding='utf-8') if lt else '';tech_bullets=[clean(x) for x in re.findall(r'<li>(.*?)</li>',get(r'<section class="summary".*?>(.*?)</section>',tech_body),re.S)][:3]
    img=get(r'<img[^>]*src="([^"]+)"',tech_body)
    top_news=news[:3]
    headline=next((r['title'] for r in news if r['url'].endswith('#sales')),news[0]['title'])
    hero='<section class="news-lead"><div><p class="issue-date">'+latest.stem+' · 本期速读</p><h1>'+esc(headline)+'</h1><ul class="lead-lines">'+''.join('<li>'+esc(teaser(b))+'</li>' for b in bullets)+'</ul><div class="quick"><a class="button primary" href="'+latest.name+'">阅读最新一期</a><a class="button" href="tech.html">阅读论文日报</a></div></div><aside class="lead-side"><h2>本期还值得看</h2>'+''.join('<p><a href="'+esc(r['url'])+'">'+esc(r['title'])+'</a></p>' for r in [n for n in news if n['date']==latest.stem and n['url'].endswith(('#creality','#meshy','#voices'))][:3])+'</aside></section>'
    photo=get(r'(<figure class="photo">.*?</figure>)',latest_body)
    if photo:
        photo=re.sub(r'<img ', '<img class="visual" width="760" height="460" loading="lazy" decoding="async" ',photo, count=1)
    else:
        photo='<p class="note">本期公司与产品更新</p>'
    features='<div class="section-head"><h2>本期精选</h2><a href="archive.html">历史日报</a></div><section class="twins"><article class="feature">'+photo+'<p class="meta">'+latest.stem+' / 行业日报</p><h2><a href="'+latest.name+'">扫描与打印行业日报</a></h2><p class="lede">'+esc(teaser(bullets[0]) if bullets else '')+'</p><a class="read" href="'+latest.name+'">阅读本期</a></article>'
    if lt:features+='<article class="feature"><a href="tech.html"><img class="visual" width="760" height="460" src="'+esc(img)+'" alt="最新论文作者原图；出处见论文日报" loading="eager" onerror="this.alt=&quot;原图暂未加载，请进入论文日报查看原始图片链接&quot;"></a><p class="meta">'+lt.stem.removeprefix('tech-')+' / 论文速报</p><h2><a href="tech.html">三维论文日报</a></h2><ul>'+''.join('<li>'+esc(teaser(b))+'</li>' for b in tech_bullets[:2])+'</ul><a class="read" href="tech.html">阅读本期与原论文 →</a></article>'
    features+='</section>'
    home=hero+features+'<div class="section-head"><h2>最近收录</h2><a href="search.html">检索全部资料 →</a></div><div class="grid">'+''.join(card(r) for r in news[:6])+'</div><div class="section-head"><h2>按主题查找</h2></div><div class="topics">'+''.join(f'<a href="search.html?q={esc(q)}">{esc(q)}</a>' for q in ['EINSTAR','Revopoint','Bambu','Creality','Mesh2CAD','3DGS','KIRI','Meshy','PICO','SpAItial'])+'</div><div class="section-head"><h2>行业人物与访谈</h2><a href="interviews.html">进入访谈专辑 →</a></div><p class="lede">公开访谈原文、视频入口与中文摘要，区分受访者表述和已披露事实。</p><h3><a href="interview-kiri-wang.html">王正男谈KIRI Engine与Remy：专业工具与大众记录</a></h3><p class="meta">新京报 · 2026-09-24 · 历史访谈整理</p>'
    page('index.html','首页',home)
    catalogue('search.html','搜索公开资料','按公司、型号、研究方向或问题查找已归档内容。',rs)
    catalogue('scanning.html','三维扫描','从硬件扫描仪到手机扫描与重建软件，查看产品、新闻、用户反馈与相关研究。',[r for r in news if re.search('扫描|EINSTAR|Revopoint|MIRACO|EZ GO|Rockit|Raptor',r['text'],re.I)],product_matrix('scanning'),research=papers)
    catalogue('printing.html','三维打印','查看打印产品、新闻、使用反馈与建模制造相关研究。',[r for r in news if re.search('打印|切片|耗材|Bambu|拓竹',r['text'],re.I)],product_matrix('printing'),research=papers)
    catalogue('papers.html','论文前沿','按研究方向或应用行业浏览。每篇保留作者主图、原文与已有代码入口。',papers)
    catalogue('voices.html','用户的声音','公开帖子与评论的使用条件、具体体验和处理进展。',[r for r in news if r['category']=='用户声音'])
    names=[('先临三维','SHINING 3D / EinScan / EINSTAR','EINSTAR'),('知象光电','Revopoint / Revo Scan','Revopoint'),('思看科技','SCANTECH / SCANOLOGY / 3DeVOK','思看'),('创想三维','Creality / CR-Scan','创想'),('拓竹科技','Bambu Lab','拓竹'),('麒砺创新','KIRI Engine / Remy','KIRI'),('其域创新','XGRIDS / Lixel / LCC','XGRIDS'),('Tripo AI','VAST / Tripo','Tripo'),('影眸科技','Hyper3D / Rodin','Hyper3D'),('Meshy AI','Meshy','Meshy'),('PICO','VR / MR头显','PICO'),('SpAItial AI','Echo-3 / Echo-3 Mesh / Capture','SpAItial'),('Polycam','物体扫描 / 空间采集 / 平面图','Polycam'),('World Labs','Atlas / 世界生成与重建','World Labs')]
    page('companies.html','公司索引','<div class="eyebrow">COMPANIES / 公开资料入口</div><h1>按公司查找</h1><p class="lede">进入公司相关日报、产品变化与用户反馈。资料按原始来源的日期和范围展示。<a href="market-context.html">查看行业经营参考 →</a></p><div class="company-grid">'+''.join(f'<article class="company"><h3><a href="search.html?q={esc(q)}">{esc(n)} ↗</a></h3><small>{esc(en)}</small></article>' for n,en,q in names)+'</div>')
    page('interviews.html','人物访谈','<div class="eyebrow">PEOPLE / 访谈专辑</div><h1>听行业人物的原话</h1><p class="lede">以公开采访为来源，保留原作者、时间与链接。文字摘要只覆盖已读取的内容。</p><section class="reading"><div class="section-head"><h2>文字访谈</h2></div><h3><a href="interview-kiri-wang.html">王正男：KIRI Engine与Remy的两条产品路径</a></h3><p class="meta">新京报 · 2026-09-24 · 记者韦英姿</p><p>专业工具的收入、大众空间记录的用户与商业化阶段。</p><a class="read" href="interview-kiri-wang.html">阅读摘要与原文 →</a><div class="section-head"><h2>YouTube访谈收藏</h2></div><h3><a href="https://www.youtube.com/watch?v=4ZEKw97zEUk">Chat with Dr. Tao about the H2C at Formnext ↗</a></h3><p>视频索引：陶冶谈H2C。当前未取得可核对的完整字幕，仅提供原视频入口，不生成逐段摘要或时间戳。</p><p class="note">视频可访问性与播放由YouTube提供，原内容版权归原频道。</p></section>')
    page('interview-kiri-wang.html','王正男谈KIRI Engine与Remy','<article class="reading"><div class="eyebrow">INTERVIEW / 历史公开访谈</div><h1>专业工具与大众记录：<br>KIRI Engine、Remy的两条路径</h1><p class="meta">原文：新京报贝壳财经 · 2026-09-24 · 记者韦英姿，编辑王进雨</p><p class="lede">以下为原采访的简要概括，数据与计划均对应采访时点。</p><section><h2>一分钟摘要</h2><ul><li>受访者表示，公司当时主要依靠面向专业用户的KIRI Engine贡献收入；Remy尚未订阅收费。</li><li>报道披露Remy用户约280万、月活近100万，来自鸿蒙生态；属于用户规模，非付费人数。</li><li>他把降低记录门槛、提升分享与使用频率作为Remy的关注点；文中提到2026年8月与影石合作。</li></ul></section><section><h2>读原文时可关注</h2><p>两条产品线的用户和商业阶段如何区别，手机与相机合作怎样扩展输入，以及三维内容如何通过现有二维社交平台分享。</p><a class="button primary" href="https://www.bjnews.com.cn/detail/1789701140129753.html">阅读新京报完整访谈 ↗</a></section><p class="note">本文为公开来源摘要，不代表受访者或本站对当前经营状态的新增披露。</p></article>')
    for tech,name,title in [(False,'archive.html','行业日报归档'),(True,'tech-archive.html','论文日报归档')]:
        paths=edition_paths(tech)
        page(name,title,f'<div class="eyebrow">ARCHIVE / 按日期阅读</div><h1>{title}</h1><ul class="archive-list">'+''.join(f'<li><time>{p.stem[-10:]}</time><a href="{p.name}">{"三维技术日报" if tech else "扫描与打印行业日报"} →</a></li>' for p in paths)+'</ul>')
    about_body='''<article class="reading about-page"><p class="eyebrow">ABOUT / 关于我们</p><h1>看懂三维产业正在发生的变化</h1><p class="lede">三维商业观察整理公司的经营与产品变化、真实使用反馈，以及与行业相关的研究，帮助读者找到值得继续追踪的问题和原始资料。</p>
<section id="about-focus"><h2>我们关注什么</h2><p>从采集真实世界，到生成、制造和使用三维内容，本站覆盖六个相互关联的方向：</p><ul><li><a href="scanning.html">三维扫描</a>：硬件扫描仪、手机采集、重建与场景编辑软件。</li><li><a href="printing.html">三维打印</a>：设备、材料、切片软件与制造流程。</li><li><a href="arvr.html">AR／VR与空间计算</a>：头显、眼镜、空间交互与内容生态。</li><li><a href="imaging.html">影像硬件</a>：消费级相机、全景与运动影像，以及与三维采集有关的AI硬件。</li><li><a href="robotics.html">具身机器人</a>：产品、三维感知、场景数据与仿真应用。</li><li><a href="world-ai.html">世界模型与三维AI</a>：三维生成、模型补全、空间理解与工具应用。</li></ul></section>
<section id="about-readers"><h2>适合谁阅读</h2><p>关注产品与研发的从业者，可以查产品矩阵、软件变化和用户反馈；负责市场、渠道和经营的读者，可以跟踪公司披露、价格与客户进展；研究者和开发者，可以沿论文、代码和产品文档继续阅读。</p></section>
<section id="about-content"><h2>怎样使用这个网站</h2><ul><li><a href="business.html">行业日报</a>：阅读近期商业与产品变化，回看公司经营数据。</li><li><a href="papers.html">论文前沿</a>：按研究方向与应用行业筛选，查看作者原图、方法和原文入口。</li><li><a href="voices.html">用户声音</a>：了解具体设备、软件和使用任务中的体验。</li><li><a href="interviews.html">人物访谈</a>：浏览三维行业与AI人物的公开访谈、演讲和节目资料。</li><li><a href="basics.html">基础知识</a>：补充常见术语、文件格式和操作流程。</li><li><a href="search.html">全站搜索</a>：按公司、型号或问题查找历史内容。</li></ul></section>
<section id="about-method"><h2>内容如何整理</h2><p>内容以公开资料为基础，优先查阅公司公告、财务披露、产品文档、论文与作者项目页。每篇保留日期和来源链接，区分厂商介绍、用户体验、研究结果与本站整理。</p><p>经营数据注明统计期间和范围，分别记录出货、终端销量、订单与交付、收入和付费用户。用户反馈保留已知设备、版本和任务条件。访谈摘要标明原作者，节目简介与完整文字稿摘要分开呈现。</p><p>自动化工具参与检索与整理。读者可沿原始链接检查具体信息；页面发现错误后可修订，并对影响理解的变化补充说明。</p></section>
<section id="about-feedback"><h2>反馈与更正</h2><p>发现型号、日期、数字或链接有误，可通过下方入口提出问题，并附上页面地址及相关原文。产品更新和资料补充也可以提交到这里。</p><a class="button primary" href="https://github.com/flow-specter/3d-business-daily/issues">提交反馈与资料补充 ↗</a></section>
<section id="about-rights"><h2>引用与图片</h2><p>本站采用摘要和必要短引，原文、视频、论文和图片保留作者与来源归属。官方示例图与用户实测图分别标注；需要完整内容时，请进入原作者页面阅读。</p><p><a href="feed.xml">订阅RSS</a> · <a href="archive.html">浏览历史日报</a></p></section></article>'''
    page('about.html','关于我们',about_body,'三维商业观察：关注扫描、打印、空间计算、影像硬件、机器人与三维AI的公开行业资料。了解本站定位、内容整理方式和反馈入口。')
    ai_people=build_ai_people()
    build_basics()
    # The home page links to the expanded people collection without duplicating interview summaries.
    home_path=ROOT/'index.html'
    home_text=home_path.read_text(encoding='utf-8').replace('行业人物与访谈','行业与AI人物').replace('公开访谈原文、视频入口与中文摘要，区分受访者表述和已披露事实。','收录三维行业与AI人物的公开访谈：李飞飞、黄仁勋、Sam Altman及三维产品创业者。')
    basic_entry='<section class="learning-start"><div class="eyebrow">基础知识</div><h2><a href="basics.html">从基础知识开始</a></h2><p>扫描仪怎么测量？切片是什么？STL和STEP有何区别？从7篇短文开始了解。</p><div class="quick"><a class="button" href="basics.html">浏览全部入门文章 →</a><a class="read" href="basics-accuracy-resolution.html">先分清精度与分辨率</a></div></section>'
    home_text=home_text.replace('<div class="section-head"><h2>最近收录</h2>',basic_entry+'<div class="section-head"><h2>最近收录</h2>',1)
    industry_links=[('scanning.html','三维扫描','设备、重建软件与用户反馈'),('printing.html','三维打印','打印机、材料与制造流程')]+[(sector['file'],sector['title'],sector['description']) for sector in sector_definitions()]
    industry_entry='<section class="industry-entry"><h2>按行业阅读</h2><div class="industry-entry-links">'+''.join('<a href="'+esc(u)+'">'+esc(t)+'<small>'+esc(d)+'</small></a>' for u,t,d in industry_links)+'</div></section>'
    home_text=home_text.replace('<div class="section-head"><h2>本期精选</h2>',industry_entry+'<div class="section-head"><h2>本期精选</h2>',1)
    people_cards='<section class="grid people-preview" aria-label="人物专辑预览"><article class="entry"><p class="meta">2026-09-24 · 新京报 · 访谈摘要</p><h3><a href="interview-kiri-wang.html">王正男：KIRI Engine与Remy</a></h3><p>专业扫描工具与大众空间记录，两条产品线如何发展。</p><a class="read" href="interview-kiri-wang.html">阅读摘要与原文</a></article>'
    for e in ai_people:
        label='访谈摘要' if e['video'] else '官方节目简介'
        people_cards+=f'<article class="entry"><p class="meta">{esc(e["date"])} · {esc(label)}</p><h3><a href="{esc(e["file"])}">{esc(e["name"])}：{esc(e["title"])}</a></h3><p>{esc(teaser(e["desc"]))}</p><a class="read" href="{esc(e["file"])}">'+('阅读摘要与原节目' if e['video'] else '阅读简介与原节目')+'</a></article>'
    people_cards+='</section>'
    home_text=re.sub(r'<p class="lede">收录三维行业与AI人物的公开访谈：.*?</p><h3>.*?</h3><p class="meta">.*?</p>',people_cards,home_text,count=1,flags=re.S)
    home_text=home_text.replace('</style>','.people-preview{grid-template-columns:repeat(2,minmax(0,1fr))}@media(max-width:760px){.people-preview{grid-template-columns:1fr}}</style>',1)
    home_path.write_text(home_text,encoding='utf-8')
    urls=[p.name for p in ROOT.glob('*.html')]
    (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+BASE+esc(u)+'</loc></url>' for u in sorted(urls))+'</urlset>',encoding='utf-8')
    rss=ET.Element('rss',version='2.0');channel=ET.SubElement(rss,'channel')
    for tag,text in [('title','三维商业观察'),('link',BASE),('description','行业日报与三维论文速报')]:ET.SubElement(channel,tag).text=text
    all_editions=sorted([(p,False) for p in commercial]+[(p,True) for p in technical],key=lambda x:x[0].name[-15:],reverse=True)
    for p,tech in all_editions[:30]:
        item=ET.SubElement(channel,'item');date=re.search(r'20\d\d-\d\d-\d\d',p.name).group()
        for tag,text in [('title',date+' '+('三维技术日报' if tech else '扫描与打印行业日报')),('link',BASE+p.name),('guid',BASE+p.name)]:ET.SubElement(item,tag).text=text
    ET.ElementTree(rss).write(ROOT/'feed.xml',encoding='utf-8',xml_declaration=True)
    (ROOT/'README.md').write_text('# 三维商业观察\n\n公开三维行业资料门户。\n\n- index.html：门户首页\n- business.html：行业日报日期目录\n- tech.html：最新技术日报\n- scanning.html / printing.html：主题索引\n- papers.html：六方向论文索引\n- interviews.html：公开人物访谈\n- companies.html / search.html：公司与全文检索\n- YYYY-MM-DD.html / tech-YYYY-MM-DD.html：可修订的日期归档\n\n新增日期HTML后运行 `python build_site.py`，更新门户、索引、RSS与站点地图。所有发布只含公开资料。\n',encoding='utf-8')
    print(json.dumps({'commercial_editions':len(commercial),'technical_editions':len(technical),'search_records':len(rs),'latest_business':latest.name,'latest_tech':lt.name if lt else None}))

THEME_CSS='''
:root{--paper:#f4f0e8;--bg:#f4f0e8;--ink:#202522;--text:#202522;--muted:#68645d;--line:#d9d2c6;--accent:#9d4b21;--wash:#eae3d7;--orange:#e58a49;--dark:#202522;--cream:#f4f0e8}
body{background:var(--paper);color:var(--ink)}.mast{background:var(--dark);color:var(--cream);border-left:5px solid var(--orange);padding:24px 28px 0;margin-top:20px}.mast .wordmark{color:var(--cream);font-family:system-ui,'Microsoft YaHei',sans-serif;font-weight:650}.mast .date,.mast .wordmark small{color:#cbc8bd}.mast .site-nav{border-color:#51564f}.mast .site-nav>a{color:var(--cream)}.mast .site-nav>a:hover,.mast .site-nav>a[aria-current]{color:#ffb37a}.mast .nav-more summary{color:var(--cream)}.mast .nav-more>div{background:var(--cream);border-color:var(--line);color:var(--ink)}.mast .nav-more>div a{color:var(--ink)}.mast .nav-more>div a:hover{color:var(--accent)}.mast a:focus-visible,.mast summary:focus-visible{outline-color:#ffb37a}
.news-lead{background:var(--dark);color:var(--cream);padding:30px 32px;margin:0 0 32px;border-top:4px solid var(--orange);gap:36px}.news-lead h1{font-weight:650}.news-lead .issue-date{color:#ffb37a}.news-lead .lead-side{border-color:#62665e}.news-lead .lead-side p{color:#e0dccf}.news-lead a:hover{color:#ffb37a}.news-lead .button{color:var(--cream);border-color:#818479}.button.primary{background:var(--orange);color:var(--dark);border-color:var(--orange);font-weight:650}.button.primary:hover,.news-lead .button.primary:hover{background:#f0a36a;color:var(--dark);border-color:#f0a36a}.news-lead .button:focus-visible{outline-color:#ffb37a}.matrix-brand{background:#fffdf8;border-color:var(--line)}.matrix-brand h3{border-left:3px solid var(--orange);padding-left:10px}.matrix-brand summary:hover,.read:hover{color:#713314}.matrix-image{background:#fff}.matrix-pending{font-size:12px;line-height:1.8;color:var(--muted)}.topics a:hover{background:#ead0b8;color:var(--ink)}.learning-start{border-left-color:var(--orange)}.footer strong{color:var(--ink)}
[data-portal-nav="true"]{background:#202522!important;color:#f4f0e8!important;border-left:5px solid #e58a49!important;border-bottom-color:#51564f!important}[data-portal-nav="true"] a{color:#f4f0e8!important}[data-portal-nav="true"] a:hover{color:#ffb37a!important}
@media(max-width:760px){.mast{margin:10px 10px 0;padding:18px 15px 0}.mast .date{font-size:10px}.news-lead{padding:23px 20px;margin-left:-8px;margin-right:-8px;gap:20px}.news-lead h1{font-size:27px}.news-lead .lead-side{border-top-color:#62665e}.news-lead .quick{gap:10px}.news-lead .button{padding:9px 12px}.site-nav{gap:0}}@media print{.mast{background:white;color:#202522;margin:0;border:0}.mast .wordmark{color:#202522}.news-lead{background:white;color:#202522;border-top:2px solid #202522;padding:15px 0}.news-lead .issue-date{color:#202522}}
'''
CSS+=THEME_CSS
CSS+='''.paper-industries{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0}.paper-industries a{font-size:11px;padding:3px 8px;border:1px solid var(--line);border-radius:3px;text-decoration:none;color:var(--accent)}.related-research{margin-top:35px}.related-research .grid{grid-template-columns:repeat(2,minmax(0,1fr))}.paper-detail figure{margin:25px 0}.paper-detail figure img{display:block;width:100%;height:auto;background:white}.paper-detail figcaption{font-size:12px;color:var(--muted);margin-top:8px}.paper-detail .section-name{font-size:12px;color:var(--accent)}.research-fit{border-left:3px solid var(--orange);padding:14px 20px!important;margin-top:25px}.research-fit h2{margin-top:0}.paper-detail .source{display:flex;gap:16px;flex-wrap:wrap}@media(max-width:760px){.related-research .grid{grid-template-columns:1fr}}@media(max-width:360px){.page-sections{gap:6px}.page-sections a{font-size:11px}}'''
CSS+='''.software-matrix{margin:32px 0 45px;scroll-margin-top:80px}.software-matrix .lede{margin-bottom:22px}.page-sections{overflow-x:auto}.page-sections>a{flex-shrink:0}.software-matrix h4{margin:18px 0 5px}.mast{position:relative;z-index:15}.page-sections{position:sticky;top:0;z-index:12;display:flex;align-items:center;gap:24px;padding:13px 16px;margin:24px 0 28px;border-top:1px solid var(--line);border-bottom:2px solid var(--orange);background:var(--paper);box-shadow:0 5px 12px #20252208}.page-sections span{font-size:12px;color:var(--muted);white-space:nowrap}.page-sections a{font-size:13px;text-decoration:none;min-height:32px;display:inline-flex;align-items:center;white-space:nowrap}.page-sections a:hover{color:var(--accent);text-decoration:underline}.page-sections a:focus-visible{outline:2px solid var(--accent);outline-offset:4px}.brand-overview{padding:8px 0 15px}.brand-overview .topics{margin:10px 0}.product-matrix,#brand-overview,#news-index,#user-feedback,.matrix-brand{scroll-margin-top:80px}#user-feedback{padding-top:16px;margin-top:36px}@media(max-width:760px){.page-sections{gap:12px;padding:10px 8px;justify-content:space-between}.page-sections span{display:none}.page-sections a{font-size:12px;min-height:32px}.product-matrix,#brand-overview,#news-index,#user-feedback,.matrix-brand{scroll-margin-top:72px}}@media print{.page-sections{display:none}}'''

CSS+='@media(max-width:360px){.page-sections{gap:6px}.page-sections a{font-size:11px}}'
CSS+='''.sector-directions{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 28px;margin-bottom:28px}.sector-directions article{padding:18px 0;border-bottom:1px solid var(--line)}.sector-directions h3{font-size:19px}.sector-directions p,#industry-players .company p{font-size:14px;color:var(--muted)}#industry-scope,#industry-players,#sector-news,#related-research{scroll-margin-top:80px}.industry-entry{margin:5px 0 35px;padding:22px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}.industry-entry h2{font-size:20px;margin-bottom:17px}.industry-entry-links{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px}.industry-entry-links a{font-size:17px;text-decoration:none;border-left:3px solid var(--orange);padding-left:13px}.industry-entry-links small{display:block;font-size:12px;color:var(--muted);margin-top:5px}@media(max-width:760px){.industry-entry-links{grid-template-columns:repeat(2,minmax(0,1fr));gap:20px 12px}.industry-entry-links a{font-size:15px}.sector-directions{grid-template-columns:1fr}}'''

CSS+='@media(max-width:360px){.mast .site-nav>a,.mast .nav-more summary{font-size:12px}}'

NAV_CSS="""
.mast{max-width:1180px;margin:20px auto 0;padding:24px 28px 0;box-sizing:border-box;background:#202522;color:#f4f0e8;border-left:5px solid #e58a49}.mast-top{display:flex;align-items:center;justify-content:space-between;gap:15px}.mast .wordmark{font:650 22px/1.4 system-ui,'Microsoft YaHei',sans-serif;color:#f4f0e8;text-decoration:none}.mast .date{font-size:12px;color:#cbc8bd}.mast .site-nav{display:flex;align-items:center;justify-content:flex-start;gap:24px;overflow-x:auto;white-space:nowrap;padding:6px 0;margin:0;border:0;border-top:1px solid #51564f;scrollbar-width:thin}.mast .industry-nav{margin-top:20px}.mast .site-nav a{display:inline-flex;align-items:center;flex-shrink:0;min-height:42px;padding:5px 0;font-size:13px;line-height:1.5;text-decoration:none;color:#f4f0e8}.mast .site-nav a:hover,.mast .site-nav a[aria-current]{color:#ffb37a!important}.mast .nav-label{flex-shrink:0;color:#bdbfb5;font-size:11px;letter-spacing:1px;min-width:28px}.mast .site-nav a:focus-visible{outline:2px solid #ffb37a;outline-offset:3px}.industry-entry-links{grid-template-columns:repeat(3,minmax(0,1fr))}
@media(max-width:760px){.mast{margin:10px 10px 0;padding:18px 15px 0}.mast .site-nav{gap:20px}.mast .industry-nav{margin-top:16px}.mast .site-nav a{font-size:12px;min-height:42px}.mast .date{font-size:10px}.mast .wordmark{font-size:20px}.industry-entry-links{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media print{.mast .site-nav{display:none}.mast{background:white;color:#202522;border:0;margin:0}.mast .wordmark{color:#202522}}
"""
CSS+=""".market-context section{margin:30px 0}.market-context h2{margin:20px 0}.market-context .chart{margin:22px 0}.market-context .chart svg{max-width:820px;display:block;background:#fffdf8;padding:16px}.context-table{overflow-x:auto}.context-table table{border-collapse:collapse;width:100%;font-size:14px;min-width:680px}.context-table th,.context-table td{text-align:left;vertical-align:top;padding:14px 12px;border-bottom:1px solid var(--line)}.context-table th{font-weight:600}.market-context .note{max-width:850px}@media print{.context-table table{min-width:0;font-size:11px}.context-table{overflow:visible}}"""
CSS+=NAV_CSS

if __name__=='__main__':main()
