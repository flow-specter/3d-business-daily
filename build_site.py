"""Build the public portal from dated commercial and technical HTML editions."""
from pathlib import Path
import re,json,html,datetime,xml.etree.ElementTree as ET

ROOT=Path(__file__).parent
BASE='https://flow-specter.github.io/3d-business-daily/'
def clean(s):
    s=re.sub(r'<(script|style)\b.*?</\1>','',s,flags=re.S|re.I)
    return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',s))).strip()
def esc(s):return html.escape(str(s),quote=True)
def get(pattern,s,default=''):
    m=re.search(pattern,s,re.S|re.I)
    return m.group(1) if m else default

NAV=[('index.html','首页'),('business.html','行业日报'),('scanning.html','三维扫描'),('printing.html','三维打印'),('papers.html','论文前沿'),('interviews.html','人物访谈'),('companies.html','公司索引')]
CSS='''
:root{--paper:#faf8f3;--ink:#302e2b;--muted:#776f65;--line:#ded7cb;--accent:#a34e36;--wash:#f0ebe2;--green:#546a55}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.8 system-ui,-apple-system,"Segoe UI","Microsoft YaHei",sans-serif}a{color:inherit;text-underline-offset:4px}a:hover{color:var(--accent)}a:focus-visible,input:focus-visible,button:focus-visible,select:focus-visible{outline:2px solid var(--accent);outline-offset:4px}.skip{position:absolute;left:-9999px}.skip:focus{left:15px;top:5px;background:white}.mast{max-width:1180px;margin:auto;padding:25px 28px 0}.mast-top{display:flex;align-items:baseline;justify-content:space-between;gap:20px}.wordmark{font:600 22px/1.4 Georgia,"Songti SC",serif;text-decoration:none}.wordmark small{font:10px monospace;letter-spacing:2px;color:var(--muted);display:block;margin-top:5px}.date,.eyebrow,.label{font:11px/1.6 ui-monospace,Consolas,monospace;letter-spacing:.5px;color:var(--muted)}.eyebrow,.label{color:var(--accent)}.site-nav{display:flex;gap:25px;margin-top:22px;padding:12px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line);overflow:auto;white-space:nowrap}.site-nav a{font-size:13px;text-decoration:none}.site-nav a[aria-current]{color:var(--accent);font-weight:650}.site-nav .search-link{margin-left:auto}main{max-width:1180px;margin:auto;padding:35px 28px 65px}h1,h2,h3{line-height:1.4}h1{font:500 clamp(29px,4vw,44px)/1.35 Georgia,"Songti SC",serif;margin:10px 0 13px}h2{font-size:23px;font-weight:550;margin:0}h3{font-size:19px;font-weight:550;margin:7px 0 12px}p{margin:9px 0}.lede{color:var(--muted);max-width:680px;font-size:15px}.hero{display:grid;grid-template-columns:1.45fr 1fr;gap:55px;padding:12px 0 35px}.hero aside{border-left:1px solid var(--line);padding-left:28px}.hero aside strong{display:block;font-size:16px;margin:8px 0}.hero aside p{font-size:13px;color:var(--muted)}.quick{display:flex;gap:15px;flex-wrap:wrap;margin-top:20px}.button{display:inline-block;border:1px solid var(--line);padding:8px 15px;text-decoration:none;border-radius:4px;font-size:13px;background:transparent;color:var(--ink);cursor:pointer}.button.primary{background:var(--ink);color:var(--paper);border-color:var(--ink)}.section-head{display:flex;justify-content:space-between;gap:15px;align-items:baseline;border-top:1px solid var(--line);padding-top:23px;margin:12px 0 23px}.section-head a{font-size:12px;color:var(--muted)}.twins{display:grid;grid-template-columns:1fr 1fr;gap:35px;margin-bottom:45px}.feature{min-width:0}.feature .visual{height:230px;width:100%;object-fit:contain;background:var(--wash);border-radius:4px;display:block}.feature ul{padding-left:18px;font-size:14px}.feature .meta{margin:13px 0 5px}.meta,.source,.footer,.note{font-size:12px;color:var(--muted)}.feature h2 a,.entry h3 a{text-decoration:none}.read{color:var(--accent);font-size:13px}.digest-visual{height:230px;background:var(--wash);padding:25px;display:flex;flex-direction:column;justify-content:center;border-radius:4px}.digest-visual .big{font:500 28px/1.5 Georgia,"Songti SC",serif;margin-top:13px}.digest-visual .rule{margin-top:18px;height:4px;background:var(--line);max-width:75%}.digest-visual .rule:nth-child(3){max-width:54%;background:#b17a63}.digest-visual .rule:nth-child(4){max-width:88%;background:#72816f}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 28px}.entry{border-bottom:1px solid var(--line);padding:19px 0;min-width:0}.entry p{font-size:14px;color:var(--muted)}.entry .date{margin-bottom:8px}.entry h3{font-size:17px}.entry .tags{font-size:11px;color:var(--accent);margin-top:14px}.topics{display:flex;gap:9px;flex-wrap:wrap;margin:17px 0 25px}.topics a{border:1px solid var(--line);border-radius:25px;padding:5px 13px;font-size:12px;text-decoration:none}.tools{display:flex;gap:12px;margin:24px 0 10px}.tools input{flex:1;min-width:0}.tools input,.tools select{border:1px solid var(--line);background:#fffdf9;border-radius:4px;padding:12px;font:inherit;font-size:14px;color:var(--ink)}.results-count{font-size:12px;color:var(--muted)}.company-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:0 28px}.company{padding:20px 0;border-bottom:1px solid var(--line)}.company a{text-decoration:none}.company small{display:block;color:var(--muted)}.reading{max-width:780px}.reading h2{font-size:22px;margin-top:25px}.reading ul{padding-left:20px}.reading section{border-bottom:1px solid var(--line);padding:20px 0}.video{width:100%;aspect-ratio:16/9;border:0;background:var(--wash)}.footer{max-width:1124px;margin:auto;border-top:1px solid var(--line);padding:24px 0 35px;display:flex;justify-content:space-between;gap:22px}.footer a{margin-right:15px}.archive-list{list-style:none;padding:0}.archive-list li{border-bottom:1px solid var(--line);padding:14px 0}.archive-list time{font:12px monospace;color:var(--accent);margin-right:22px}[hidden]{display:none!important}@media(max-width:760px){.mast{padding:19px 18px 0}main{padding:25px 18px 45px}.date{font-size:10px}.mast-top{align-items:center}.wordmark{font-size:20px}.site-nav{gap:21px;margin-top:18px}.hero{grid-template-columns:1fr;gap:20px;padding-bottom:25px}.hero aside{border-left:0;padding:15px 0 0;border-top:1px solid var(--line)}.twins{grid-template-columns:1fr;gap:30px}.grid{grid-template-columns:1fr}.company-grid{grid-template-columns:1fr 1fr;gap:0 18px}.footer{margin:0 18px;flex-direction:column}.tools{flex-wrap:wrap}.tools select{width:100%}.feature .visual,.digest-visual{height:200px}h1{font-size:31px}.site-nav .search-link{margin-left:0}}@media print{.site-nav,.tools,.quick,.footer,.skip{display:none}main{padding:0}.hero{display:block}body{background:white}.entry{break-inside:avoid}}
'''
def nav(active):
    return '<a class="skip" href="#main">跳至正文</a><header class="mast"><div class="mast-top"><a class="wordmark" href="index.html">三维商业观察<small>3D INDUSTRY / RESEARCH / PEOPLE</small></a><span class="date">公开信息 · 持续更新</span></div><nav class="site-nav" aria-label="主导航">'+''.join(f'<a href="{u}"'+(' aria-current="page"' if u==active else '')+f'>{t}</a>' for u,t in NAV)+'<a class="search-link" href="search.html">搜索资料 ↗</a></nav></header>'
def page(name,title,body,description='三维扫描、三维打印、公开行业资料与前沿论文。'):
    document=f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} · 三维商业观察</title><meta name="description" content="{esc(description)}"><link rel="canonical" href="{BASE+name}"><meta property="og:title" content="{esc(title)} · 三维商业观察"><meta property="og:description" content="{esc(description)}"><meta property="og:type" content="website"><meta property="og:url" content="{BASE+name}"><meta name="theme-color" content="#faf8f3"><link rel="alternate" type="application/rss+xml" title="三维商业观察更新" href="feed.xml"><style>{CSS}</style></head><body>{nav(name)}<main id="main">{body}</main><footer class="footer"><div><strong>三维商业观察</strong><p>整理公开信息，连接产品、研究与行业人物。</p></div><div><a href="about.html">来源与更正</a><a href="archive.html">历史日报</a><a href="tech-archive.html">论文归档</a><a href="feed.xml">RSS订阅</a></div></footer></body></html>'
    (ROOT/name).write_text(document,encoding='utf-8')

def edition_paths(tech=False):return sorted(ROOT.glob('tech-20??-??-??.html' if tech else '20??-??-??.html'),reverse=True)
def records():
    out=[]
    for tech in [False,True]:
        for p in edition_paths(tech):
            data=p.read_text(encoding='utf-8-sig')
            for aid,content in re.findall(r'<article\b[^>]*id=["\']([^"\']+)["\'][^>]*>(.*?)</article>',data,re.S|re.I):
                title=clean(get(r'<h2[^>]*>(.*?)</h2>',content))
                if not title:continue
                paras=re.findall(r'<p\b[^>]*>(.*?)</p>',content,re.S|re.I)
                text=clean(content)
                summary=next((clean(x) for x in paras if len(clean(x))>35),'')[:155]
                cat='论文前沿' if tech else '行业动态'
                if not tech:
                    if aid in ['voices','users','feedback']:cat='用户声音'
                    elif '扫描' in title or 'MIRACO' in title or 'EZ GO' in title:cat='三维扫描'
                    elif '打印' in title:cat='三维打印'
                    elif aid in ['ai','meshy','tripo']:cat='AI与软件'
                    elif aid in ['overview','sales','baseline']:cat='经营与数据'
                out.append({'title':title,'summary':summary,'text':text,'url':p.name+'#'+aid,'date':re.search(r'20\d\d-\d\d-\d\d',p.name).group(),'category':cat,'tech':tech})
    return sorted(out,key=lambda x:x['date'],reverse=True)
def card(r):return f'<article class="entry"><div class="date">{esc(r["date"])} / {esc(r["category"])}</div><h3><a href="{esc(r["url"])}">{esc(r["title"])}</a></h3><p>{esc(r["summary"])}</p><a class="read" href="{esc(r["url"])}">阅读原期 →</a></article>'

SEARCH_JS='''<script>
const records=DATA; const input=document.getElementById('q'), category=document.getElementById('category'), results=document.getElementById('results'), count=document.getElementById('count');let limit=24;
function draw(){let q=input.value.trim().toLowerCase(),cat=category.value;const found=records.filter(r=>(!cat||r.category===cat)&&(!q||(r.title+' '+r.text).toLowerCase().includes(q)));results.replaceChildren();for(const r of found.slice(0,limit)){let el=document.createElement('article');el.className='entry';let date=document.createElement('div');date.className='date';date.textContent=r.date+' / '+r.category;let h=document.createElement('h3'),a=document.createElement('a');a.href=r.url;a.textContent=r.title;h.append(a);let p=document.createElement('p');p.textContent=r.summary;el.append(date,h,p);results.append(el);}count.textContent='找到 '+found.length+' 条资料 · 显示 '+Math.min(limit,found.length)+' 条';document.getElementById('more').hidden=found.length<=limit;}
input.addEventListener('input',()=>{limit=24;draw()});category.addEventListener('change',()=>{limit=24;draw()});document.getElementById('more').addEventListener('click',()=>{limit+=24;draw()});let params=new URLSearchParams(location.search);input.value=params.get('q')||'';if(params.has('category'))category.value=params.get('category');draw();
</script>'''
def catalogue(name,title,desc,items):
    data=json.dumps(items,ensure_ascii=False).replace('<','\\u003c')
    cats=sorted(set(x['category'] for x in items))
    body=f'<div class="eyebrow">EXPLORE / 内容索引</div><h1>{title}</h1><p class="lede">{desc}</p><div class="tools"><input id="q" type="search" aria-label="搜索标题或全文" placeholder="搜索公司、型号、关键词…"><select id="category" aria-label="按内容类型筛选"><option value="">全部类型</option>'+''.join(f'<option>{esc(c)}</option>' for c in cats)+'</select></div><p id="count" class="results-count" aria-live="polite"></p><div id="results" class="grid">'+''.join(card(r) for r in items[:24])+'</div><p><button class="button" id="more">加载更多资料</button></p>'+SEARCH_JS.replace('DATA',data)
    page(name,title,body,desc)

def article_nav():
    snippet='<nav data-portal-nav="true" aria-label="网站导航" style="max-width:900px;margin:0 auto;padding:15px 18px;border-bottom:1px solid #ded7cb;display:flex;gap:18px;flex-wrap:wrap;font:13px/1.7 system-ui;background:#faf8f3"><a href="index.html">三维商业观察 · 首页</a><a href="business.html">行业日报</a><a href="papers.html">论文前沿</a><a href="interviews.html">人物访谈</a><a href="search.html">搜索</a></nav>'
    for p in edition_paths()+edition_paths(True):
        s=p.read_text(encoding='utf-8-sig')
        s=re.sub(r'<nav data-portal-nav="true".*?</nav>','',s,flags=re.S)
        s=s.replace('<body>','<body>'+snippet,1)
        s=s.replace('当日固定快照','按日期归档的日报').replace('第三方快照','查询记录').replace('固定快照','按日期归档').replace('快照','记录')
        s=s.replace('href="index.html">行业日报','href="business.html">行业日报')
        if 'rel="canonical"' not in s:s=s.replace('</head>',f'<link rel="canonical" href="{BASE+p.name}"></head>',1)
        p.write_text(s,encoding='utf-8')

def main():
    article_nav()
    commercial=edition_paths();technical=edition_paths(True)
    latest=commercial[0]; lt=technical[0] if technical else None
    (ROOT/'business.html').write_text(latest.read_text(encoding='utf-8').replace(BASE+latest.name,BASE+latest.name),encoding='utf-8')
    if lt:(ROOT/'tech.html').write_text(lt.read_text(encoding='utf-8'),encoding='utf-8')
    rs=records(); news=[r for r in rs if not r['tech']];papers=[r for r in rs if r['tech']]
    latest_body=latest.read_text(encoding='utf-8'); bullets=[clean(x) for x in re.findall(r'<li>(.*?)</li>',get(r'<section class="tldr">(.*?)</section>',latest_body),re.S)][:3]
    tech_body=lt.read_text(encoding='utf-8') if lt else '';tech_bullets=[clean(x) for x in re.findall(r'<li>(.*?)</li>',get(r'<section class="summary".*?>(.*?)</section>',tech_body),re.S)][:3]
    img=get(r'<img[^>]*src="([^"]+)"',tech_body)
    hero='<section class="hero"><div><div class="eyebrow">INDUSTRY NOTEBOOK / 行业与研究</div><h1>三维行业的信息，<br>在这里连起来。</h1><p class="lede">从三维扫描、打印到模型生成：查公司与产品变化，读公开研究，听行业人物的原话。</p><div class="quick"><a class="button primary" href="business.html">阅读最新行业日报</a><a class="button" href="papers.html">浏览论文前沿</a></div></div><aside><span class="eyebrow">从一个问题开始</span><strong><a href="scanning.html">扫描仪有哪些新变化？</a></strong><strong><a href="printing.html">打印产品与用户在关注什么？</a></strong><strong><a href="papers.html">哪些论文和代码值得追踪？</a></strong><p>所有资料保留发布日期与原始来源。历史消息按真实日期归档。</p></aside></section>'
    features='<div class="section-head"><h2>两条日报，一处阅读</h2><a href="archive.html">全部历史 →</a></div><section class="twins"><article class="feature"><a href="business.html" style="text-decoration:none"><div class="digest-visual"><span class="eyebrow">BUSINESS / 产品与经营</span><span class="big">公司变化 · 用户声音<br>行业景气总览</span><i class="rule"></i><i class="rule"></i><i class="rule"></i></div></a><p class="meta">'+latest.stem+' / 行业日报</p><h2><a href="business.html">扫描与打印行业日报</a></h2><ul>'+''.join('<li>'+esc(b)+'</li>' for b in bullets)+'</ul><a class="read" href="business.html">阅读本期 →</a></article>'
    if lt:features+='<article class="feature"><a href="tech.html"><img class="visual" src="'+esc(img)+'" alt="最新论文作者原图；出处见论文日报" loading="eager" onerror="this.alt=&quot;原图暂未加载，请进入论文日报查看原始图片链接&quot;"></a><p class="meta">'+lt.stem.removeprefix('tech-')+' / 论文速报</p><h2><a href="tech.html">三维技术日报</a></h2><ul>'+''.join('<li>'+esc(b)+'</li>' for b in tech_bullets)+'</ul><a class="read" href="tech.html">阅读本期与原论文 →</a></article>'
    features+='</section>'
    home=hero+features+'<div class="section-head"><h2>最近收录</h2><a href="search.html">检索全部资料 →</a></div><div class="grid">'+''.join(card(r) for r in news[:6])+'</div><div class="section-head"><h2>沿着一个主题读下去</h2></div><div class="topics">'+''.join(f'<a href="search.html?q={esc(q)}">{esc(q)}</a>' for q in ['EINSTAR','Revopoint','Bambu','Creality','Mesh2CAD','3DGS','KIRI','Meshy','PICO'])+'</div><div class="section-head"><h2>行业人物与访谈</h2><a href="interviews.html">进入访谈专辑 →</a></div><p class="lede">公开访谈原文、视频入口与中文摘要，区分受访者表述和已披露事实。</p><h3><a href="interview-kiri-wang.html">王正男谈KIRI Engine与Remy：专业工具与大众记录</a></h3><p class="meta">新京报 · 2026-09-24 · 历史访谈整理</p>'
    page('index.html','首页',home)
    catalogue('search.html','搜索公开资料','按公司、型号、研究方向或问题查找已归档内容。',rs)
    catalogue('scanning.html','三维扫描','产品、软件、经营披露及公开用户反馈；每条进入原期对应章节。',[r for r in news if re.search('扫描|EINSTAR|Revopoint|MIRACO|EZ GO|Rockit|Raptor',r['text'],re.I)])
    catalogue('printing.html','三维打印','打印机、耗材、扫描到打印工作流与使用反馈。',[r for r in news if re.search('打印|切片|耗材|Bambu|拓竹',r['text'],re.I)])
    catalogue('papers.html','论文前沿','三维高斯、四维高斯、世界模型、模型补全、三维生成与Mesh2CAD。结果与开源状态以原期核实记录为准。',papers)
    catalogue('voices.html','用户的声音','公开帖子与评论的使用条件、具体体验和处理进展。',[r for r in news if r['category']=='用户声音'])
    names=[('先临三维','SHINING 3D / EinScan / EINSTAR','EINSTAR'),('知象光电','Revopoint / Revo Scan','Revopoint'),('思看科技','SCANTECH / SCANOLOGY / 3DeVOK','思看'),('创想三维','Creality / CR-Scan','创想'),('拓竹科技','Bambu Lab','拓竹'),('麒砺创新','KIRI Engine / Remy','KIRI'),('其域创新','XGRIDS / Lixel / LCC','XGRIDS'),('Tripo AI','VAST / Tripo','Tripo'),('影眸科技','Hyper3D / Rodin','Hyper3D'),('Meshy AI','Meshy','Meshy'),('PICO','VR / MR头显','PICO')]
    page('companies.html','公司索引','<div class="eyebrow">COMPANIES / 公开资料入口</div><h1>按公司查找</h1><p class="lede">进入公司相关日报、产品变化与用户反馈。资料按原始来源的日期和范围展示。</p><div class="company-grid">'+''.join(f'<article class="company"><h3><a href="search.html?q={esc(q)}">{esc(n)} ↗</a></h3><small>{esc(en)}</small></article>' for n,en,q in names)+'</div>')
    page('interviews.html','人物访谈','<div class="eyebrow">PEOPLE / 访谈专辑</div><h1>听行业人物的原话</h1><p class="lede">以公开采访为来源，保留原作者、时间与链接。文字摘要只覆盖已读取的内容。</p><section class="reading"><div class="section-head"><h2>文字访谈</h2></div><h3><a href="interview-kiri-wang.html">王正男：KIRI Engine与Remy的两条产品路径</a></h3><p class="meta">新京报 · 2026-09-24 · 记者韦英姿</p><p>专业工具的收入、大众空间记录的用户与商业化阶段。</p><a class="read" href="interview-kiri-wang.html">阅读摘要与原文 →</a><div class="section-head"><h2>YouTube访谈收藏</h2></div><h3><a href="https://www.youtube.com/watch?v=4ZEKw97zEUk">Chat with Dr. Tao about the H2C at Formnext ↗</a></h3><p>视频索引：陶冶谈H2C。当前未取得可核对的完整字幕，仅提供原视频入口，不生成逐段摘要或时间戳。</p><p class="note">视频可访问性与播放由YouTube提供，原内容版权归原频道。</p></section>')
    page('interview-kiri-wang.html','王正男谈KIRI Engine与Remy','<article class="reading"><div class="eyebrow">INTERVIEW / 历史公开访谈</div><h1>专业工具与大众记录：<br>KIRI Engine、Remy的两条路径</h1><p class="meta">原文：新京报贝壳财经 · 2026-09-24 · 记者韦英姿，编辑王进雨</p><p class="lede">以下为原采访的简要概括，数据与计划均对应采访时点。</p><section><h2>一分钟摘要</h2><ul><li>受访者表示，公司当时主要依靠面向专业用户的KIRI Engine贡献收入；Remy尚未订阅收费。</li><li>报道披露Remy用户约280万、月活近100万，来自鸿蒙生态；属于用户规模，非付费人数。</li><li>他把降低记录门槛、提升分享与使用频率作为Remy的关注点；文中提到2026年8月与影石合作。</li></ul></section><section><h2>读原文时可关注</h2><p>两条产品线的用户和商业阶段如何区别，手机与相机合作怎样扩展输入，以及三维内容如何通过现有二维社交平台分享。</p><a class="button primary" href="https://www.bjnews.com.cn/detail/1789701140129753.html">阅读新京报完整访谈 ↗</a></section><p class="note">本文为公开来源摘要，不代表受访者或本站对当前经营状态的新增披露。</p></article>')
    for tech,name,title in [(False,'archive.html','行业日报归档'),(True,'tech-archive.html','论文日报归档')]:
        paths=edition_paths(tech)
        page(name,title,f'<div class="eyebrow">ARCHIVE / 按日期阅读</div><h1>{title}</h1><ul class="archive-list">'+''.join(f'<li><time>{re.search(r"20\d\d-\d\d-\d\d",p.name).group()}</time><a href="{p.name}">{"三维技术日报" if tech else "扫描与打印行业日报"} →</a></li>' for p in paths)+'</ul>')
    page('about.html','来源与更正','<article class="reading"><h1>关于三维商业观察</h1><p>这里整理三维扫描、三维打印、软件与相关研究的公开信息。行业日报、论文速报和访谈索引彼此连接，方便读者查找原始资料。</p><section><h2>内容来源</h2><p>优先引用公司公告、财务披露、产品文档、论文和作者项目页。用户反馈保留型号、条件、日期和原帖；采访观点明确归于受访者。</p></section><section><h2>数据口径</h2><p>收入、出货、终端销售、订单、交付、累计用户与付费用户分别记录；没有披露的指标保留空缺。公司总览保留统计期，不把热度当作增长。</p></section><section><h2>更正与引用</h2><p>公开页面可修订。读者发现错误可在GitHub仓库提交Issue，并提供对应页面与原始证据。本站只概括和必要短引，原视频、图片和论文版权归原权利人。</p><a class="button" href="https://github.com/flow-specter/3d-business-daily/issues">反馈资料问题 ↗</a></section></article>')
    urls=[p.name for p in ROOT.glob('*.html')]
    (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+BASE+esc(u)+'</loc></url>' for u in sorted(urls))+'</urlset>',encoding='utf-8')
    rss=ET.Element('rss',version='2.0');channel=ET.SubElement(rss,'channel')
    for tag,text in [('title','三维商业观察'),('link',BASE),('description','行业日报与三维论文速报')]:ET.SubElement(channel,tag).text=text
    all_editions=sorted([(p,False) for p in commercial]+[(p,True) for p in technical],key=lambda x:x[0].name[-15:],reverse=True)
    for p,tech in all_editions[:30]:
        item=ET.SubElement(channel,'item');date=re.search(r'20\d\d-\d\d-\d\d',p.name).group()
        for tag,text in [('title',date+' '+('三维技术日报' if tech else '扫描与打印行业日报')),('link',BASE+p.name),('guid',BASE+p.name)]:ET.SubElement(item,tag).text=text
    ET.ElementTree(rss).write(ROOT/'feed.xml',encoding='utf-8',xml_declaration=True)
    (ROOT/'README.md').write_text('# 三维商业观察\n\n公开三维行业资料门户。\n\n- index.html：门户首页\n- business.html：最新行业日报\n- tech.html：最新技术日报\n- scanning.html / printing.html：主题索引\n- papers.html：六方向论文索引\n- interviews.html：公开人物访谈\n- companies.html / search.html：公司与全文检索\n- YYYY-MM-DD.html / tech-YYYY-MM-DD.html：可修订的日期归档\n\n新增日期HTML后运行 `python build_site.py`，更新门户、索引、RSS与站点地图。所有发布只含公开资料。\n',encoding='utf-8')
    print(json.dumps({'commercial_editions':len(commercial),'technical_editions':len(technical),'search_records':len(rs),'latest_business':latest.name,'latest_tech':lt.name if lt else None}))

if __name__=='__main__':main()
