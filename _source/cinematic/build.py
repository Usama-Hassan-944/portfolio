from pathlib import Path
from html import escape
import json, re, os
from urllib.parse import quote
root=Path(__file__).resolve().parent
site=(root.parent.parent if root.parent.name=='_source' else root/'site')
def optional(name, fallback):
    path=root/name
    return json.loads(path.read_text()) if path.exists() else fallback
media=optional('publish-media.json',{})
showcases=optional('engineering.json',[])
expertise=json.loads((root/'expertise-groups.json').read_text())
data=json.loads((root/'content.json').read_text())
projects=data['projects']; catalog={p['slug']:p for p in projects}
base='/portfolio/'
origin='https://usama-hassan-944.github.io'
resume='resume/Usama%20Resume.pdf'
legacy='Usama-Hassan-944/portfolio-legacy'
revision='133bc75843fbfe0722748273f92eabb5ec53e592'
legacy_video={'animalia':'Animalia','maze':'Maze','ball-bash':'BallBash','can-you-retire':'CanYouRetire','texas-holdem':'TexasHoldem','ophelia':'Ophelia'}
def sources(p):
    if p['slug']=='nexus-arcade':
        silent=media.get('nexus') or next(iter(media.get('features',{}).get('nexus-arcade',[])),{})
        return [url(silent['src'])] if silent.get('src') else []
    if os.getenv('PORTFOLIO_LOCAL_MEDIA')=='1':
        return [url(p['video'])]
    name=legacy_video[p['slug']]+'.mp4'
    raw=f'https://raw.githubusercontent.com/{legacy}/{revision}/public/videos/{name}'
    if p['slug'] not in {'ball-bash','texas-holdem'}:return [raw]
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
    navs=[('','Home'),('work/','Collection'),('engineering/','Engineering'),('expertise/','Expertise'),('about/','About'),('#contact','Contact')]
    menu=''.join(f'<a href="{url(k)}"'+(' aria-current="page"' if nav==k else '')+f'>{l}</a>' for k,l in navs)
    canon=origin+url(path)
    ogimg= f'<meta property="og:image" content="{origin+url(og)}">' if og else ''
    style_rev='?v=families' if path=='expertise/' else ''
    extra_scripts=f'<script src="{url('expertise.js')}?v=families" defer></script>' if path=='expertise/' else ''
    html=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#141416"><title>{e(title)} | Usama Hassan</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{canon}"><meta property="og:title" content="{e(title)} | Usama Hassan"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}">{ogimg}<link rel="icon" href="{url('mark.svg')}" type="image/svg+xml"><link rel="stylesheet" href="{url('cinematic.css')}"><link rel="stylesheet" href="{url('motion-v2.css')}?v=3"><link rel="stylesheet" href="{url('application.css')}"><link rel="stylesheet" href="{url('expertise.css')}{style_rev}"><script src="{url('motion.js')}?v=3" defer></script>{extra_scripts}<script src="{url('collection.js')}?v=2" defer></script><script src="{url('players.js')}" defer></script></head><body><a class="skip" href="#main">Skip to content</a><header class="top"><div class="wide nav"><a class="mark" href="{url()}" aria-label="Usama Hassan home">UH<span class="dot">.</span></a><nav aria-label="Main navigation">{menu}</nav>{button(resume,'Résumé ↗︎')}</div></header><main id="main">{body}</main><footer><div class="wide"><p>Usama Hassan <span class="dot">/</span> Unity Game Developer</p><div>{link('mailto:'+data['email'],'Email')}{local(resume,'Résumé ↗︎')}<button data-motion-toggle hidden aria-pressed="false">Pause motion</button></div></div></footer></body></html>'''
    dir=site/path;dir.mkdir(parents=True,exist_ok=True);(dir/'index.html').write_text(html)
def slugify(value):
    return re.sub('[^a-z0-9]+','-',value.lower()).strip('-')

def chapter(scene, body, id=''):
    return f'<section class="chapter {scene}" data-scene="{scene}"'+(f' id="{id}"' if id else '')+f'><div class="wide scene-inner">{body}</div></section>'
def video(sources,title,poster=None,ratio=None):
    streams=''.join(f'<source src="{e(src)}" type="video/mp4">' for src in sources)
    poster_attr=f' poster="{e(url(poster))}"' if poster else ''
    style=f' style="--media-ratio:{ratio}"' if ratio else ''
    return f'<video controls playsinline preload="none"{poster_attr}{style} aria-label="{e(title)}">{streams}<p>Video playback requires a browser that supports MP4.</p></video>'
def clip_player(clip):
    return video([url(clip['src'])],clip['title'],clip.get('poster'),clip.get('ratio'))
def watch(p):
    image=p.get('image')
    streams=sources(p) if p.get('video') else []
    if streams:
        if p['slug']=='nexus-arcade':
            clip=media.get('nexus') or media.get('features',{}).get('nexus-arcade',[])[0]
            return video(streams,clip.get('title','Nexus Arcade gameplay')+' (silent)',clip.get('poster',image),clip.get('ratio'))
        return video(streams,p['title']+' gameplay',image)
    if p.get('youtube'):
        y=e(p['youtube'])
        return f'<iframe loading="lazy" title="{e(p["title"])} gameplay on YouTube" src="https://www.youtube-nocookie.com/embed/{y}" allow="fullscreen; encrypted-media; picture-in-picture" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe><p class="media-fallback">{link("https://www.youtube.com/watch?v="+y,"Watch on YouTube ↗︎")}{" · Footage by "+e(p["youtubeCredit"]) if p.get("youtubeCredit") else ""}</p>'
    if image:return img(image,p['title']+' game artwork')
    return '<div class="typemedia">'+thumb(p)+'<small>No public gameplay media</small></div>'
def bullets(p,start=0,end=None):
    items=p['contributions'][start:end]
    return '<ul class="contributions">'+''.join(f'<li>{e(x)}</li>' for x in items)+'</ul>' if items else ''
def feature_cards(p):
    items=media.get('features',{}).get(p['slug'],[])
    if not items:return ''
    body=''.join(f'<article id="{e(x["id"])}" class="feature"><h3>{e(x["title"])}</h3><p>{e(x["description"])}</p><figure>{clip_player(x)}<figcaption>{e(x.get("caption","Gameplay excerpt"))}</figcaption></figure></article>' for x in items)
    return f'<section id="features" aria-labelledby="feature-title"><p class="eyebrow">Gameplay evidence</p><h2 id="feature-title">Feature showcases</h2><div class="feature-grid">{body}</div></section>'
def notes(p):
    rows=p.get('challenges',[])
    if not rows:return ''
    return '<section class="build-notes"><p class="eyebrow">Implementation</p><h2>The hard parts</h2>'+''.join(f'<article><h3>{e(x["title"])}</h3><p>{e(x["description"])}</p></article>' for x in rows)+'</section>'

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
    remaining=len(p['contributions'])-3
    more=f'<details><summary>See {remaining} more contribution{"s" if remaining!=1 else ""}</summary>{bullets(p,3)}</details>' if remaining>0 else ''
    clips=media.get('features',{}).get(p['slug'],[])
    clip_link=local(detail+'#features',f'Explore {len(clips)} feature clip{"s" if len(clips)!=1 else ""} →','accent') if clips else ''
    return f'<div class="spot-media">{watch(p)}</div><div class="spot-copy"><a href="#catalogue-title" class="spot-return accent">↑ Back to project list</a><p class="eyebrow">{meta(p)}</p><h2>{e(p["title"])}</h2><p>{e(p["summary"])}</p><h3 class="spot-contrib-title">What I built</h3>{bullets(p,0,3)}{more}{stack(p)}<div class="actions">{button(detail,"Full project details ↗︎",True)}{action(p)}{clip_link}</div></div>'

levels=('Core expertise','Production experience','Additional familiarity')
icons={'Unity':'unity','Meta Quest & Meta XR SDK':'meta','Firebase Authentication':'firebase','Cloud Firestore':'firebase','Git & version control':'git'}
def tech_logo(name):
    logo=icons.get(name)
    if not logo:return ''
    return f'<span class="tech-logo"><img src="{url("media/tech/"+logo+".svg")}" width="17" height="17" alt="" loading="lazy"></span>'
def tech_group_id(title):return 'stack-'+slugify(title)
def tech_preview():
    highlights=[('Unity','Core Development','Unity'),('C#','Core Development','C#'),('Photon Fusion','Multiplayer & Networking','Photon Fusion'),('Meta Quest & Meta XR SDK','XR & Spatial Computing','Meta Quest'),('Firebase Authentication','Firebase Ecosystem','Firebase'),('Addressables','Software Architecture','Addressables')]
    return '<ul class="stack-preview">'+''.join(f'<li>{local("expertise/#"+tech_group_id(group),tech_logo(name)+e(label))}</li>' for name,group,label in highlights)+'</ul>'

hero_p=projects[:4]
portrait=data.get('portrait')
bio='''<p>I’m a Unity and C# game developer with 4+ years of professional experience. My work spans shipped games and prototypes on Meta Quest, PC, mobile and WebGL, from multiplayer card games to mixed-reality bowling and simulation systems that preserve a player’s progress.</p><p>I like the work where game feel meets systems design: tuning a throw or a drift, then making sure it still behaves across players, scenes and sessions. This portfolio separates what I personally built from what the wider team shipped.</p>'''
slices=''.join(f'<div class="slice slice-{i}" style="--i:{i}">{img(p.get("image"),"",priority=i==0)}</div>' for i,p in enumerate(hero_p))
body=chapter('arrival',f'''<div class="hero-art" aria-hidden="true">{slices}</div><div class="hero-ink"></div><div class="hero-copy"><p class="eyebrow">Unity Game Developer</p><h1>Usama<br>Hassan<span class="dot">.</span></h1><h2>Gameplay. Multiplayer. Mixed Reality.</h2><p class="lede">I build gameplay systems and interactive experiences across mobile, PC, WebGL and Meta Quest, with 4+ years of professional experience.</p><div class="actions">{button("work/","Explore my work →",True)}{button(resume,"View résumé ↗︎")}</div></div><a class="chapter-index" href="#in-motion">01 / The gameplay ↓</a>''')
hero=projects[0]
reel=media.get('reel')
reel_visual=clip_player(reel) if reel else watch(hero)
reel_kicker='Gameplay showreel' if reel else ('Featured gameplay' if sources(hero) else 'Featured project')
reel_title=e(reel['title'] if reel else hero['title'])
reel_caption=e(reel.get('description') if reel else '')
body+=chapter('motion',f'''<div class="chapter-head">{heading("01 / Games in motion","See it in play")}</div><div class="theater"><div class="theater-media">{reel_visual}</div><div class="theater-label"><span>{reel_kicker}</span><strong>{reel_title}</strong>{local("work/" if reel else route(hero),"Browse the projects →" if reel else "See what I built →","accent")}</div></div>{f'<p class="reel-caption">{reel_caption}</p>' if reel_caption else ''}<dl class="metrics"><div><dt>4+</dt><dd>Years of professional experience</dd></div><div><dt>{len(projects):02d}</dt><dd>Documented projects</dd></div><div><dt>Unity / C#</dt><dd>Core expertise</dd></div></dl>''','in-motion')
body+=chapter('portrait',f'''{f'<figure class="portrait-frame">{img(portrait,"Portrait of Usama Hassan")}</figure>' if portrait else ''}<div class="bio">{heading("02 / Behind the games","A little about me")}{bio}{local("about/","More about my career →","accent")}</div>''')
body+=chapter('shelf',f'''<div class="chapter-head split"><div>{heading("03 / Selected work","The Collection")}</div>{button("work/",f"View all {len(projects)} projects →")}</div><div class="home-shelf">{''.join(card(p) for p in hero_p)}</div>''')
def discipline_key(item):
    return item.get('key') or item.get('filter') or item['title']
def discipline_id(key):
    return 'system-'+re.sub('[^a-z0-9]+','-',key.lower()).strip('-')
cap=''.join(local('engineering/#'+discipline_id(k),f'<span class="node" aria-hidden="true">{i:02d}</span><span>{v[0]}</span><span>↗︎</span>','cap-link') for i,(k,v) in enumerate(cats.items(),1))
body+=chapter('engineering',f'''<div class="chapter-head">{heading("04 / What I build","Engineering capabilities")}</div><div class="cap-strip">{cap}</div>''')
body+=chapter('expertise',f'''<div class="chapter-head split"><div>{heading("05 / Production stack","Technical expertise")}</div>{button("expertise/","Explore the full stack →")}</div>{tech_preview()}''')
body+=chapter('finale',f'''{heading("06 / Contact","Let’s build something great")}<p>Open to remote roles and international relocation.</p>{contact()}''','contact')
page('','Unity Game Developer','Gameplay, multiplayer and mixed-reality engineering across '+str(len(projects))+' projects.',body,'',hero.get('image'))
filters='<button type="button" data-filter="" aria-pressed="true">All <span>'+str(len(projects))+'</span></button>'+''.join(f'<button type="button" data-filter="{e(k)}" aria-pressed="false">{e(k)} <span>{sum(k in p["tags"] for p in projects)}</span></button>' for k in cats if any(k in p['tags'] for p in projects))
tpl=''.join(f'<template id="spot-{e(p["slug"])}">{spotlight(p)}</template>' for p in projects[1:])
body=f'''<div class="wide collection"><div class="collection-head"><div><p class="eyebrow">The Collection</p><h1>A career in games<span class="dot">.</span></h1><p>{len(projects)} games and prototypes across gameplay, multiplayer, simulation and mixed reality.</p></div><div class="view-switch" data-controls hidden aria-label="Collection view"><button type="button" data-view="library" aria-pressed="true">▦ Library</button><button type="button" data-view="exhibition" aria-pressed="false">◫ Exhibition</button></div></div><div class="collection-controls" data-controls hidden><label for="search"><span class="sr">Search projects</span><input id="search" type="search" placeholder="Search projects…" autocomplete="off"></label><div class="filters" role="group" aria-label="Filter by capability">{filters}</div></div><div class="catalog-layout" data-layout="library"><section aria-labelledby="catalogue-title" class="catalog-area"><div class="catalog-head"><h2 id="catalogue-title" tabindex="-1">All projects</h2><p id="count" aria-live="polite">{len(projects)} projects</p></div><div id="catalog" class="catalog">{''.join(card(p,True) for p in projects)}</div><p id="empty" hidden>No projects match. Try another search or clear a filter.</p></section><section class="spotlight" id="spotlight" aria-label="Selected project" tabindex="0">{spotlight(hero)}</section></div><div id="status" class="sr" role="status"></div>{tpl}</div>'''
(site/'404.html').write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Page not found | Usama Hassan</title><meta name="viewport" content="width=device-width"><link rel="stylesheet" href="{url("cinematic.css")}"><main class="wide page-head"><p class="eyebrow">404 / Page not found</p><h1>Back to the work<span class="dot">.</span></h1>{button("work/","Browse all projects →",True)}</main></html>')
page('work/','The Collection',f'Browse all {len(projects)} documented games and prototypes by Usama Hassan.',body,'work/',hero.get('image'))
deep={'nexus-arcade':('From one room to multiple lanes',['Player joins the room','A lane is assigned from connected players','Photon Fusion synchronizes lane state'],'Lane assignment responds to the connected clients rather than assuming fixed slots.'),
'emergency-ops':('A checkout queue that survives restart',['Customer collects items','Checkout position and basket contents persist','Customers return to the queue after restart'],'Ten environments share the same gameplay core through additive Unity scenes.'),
'animalia':('Connecting interaction to an existing framework',['Player uses card-game UI','The custom CCG framework handles game rules','Photon Fusion synchronizes gameplay'],'I built the UI and interactive tutorial and integrated them with the existing card-game framework and multiplayer layer.'),
'skid-rush':('Progression driven by data',['C# data defines the level','Procedural roads, obstacles and pickups populate the run','Drift controller and AI rivals drive gameplay'],'The progression supports up to 1,000 levels without treating them as individually handcrafted GameObjects.')}
for p in projects:
    case=deep.get(p['slug'])
    flow=f'<section class="tech-flow"><p class="eyebrow">Engineering notes</p><h2>{case[0]}</h2><ol>{"".join(f"<li>{e(x)}</li>" for x in case[1])}</ol><p>{case[2]}</p></section>' if case else ''
    context=f'<p class="game-context"><strong>Game context.</strong> {e(p["context"])}</p>' if p.get('context') else ''
    body=f'''<div class="wide dossier"><div class="page-head">{local("work/?project="+p["slug"]+"#spotlight","← Back to Collection","accent")}<p class="eyebrow">{meta(p)}</p><h1>{e(p["title"])}<span class="dot">.</span></h1><p class="lede">{e(p["summary"])}</p></div><div class="dossier-grid"><div><div class="dossier-media">{watch(p)}</div>{context}{flow}{notes(p)}{feature_cards(p)}<section><p class="eyebrow">Personal contribution</p><h2>What I built and worked on</h2>{bullets(p)}</section></div><aside><p class="eyebrow">Project record</p><dl>{''.join(f'<dt>{k.title()}</dt><dd>{e(p[k])}</dd>' for k in ("platform","status","studio") if p.get(k))}</dl><h2>Technology stack</h2>{stack(p)}{action(p)}{local("work/","Browse all projects →","accent")}</aside></div></div>'''
    page(route(p),p['title'],p['summary'],body,'work/',p.get('image'))
caps=[]
for i,item in enumerate(showcases,1):
    f=item.get('filter')
    ex=[]
    for entry in item['entries']:
        p=catalog[entry['slug']]
        target=route(p)
        anchor=entry.get('anchor')
        if anchor and any(c['id']==anchor for c in media.get('features',{}).get(p['slug'],[])):target+='#'+anchor
        ex.append(f'<li>{local(target,e(p["title"]),"accent")}<p>{e(entry["proof"])}</p></li>')
    fl=local("work/?filters="+quote(f),"Browse this category →","accent") if f in cats else ''
    caps.append(f'<section class="system" id="{discipline_id(discipline_key(item))}"><div><p class="eyebrow">Discipline {i:02d}</p><h2>{e(item["title"])}</h2><p>{e(item["description"])}</p>{fl}</div><ul>{"".join(ex)}</ul></section>')
page('engineering/','Engineering','Evidence of the gameplay, multiplayer, AI, XR and production systems Usama Hassan built.',f'<div class="wide subpage"><div class="page-head"><p class="eyebrow">Engineering / Feature Showcase</p><h1>Systems behind the games<span class="dot">.</span></h1><p class="lede">What I built, with concrete examples from the projects.</p></div>{"".join(caps)}</div>','engineering/')

engineering_keys={
    'Gameplay & Physics':'Gameplay',
    'Multiplayer & Networking':'Multiplayer',
    'AI & Simulation':'AI',
    'XR & Spatial Computing':'Mixed reality',
    'Software Architecture':'Procedural',
    'Backend & Cloud Infrastructure':'Live services',
    'Live Operations':'Live services',
    'UI & UX Implementation':'UI, UX implementation & onboarding',
    'Lighting & Presentation':'Lighting & environment setup',
    'Optimization & Development Workflow':'Optimization & stability',
}
groups=[]; jumps=[]; total_skills=0; total_families=0
level_keys={'Core expertise':'core','Production experience':'production','Additional familiarity':'familiarity'}
family_icons={'firebase':'Firebase Authentication','source control':'Git & version control','version control':'Git & version control','spatial development':'Meta Quest & Meta XR SDK','engine and programming':'Unity'}
for category in expertise:
    group_title=category['title']
    key=tech_group_id(group_title)
    families=[]
    for family in category['groups']:
        total_families+=1
        items=[]; examples=[]
        for i,item in enumerate(family['items']):
            total_skills+=1
            name=item['name']
            level=item['level']
            aliases=' | '.join(item.get('aliases',[]))
            items.append(f'<li class="tech-tag" data-tech="{e(level)}" data-tech-ref="{i}" data-aliases="{e(aliases)}" data-strength="{level_keys[level]}"><span class="tech-mark" aria-hidden="true"></span>{e(name)}<span class="sr"> ({e(level)})</span></li>')
            if item['links']:
                evidence_links=' / '.join(local(x['href'],e(x['label']),'accent') for x in item['links'])
                examples.append(f'<li data-evidence-ref="{i}"><strong>{e(name)}</strong><p>{e(item["evidence"])}</p><p class="tech-proof">{evidence_links}</p></li>')
        title=family['title']
        lookup=title.lower()
        logo_key=next((value for prefix,value in family_icons.items() if prefix in lookup),'')
        if not logo_key:
            logo_key=next((item['name'] for item in family['items'] if item['name'] in icons),'')
        logo=tech_logo(logo_key)
        detail=f'<details class="tech-evidence"><summary>Project evidence</summary><ul>{"".join(examples)}</ul></details>' if examples else ''
        families.append(f'<li class="tech-card tech-family"><div class="tech-card-head">{logo}<h3>{e(title)}</h3></div><p>{e(family["description"])}</p><ul class="tech-tags" aria-label="Technologies and skills">{"".join(items)}</ul>{detail}</li>')
    proof=local('engineering/#'+discipline_id(engineering_keys[group_title]),'See engineering examples →','accent') if group_title in engineering_keys else ''
    jumps.append(f'<li><a href="#{key}">{e(group_title)}</a></li>')
    groups.append(f'<section class="tech-group" id="{key}" aria-labelledby="{key}-title"><div class="tech-group-head"><h2 id="{key}-title">{e(group_title)}</h2>{proof}</div><ul class="tech-grid">{"".join(families)}</ul></section>')
options=''.join(f'<option value="{e(x)}">{e(x)}</option>' for x in levels)
body=f'''<div class="wide subpage expertise-page">
<div class="page-head"><p class="eyebrow">Expertise / Production stack</p><h1>Technical expertise<span class="dot">.</span></h1>
<p class="lede">The tools and methods behind my Unity work, from gameplay and multiplayer to mixed reality and production.</p>
<p>{local('engineering/','See what I built in Engineering →','accent')}</p><ul class="tech-focus" aria-label="Core areas"><li><a href="#stack-core-development">Unity &amp; C#</a></li><li><a href="#stack-gameplay-physics">Gameplay</a></li><li><a href="#stack-multiplayer-networking">Multiplayer</a></li><li><a href="#stack-xr-spatial-computing">XR</a></li></ul>
</div>
<div class="tech-legend"><p data-strength="core"><span class="tech-mark" aria-hidden="true"></span><strong>Core expertise</strong></p><p data-strength="production"><span class="tech-mark" aria-hidden="true"></span><strong>Production experience</strong></p><p data-strength="familiarity"><span class="tech-mark" aria-hidden="true"></span><strong>Additional familiarity</strong></p></div>
<form class="tech-controls" aria-label="Filter technical expertise" hidden><label for="tech-search">Search technologies<input type="search" id="tech-search" placeholder="Try Photon Fusion, Crashlytics or Git LFS" autocomplete="off"></label><label for="tech-level"><span id="tech-level-label">Experience</span><select id="tech-level" aria-labelledby="tech-level-label"><option value="">All experience</option>{options}</select></label><button class="button" type="reset">Clear filters</button><p class="tech-count" role="status">{total_skills} skills across {total_families} technology families</p></form>
<nav class="tech-navigation" aria-labelledby="tech-jump-title"><details><summary id="tech-jump-title">Jump to a category</summary><ul>{"".join(jumps)}</ul></details></nav>
<p class="tech-empty" hidden>No matches. Try another term or clear the filters.</p>
{"".join(groups)}
</div>'''
page('expertise/','Technical expertise','Browse Usama Hassan’s Unity, C#, gameplay, multiplayer, XR and production technology experience, with project examples.',body,'expertise/')

timeline=''.join(f'<article class="career-row"><div><p class="eyebrow">{e(c.get("dates"))}</p><h3>{e(c["studio"])}</h3><p>{e(c["role"])}</p></div><div><p>{e(c["description"])}</p><div class="actions">{"".join(local(route(catalog[s]),e(catalog[s]["title"]),"accent") for s in c["projects"] if s in catalog)}</div></div></article>' for c in data['career'])
body=f'<div class="wide subpage"><div class="page-head"><p class="eyebrow">About & career</p><h1>Usama Hassan<span class="dot">.</span></h1><p class="lede">Unity Game Developer</p></div><div class="about-intro">{img(portrait,"Portrait of Usama Hassan") if portrait else ""}<div>{bio}{contact()}</div></div><div class="timeline"><h2>Professional experience</h2>{timeline}</div></div>'+chapter('finale',heading('Contact','Let’s talk')+contact(),'contact')
page('about/','About & career','Meet Usama Hassan, Unity Game Developer, and see his professional experience.',body,'about/')
(site/'.nojekyll').touch()
paths=['','work/','engineering/','expertise/','about/']+[route(p) for p in projects]
(site/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{origin+url(path)}</loc></url>' for path in paths)+'</urlset>')
