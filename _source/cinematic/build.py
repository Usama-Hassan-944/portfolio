from pathlib import Path
from html import escape
import json, re, os
from urllib.parse import quote
root=Path(__file__).resolve().parent
site=(root.parent.parent if root.parent.name=='_source' else root/'site')
data=json.loads((root/'content.json').read_text())
projects=data['projects']; catalog={p['slug']:p for p in projects}
base='/portfolio/'
origin='https://usama-hassan-944.github.io'
resume='resume/Usama%20Resume.pdf'
legacy='Usama-Hassan-944/portfolio-legacy'
revision='133bc75843fbfe0722748273f92eabb5ec53e592'
legacy_video={'nexus-arcade':'Nexus_Arcade','animalia':'Animalia','maze':'Maze','ball-bash':'BallBash','can-you-retire':'CanYouRetire','texas-holdem':'TexasHoldem','ophelia':'Ophelia'}
def sources(p):
    if os.getenv('PORTFOLIO_LOCAL_MEDIA')=='1':
        return [url(p['video'])]
    name=legacy_video[p['slug']]+'.mp4'
    raw=f'https://raw.githubusercontent.com/{legacy}/{revision}/public/videos/{name}'
    if p['slug'] not in {'nexus-arcade','ball-bash','texas-holdem'}:return [raw]
    return [f'https://cdn.jsdelivr.net/gh/{legacy}@{revision}/public/videos/{name}',raw]
cats={'Gameplay':('Gameplay & physics','Controls, interactions and game feel built around how players move and act.'),'Multiplayer':('Multiplayer & networking','Shared gameplay state, room flow and online and co-located interactions.'),'AI':('AI & simulation','Opponent behaviors, decision-making, navigation and persistent simulations.'),'Mixed reality':('Mixed reality & XR','Spatial gameplay that moves between the physical room and virtual spaces.'),'Procedural':('Procedural & data-driven systems','Generation and progression designed to support variation without duplicating scenes.'),'Live services':('Backend & live services','Events, player data, service integrations and persistent game state.')}
def e(s): return escape(str(s or ''),quote=True)
def url(s=''): return base+s
def txt(s): return e(s)
def route(p):return 'work/'+p['slug']+'/'
def heading(i, title, extra=''):return f'<p class="eyebrow">{i}</p><h2>{title}<span class="dot">.</span></h2>'+extra
def link(path,label,cls=''): return f'<a class="{cls}" href="{e(path)}">{label}</a>'
def local(path,label,cls=''): return link(url(path),label,cls)
def button(path,label,primary=False):return local(path,label,'button prime' if primary else 'button')
def contact():
    return '<div class="actions">'+ ''.join(link(h,l,'button') for h,l in [('mailto:'+data['email'],'Email ↗︎'),(data['linkedin'],'LinkedIn ↗︎'),(data['github'],'GitHub ↗︎'),(url(resume),'Résumé ↗︎')])+'</div>'
def img(path, alt='',cls='', priority=False):
    if not path:return ''
    return f'<img class="{cls}" src="{e(url(path))}" alt="{e(alt)}" '+('fetchpriority="high"' if priority else 'loading="lazy"')+' decoding="async">'
def thumb(p):
    return img(p.get('image'), '') if p.get('image') else f'<span class="symbol" aria-hidden="true">{e("".join(x[0] for x in re.findall(r"[A-Za-z0-9]+",p["title"])[:4]))}</span>'
def page(path,title,desc,body,nav,og=None):
    navs=[('','Home'),('work/','Collection'),('engineering/','Engineering'),('about/','About'),('#contact','Contact')]
    menu=''.join(f'<a href="{url(k)}"'+(' aria-current="page"' if nav==k else '')+f'>{l}</a>' for k,l in navs)
    canon=origin+url(path)
    ogimg= f'<meta property="og:image" content="{origin+url(og)}">' if og else ''
    html=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#141416"><title>{e(title)} | Usama Hassan</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{canon}"><meta property="og:title" content="{e(title)} | Usama Hassan"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}">{ogimg}<link rel="icon" href="{url('mark.svg')}" type="image/svg+xml"><link rel="stylesheet" href="{url('cinematic.css')}"><script src="{url('motion.js')}" defer></script><script src="{url('collection.js')}" defer></script></head><body><a class="skip" href="#main">Skip to content</a><header class="top"><div class="wide nav"><a class="mark" href="{url()}" aria-label="Usama Hassan home">UH<span class="dot">.</span></a><nav aria-label="Main navigation">{menu}</nav>{button(resume,'Résumé ↗︎')}</div></header><main id="main">{body}</main><footer><div class="wide"><p>Usama Hassan <span class="dot">/</span> Unity Game Developer</p><div>{link('mailto:'+data['email'],'Email')}{local(resume,'Résumé ↗︎')}<button data-motion-toggle hidden aria-pressed="false">Pause motion</button></div></div></footer></body></html>'''
    dir=site/path;dir.mkdir(parents=True,exist_ok=True);(dir/'index.html').write_text(html)
def chapter(scene, body, id=''):
    return f'<section class="chapter {scene}" data-scene="{scene}"'+(f' id="{id}"' if id else '')+f'><div class="wide scene-inner">{body}</div></section>'
def watch(p):
    image=p.get('image')
    if p.get('video'):
        poster=f' poster="{e(url(image))}"' if image else ''
        streams=''.join(f'<source src="{e(src)}" type="video/mp4">' for src in sources(p))
        return f'<video controls playsinline preload="metadata"{poster} aria-label="{e(p["title"])} gameplay">{streams}</video>'
    if p.get('youtube'):
        y=e(p['youtube'])
        return f'<iframe loading="lazy" title="{e(p["title"])} gameplay on YouTube" src="https://www.youtube-nocookie.com/embed/{y}" allow="fullscreen; encrypted-media; picture-in-picture" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe><p class="media-fallback">{link("https://www.youtube.com/watch?v="+y,"Watch on YouTube ↗︎")}{" · Footage by "+e(p["youtubeCredit"]) if p.get("youtubeCredit") else ""}</p>'
    if image:return img(image,p['title']+' game artwork')
    return '<div class="typemedia">'+thumb(p)+'<small>No public gameplay media</small></div>'
def bullets(p):return '<ul class="contributions">'+''.join(f'<li>{e(x)}</li>' for x in p['contributions'])+'</ul>'
def stack(p):return '<ul class="chips">'+''.join(f'<li>{e(x)}</li>' for x in p['stack'])+'</ul>'
def action(p):
    ext=p.get('external');return link(ext,p.get('externalLabel','Official project ↗︎'),'button') if ext else ''
def meta(p):return ' <span aria-hidden="true">/</span> '.join(e(p.get(k)) for k in ['platform','status','studio'] if p.get(k))
def card(p, collection=False):
    href='work/?project='+quote(p['slug'])+'#spotlight' if not collection else route(p)
    attrs=f' data-project="{e(p["slug"])}" data-tags="{e("|".join(p["tags"]))}"' if collection else ''
    return f'<a class="cover" href="{url(href)}"{attrs}><span class="cover-art">{thumb(p)}</span><span class="cover-meta"><strong>{e(p["title"])}</strong><small>{meta(p)}</small></span></a>'
def spotlight(p):
    detail=route(p)
    return f'<div class="spot-media">{watch(p)}</div><div class="spot-copy"><a href="#catalogue-title" class="spot-return accent">↑ Back to project list</a><p class="eyebrow">{meta(p)}</p><h2>{e(p["title"])}</h2><p>{e(p["summary"])}</p><details><summary>My contributions <span>{len(p["contributions"]):02d}</span></summary>{bullets(p)}</details>{stack(p)}<div class="actions">{button(detail,"Full project details ↗︎",True)}{action(p)}</div></div>'
hero_p=projects[:4]
portrait=data.get('portrait')
bio='''<p>I’m a Unity and C# game developer with 4+ years of professional experience. My work spans shipped games and prototypes on Meta Quest, PC, mobile and WebGL, from multiplayer card games to mixed-reality bowling and simulation systems that preserve a player’s progress.</p><p>I like the work where game feel meets systems design: tuning a throw or a drift, then making sure it still behaves across players, scenes and sessions. This portfolio separates what I personally built from what the wider team shipped.</p>'''
slices=''.join(f'<div class="slice slice-{i}" style="--i:{i}">{img(p.get("image"),"",priority=i==0)}</div>' for i,p in enumerate(hero_p))
body=chapter('arrival',f'''<div class="hero-art" aria-hidden="true">{slices}</div><div class="hero-ink"></div><div class="hero-copy"><p class="eyebrow">Unity Game Developer</p><h1>Usama<br>Hassan<span class="dot">.</span></h1><h2>Gameplay. Multiplayer. Mixed Reality.</h2><p class="lede">I build gameplay systems and interactive experiences across mobile, PC, WebGL and Meta Quest, with 4+ years of professional experience.</p><div class="actions">{button("work/","Explore my work →",True)}{button(resume,"View résumé ↗︎")}</div></div><a class="chapter-index" href="#in-motion">01 / The gameplay ↓</a>''')
hero=projects[0]
body+=chapter('motion',f'''<div class="chapter-head">{heading("01 / Games in motion","See it in play")}</div><div class="theater"><div class="theater-media">{watch(hero)}</div><div class="theater-label"><span>Featured gameplay</span><strong>{e(hero["title"])}</strong>{local(route(hero),"See what I built →","accent")}</div></div><dl class="metrics"><div><dt>4+</dt><dd>Years of professional experience</dd></div><div><dt>{len(projects):02d}</dt><dd>Documented projects</dd></div><div><dt>Unity / C#</dt><dd>Core expertise</dd></div></dl>''','in-motion')
body+=chapter('portrait',f'''{f'<figure class="portrait-frame">{img(portrait,"Portrait of Usama Hassan")}</figure>' if portrait else ''}<div class="bio">{heading("02 / Behind the games","A little about me")}{bio}{local("about/","More about my career →","accent")}</div>''')
body+=chapter('shelf',f'''<div class="chapter-head split"><div>{heading("03 / Selected work","The Collection")}</div>{button("work/",f"View all {len(projects)} projects →")}</div><div class="home-shelf">{''.join(card(p) for p in hero_p)}</div>''')
cap=''.join(local('engineering/#system-'+quote(k.lower().replace(' ','-')),f'<span class="node" aria-hidden="true">{i:02d}</span><span>{v[0]}</span><span>↗︎</span>','cap-link') for i,(k,v) in enumerate(cats.items(),1))
body+=chapter('engineering',f'''<div class="chapter-head">{heading("04 / What I build","Engineering capabilities")}</div><div class="cap-strip">{cap}</div>''')
body+=chapter('finale',f'''{heading("05 / Contact","Let’s build something great")}<p>Open to remote roles and international relocation.</p>{contact()}''','contact')
page('','Unity Game Developer','Gameplay, multiplayer and mixed-reality engineering across '+str(len(projects))+' projects.',body,'',hero.get('image'))
filters='<button type="button" data-filter="" aria-pressed="true">All <span>'+str(len(projects))+'</span></button>'+''.join(f'<button type="button" data-filter="{e(k)}" aria-pressed="false">{e(k)} <span>{sum(k in p["tags"] for p in projects)}</span></button>' for k in cats if any(k in p['tags'] for p in projects))
tpl=''.join(f'<template id="spot-{e(p["slug"])}">{spotlight(p)}</template>' for p in projects[1:])
body=f'''<div class="wide collection"><div class="collection-head"><div><p class="eyebrow">The Collection</p><h1>A career in games<span class="dot">.</span></h1><p>{len(projects)} games and prototypes across gameplay, multiplayer, simulation and mixed reality.</p></div><div class="view-switch" data-controls hidden aria-label="Collection view"><button type="button" data-view="library" aria-pressed="true">▦ Library</button><button type="button" data-view="exhibition" aria-pressed="false">◫ Exhibition</button></div></div><div class="collection-controls" data-controls hidden><label for="search"><span class="sr">Search projects</span><input id="search" type="search" placeholder="Search projects…" autocomplete="off"></label><div class="filters" role="group" aria-label="Filter by capability">{filters}</div></div><div class="catalog-layout" data-layout="library"><section aria-labelledby="catalogue-title" class="catalog-area"><div class="catalog-head"><h2 id="catalogue-title" tabindex="-1">All projects</h2><p id="count" aria-live="polite">{len(projects)} projects</p></div><div id="catalog" class="catalog">{''.join(card(p,True) for p in projects)}</div><p id="empty" hidden>No projects match. Try another search or clear a filter.</p></section><section class="spotlight" id="spotlight" aria-label="Selected project" tabindex="-1">{spotlight(hero)}</section></div><div id="status" class="sr" role="status"></div>{tpl}</div>'''
(site/'404.html').write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Page not found | Usama Hassan</title><meta name="viewport" content="width=device-width"><link rel="stylesheet" href="{url("cinematic.css")}"><main class="wide page-head"><p class="eyebrow">404 / Page not found</p><h1>Back to the work<span class="dot">.</span></h1>{button("work/","Browse all projects →",True)}</main></html>')
page('work/','The Collection',f'Browse all {len(projects)} documented games and prototypes by Usama Hassan.',body,'work/',hero.get('image'))
deep={'nexus-arcade':('From one room to multiple lanes',['Player joins the room','A lane is assigned from connected players','Photon Fusion synchronizes lane state'],'Lane assignment responds to the connected clients rather than assuming fixed slots.'),
'emergency-ops':('A checkout queue that survives restart',['Customer collects items','Checkout position and basket contents persist','Customers return to the queue after restart'],'Ten environments share the same gameplay core through additive Unity scenes.'),
'animalia':('Connecting interaction to an existing framework',['Player uses card-game UI','The custom CCG framework handles game rules','Photon Fusion synchronizes gameplay'],'I built the UI and interactive tutorial and integrated them with the existing card-game framework and multiplayer layer.'),
'skid-rush':('Progression driven by data',['C# data defines the level','Procedural roads, obstacles and pickups populate the run','Drift controller and AI rivals drive gameplay'],'The progression supports up to 1,000 levels without treating them as individually handcrafted GameObjects.')}
for p in projects:
    case=deep.get(p['slug'])
    flow=f'<section class="tech-flow"><p class="eyebrow">Engineering notes</p><h2>{case[0]}</h2><ol>{"".join(f"<li>{e(x)}</li>" for x in case[1])}</ol><p>{case[2]}</p></section>' if case else ''
    havevideo=p.get('video') or p.get('youtube')
    body=f'''<div class="wide dossier"><div class="page-head">{local("work/?project="+p["slug"]+"#spotlight","← Back to Collection","accent")}<p class="eyebrow">{meta(p)}</p><h1>{e(p["title"])}<span class="dot">.</span></h1><p class="lede">{e(p["summary"])}</p></div><div class="dossier-grid"><div><div class="dossier-media">{watch(p)}</div>{flow}<section><p class="eyebrow">Personal contribution</p><h2>What I built and worked on</h2>{bullets(p)}</section></div><aside><p class="eyebrow">Project record</p><dl>{''.join(f'<dt>{k.title()}</dt><dd>{e(p[k])}</dd>' for k in ("platform","status","studio") if p.get(k))}</dl><h2>Technology stack</h2>{stack(p)}{action(p)}{local("work/","Browse all projects →","accent")}</aside></div></div>'''
    page(route(p),p['title'],p['summary'],body,'work/',p.get('image'))
caps=[]
for i,(key,(title,description)) in enumerate(cats.items(),1):
    ps=[p for p in projects if key in p['tags']]
    if not ps:continue
    examples=''.join(f'<li>{local(route(p),e(p["title"]),"accent")}<p>{e(p.get("evidence",{}).get(key,p["summary"]))}</p></li>' for p in ps)
    caps.append(f'<section class="system" id="system-{key.lower().replace(" ","-")}"><div><p class="eyebrow">Discipline {i:02d}</p><h2>{title}</h2><p>{description}</p>{local("work/?filters="+quote(key),"Filter the Collection →","accent")}</div><ul>{examples}</ul></section>')
page('engineering/','Engineering','Explore the gameplay, multiplayer, AI and mixed-reality systems Usama Hassan built.',f'<div class="wide subpage"><div class="page-head"><p class="eyebrow">Engineering capabilities</p><h1>Systems behind the games<span class="dot">.</span></h1><p class="lede">Six disciplines, with project evidence for each.</p></div>{"".join(caps)}</div>','engineering/')
timeline=''.join(f'<article class="career-row"><div><p class="eyebrow">{e(c.get("dates"))}</p><h3>{e(c["studio"])}</h3><p>{e(c["role"])}</p></div><div><p>{e(c["description"])}</p><div class="actions">{"".join(local(route(catalog[s]),e(catalog[s]["title"]),"accent") for s in c["projects"] if s in catalog)}</div></div></article>' for c in data['career'])
body=f'<div class="wide subpage"><div class="page-head"><p class="eyebrow">About & career</p><h1>Usama Hassan<span class="dot">.</span></h1><p class="lede">Unity Game Developer</p></div><div class="about-intro">{img(portrait,"Portrait of Usama Hassan") if portrait else ""}<div>{bio}{contact()}</div></div><div class="timeline"><h2>Professional experience</h2>{timeline}</div></div>'+chapter('finale',heading('Contact','Let’s talk')+contact(),'contact')
page('about/','About & career','Meet Usama Hassan, Unity Game Developer, and see his professional experience.',body,'about/')
(site/'.nojekyll').touch()
paths=['','work/','engineering/','about/']+[route(p) for p in projects]
(site/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{origin+url(path)}</loc></url>' for path in paths)+'</urlset>')
