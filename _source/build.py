import json
import shutil
from pathlib import Path
from html import escape as E
from urllib.parse import quote
import os

HERE = Path(__file__).resolve().parent
DEST = HERE.parent / 'site'
ROOT = '/portfolio/'
VIDEO_ROOT = os.environ.get('PORTFOLIO_VIDEO_ROOT', ROOT + 'videos/')
CANON = 'https://usama-hassan-944.github.io'
RESUME = ROOT+'resume/Usama%20Resume.pdf'
LINKS = [('LinkedIn','https://www.linkedin.com/in/usama-hassan-505b3a1a4/'),('GitHub','https://github.com/Usama-Hassan-944'),('Email','mailto:usamahassan944@gmail.com')]
P = json.loads((HERE/'cases.json').read_text())
HISTORY = [
('Jan 2025 – Aug 2026','Nexus Dev Studio','Unity Game Developer','Mixed-reality gameplay, multiplayer rooms, and social features for Nexus Arcade.'),
('Jan 2024 – Sep 2024','Bleeding Edge Studio','Multiplayer Game Developer','Live championships and events, opponent AI, and AWS-backed client integration for Thunder Horse Racing.'),
('Jan 2023 – Dec 2023','Crosshair Technology / RIFT Games','Game Developer','Multiplayer architecture and onboarding for Animalia; gameplay and AI for Maze.'),
('Jan 2022 – Dec 2022','Geniteam Solutions','Software Engineer','Competitive multiplayer prototypes and AI decision-making for turn-based strategy.')]
MORE = [
('Thunder Horse Racing','Studio work','Live championships and events, opponent AI, and AWS-backed integration for multiplayer racing.',''),
('Maze','Studio work','Customized a Puppet Master controller and built enemy AI using NavMesh and line-of-sight checks.','Maze.mp4'),
('Texas Holdem','Additional work','Co-developed synchronized table state, turn-based betting, and room management for up to six players.','TexasHoldem.mp4'),
('Ophelia','Additional work','Co-developed a first-person mystery with an inventory and clue-based progression.','Ophelia.mp4'),
('Ball Bash','Independent / freelance','Co-developed touch drawing and runtime meshes that redirect physics-driven balls.','BallBash.mp4'),
('Can You Retire?','Independent / freelance','Co-developed a six-player WebGL board game with private rooms, chat, and persistent sessions.','CanYouRetire.mp4')]
TECH = [
('Gameplay','Unity, C#, physics controllers, AI state machines, procedural generation'),
('Multiplayer','Photon Fusion, Photon PUN 2, Netcode for GameObjects, Unity Multiplay'),
('Mixed reality','Meta Quest, Meta XR SDK, MR Utility Kit, spatial anchors'),
('Architecture & services','Zenject, UniRx, Addressables, PlayFab, Firebase, AWS')]
def path(s):
    if s.startswith('/videos/'): return VIDEO_ROOT + quote(s.removeprefix('/videos/'))
    return ROOT + quote(s.lstrip('/'),safe='/')
def url(p): return ROOT+'work/'+p['slug']+'/'
def link(h,t,cls='',more=''): return f'<a class="{cls}" href="{E(h)}"{more}>{E(t)}</a>'
def download(label): return link(RESUME,label,'button',' download="Usama Hassan - Unity Developer Resume.pdf"')
def pic(p,hero=False):
    src=p.get('poster',p['image'])
    alt=p.get('posterAlt',p['alt'])
    return f'<img src="{path(src)}" alt="{E(alt)}" {"fetchpriority=high" if hero else "loading=lazy"} decoding="async">'
def layout(title,desc,loc,content,home=False):
    side = f'<div class="side"><a class="monogram" href="{ROOT}" aria-label="Usama Hassan home"><span>UH</span><span>.</span></a><nav aria-label="Portfolio"><a href="{ROOT}#projects"><b>01</b> Work</a><a href="{ROOT}#experience" class="desktop-nav"><b>02</b> Experience</a><a href="{ROOT}#more-work" class="desktop-nav"><b>03</b> Archive</a><a href="{ROOT}#contact">Contact</a></nav>{download("Résumé")}</div>'
    footer = f'<footer id="contact"><p class="eyebrow">Contact</p><h2>Usama Hassan</h2><p>Open to remote roles and international relocation.</p><div class="links">{"".join(link(h,t+"","text-link") for t,h in LINKS)}{download("Download résumé")}</div></footer>'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{CANON}{loc}"><meta name="theme-color" content="#f4f5f8"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{CANON}{loc}"><meta property="og:image" content="{CANON}{path(P[0]['poster'])}"><link rel="icon" href="{ROOT}portfolio-icon.svg" type="image/svg+xml"><link rel="stylesheet" href="{ROOT}portfolio.css"></head><body class="{'home' if home else 'case'}"><a class="skip" href="#main">Skip to content</a><header>{side}</header><main id="main">{content}{footer}</main></body></html>'''
def feature(p, idx):
    return f'''<article class="feature" id="{p['slug']}"><span class="feature-number">{idx:02}</span><div class="feature-title"><h3>{link(url(p),p['name'])}</h3><p class="platform">{E(p['platform'])}{' · Released' if p['platform']=='iOS' else ''}</p></div><p class="feature-proof">{E(p['cardProof'])}</p>{link(url(p),'Read case study →','text-link feature-action',f' aria-label="Read {E(p["name"])} case study"')}</article>'''
def section(kicker,title,id):
    return f'<div class="section-head"><p class="eyebrow">{E(kicker)}</p><h2 id="{id}">{E(title)}</h2></div>'
def home():
    lead=P[0]
    intro=f'''<section class="intro" id="about" aria-labelledby="name"><p class="eyebrow"><span class="status"></span> Portfolio / Gameplay engineering</p><h1 id="name">Usama Hassan</h1><p class="headline">Unity Game Developer</p><p class="lede">4+ years building gameplay, multiplayer, and mixed reality in Unity and C#.</p><p class="availability">Open to remote roles and international relocation.</p><div class="links"><a class="button primary" href="#projects">See my work ↓</a>{download("Download résumé")}</div></section>'''
    showcase=f'''<div id="projects" class="showcase-label"><p class="eyebrow">01 / Featured project</p><a class="text-link quiet" href="#projects-title">Project index ↓</a></div><figure class="showcase"><a href="{url(lead)}" class="showcase-image" aria-label="Read Nexus Arcade case study">{pic(lead, True)}<span class="figure-tag">META QUEST · GAMEPLAY FRAME</span></a><figcaption><div><p class="eyebrow">Meta Quest · Released</p><h2>Nexus Arcade</h2><p>{E(lead['cardProof'])}</p></div><div class="links">{link(url(lead),'Read case study →','button primary')}{link(url(lead)+'#gameplay','Watch gameplay','text-link')}</div></figcaption></figure>'''
    work=f'''<section aria-labelledby="projects-title">{section('Project index / 02–04','Selected work','projects-title')}<div class="features">{''.join(feature(p,i) for i,p in enumerate(P[1:],2))}</div></section>'''
    more=f'''<section id="more-work" aria-labelledby="more-title">{section('03 / Archive','Additional work','more-title')}<div class="index">{''.join(f'<details><summary><strong>{E(n)}</strong><span>{E(k)}</span></summary><p>{E(d)}</p>{link(path("/videos/"+v),"Open gameplay video","text-link") if v else ""}</details>' for n,k,d,v in MORE)}</div></section>'''
    history=f'''<section id="experience" aria-labelledby="experience-title">{section('02 / Work history','Experience','experience-title')}<div class="history">{''.join(f'<article><p class="time">{E(d)}</p><div><h3>{E(n)}</h3><p class="role">{E(r)}</p><p>{E(t)}</p></div></article>' for d,n,r,t in HISTORY)}</div></section>'''
    tech=f'''<section id="skills" aria-labelledby="skills-title">{section('04 / Technical skills','Tools and systems','skills-title')}<dl class="tech">{''.join(f'<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>' for k,v in TECH)}</dl></section>'''
    return layout('Usama Hassan | Unity Game Developer','Unity gameplay, multiplayer and mixed-reality engineering. See what Usama Hassan built and shipped for Meta Quest, PC and iOS.',ROOT,intro+showcase+work+f'<div class="home-columns">{history}{more}</div>'+tech,True)
def case(p, idx):
    intro=f'''<section class="intro case-intro"><a class="text-link quiet" href="{ROOT}#projects">← Back to work</a><p class="eyebrow">Project {idx:02} / {E(p['platform'])} / {E(p['kind'])}</p><h1>{E(p['name'])}</h1><p class="headline">{E(p['tagline'])}</p><p class="lede">{E(p['intro'])}</p><div class="links">{link("#gameplay","Watch gameplay ↓","button primary") if p.get('video') else ""}{link(p['proof'],p['proofLabel']+'','button')}</div></section>'''
    if p.get('video'):
        media=f'''<figure class="case-media" id="gameplay"><video controls playsinline preload="none" poster="{path(p.get('poster',p['image']))}" aria-label="{E(p['name'])} gameplay"><source src="{path(p['video'])}" type="video/mp4"></video><figcaption>Gameplay footage • {E(p['name'])}. {link(path(p['video']),'Open video','text-link')}</figcaption></figure>'''
    else: media=f'<figure class="case-media artwork">{pic(p,True)}<figcaption>Game artwork • {E(p["name"])}</figcaption></figure>'
    role=f'''<aside class="case-rail" aria-label="Project facts"><p class="eyebrow">Field notes / {idx:02}</p><dl><div><dt>Platform</dt><dd>{E(p['platform'])}</dd></div><div><dt>My role</dt><dd>{E(p['role'])}</dd></div>{f"<div><dt>Studio</dt><dd>{E(p['studio'])}</dd></div>" if p.get('studio') else ''}<div><dt>Stack</dt><dd>{E(' · '.join(p['stack']))}</dd></div></dl>{link(p['proof'],p['proofLabel'],'text-link')}</aside>'''
    if p['slug']=='emergency-ops':
        diagram='''<div class="restore" aria-label="Conceptual illustration of state restoration"><p class="eyebrow">State restoration / schematic, not gameplay</p><div><div><strong>Before restart</strong><p>Customer queue positions and basket contents are saved.</p></div><div><strong>After restart</strong><p>Each customer returns to the same queue position with the same basket contents.</p></div></div></div>'''
    elif p['slug']=='animalia':
        diagram=''
    else:
        diagram=f'''<div class="system-flow"><p class="eyebrow">System flow</p><ol class="flow">{''.join(f'<li>{E(step)}</li>' for step in p['flow'])}</ol></div>'''
    engineering=f'''<div class="challenge"><p class="eyebrow">The engineering challenge</p><h2>The constraint</h2><p>{E(p['overview'])}</p></div>{diagram}<section class="case-work"><h2>What I built</h2><div class="history engineering">{''.join(f'<article><p class="time">{i:02}</p><div><h3>{E(e["title"])}</h3><p>{E(e["body"])}</p></div></article>' for i,e in enumerate(p['engineering'],1))}</div><ul class="facts">{''.join(f'<li>{E(s)}</li>' for s in p['facts'])}</ul></section>'''
    related=f'''<section aria-labelledby="other"><h2 id="other">Other case studies</h2><div class="index related">{''.join(link(url(other),other['name']+' →','text-link') for other in P if other != p)}</div></section>'''
    return layout(p['name']+' | Usama Hassan',p['cardProof'],url(p),intro+f'<div class="case-dossier">{role}<div class="case-reading"><div class="outcome"><p class="eyebrow">Technical outcome</p><p>{E(p.get('outcome',p['cardProof']))}</p></div><div class="evidence">{media}<div class="contributions"><p class="eyebrow">Built by me</p><ul>{''.join(f'<li>{E(item["title"])}</li>' for item in p['engineering'])}</ul></div></div>{engineering}{related}</div></div>')
def save(name,data):
    p=DEST/name; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(data,encoding='utf-8')
save(Path('index.html'),home())
for idx,p in enumerate(P,1): save(Path('work')/p['slug']/'index.html',case(p,idx))
save(Path('portfolio.css'),(HERE/'portfolio.css').read_text())
save(Path('.nojekyll'),'')
save(Path('portfolio-icon.svg'),'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="9" fill="#2549b9"/><text x="32" y="40" text-anchor="middle" fill="white" font-family="sans-serif" font-size="25" font-weight="bold">UH</text></svg>')

save(Path("sitemap.xml"),'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{CANON}{u}</loc></url>' for u in [ROOT]+[url(p) for p in P])+'</urlset>')
save(Path("404.html"),layout("Page not found | Usama Hassan","Go back to the portfolio.",ROOT,'<section class="intro"><h1>Page not found</h1><p><a class="text-link" href="/portfolio/">Back to the portfolio →</a></p></section>'))
shutil.copytree(HERE.parent / "media", DEST, dirs_exist_ok=True)
shutil.copyfile(DEST / "resume/Usama Resume.pdf", DEST / "resume/Usama_Hassan_Resume_1.pdf")
