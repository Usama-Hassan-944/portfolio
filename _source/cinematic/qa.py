import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
exe='/tmp/cinematic-browser/chrome-headless-shell-linux64/chrome-headless-shell'
base=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8824/portfolio/'
projects=json.loads((root/'content.json').read_text())['projects']
routes=['','work/','engineering/','about/']+['work/'+p['slug']+'/' for p in projects]
assert len(projects)>=14
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=exe,args=['--no-sandbox'])
 for width in (320,390,768,1440):
  page=browser.new_page(viewport={'width':width,'height':850})
  errors=[]
  page.on('pageerror',lambda ex:errors.append(str(ex)))
  for route in routes:
   r=page.goto(base+route,wait_until='domcontentloaded')
   assert r.ok,(route,r.status)
   assert page.locator('h1').count()==1
   assert page.evaluate('document.documentElement.scrollWidth')<=width,(route,width)
  page.goto(base+'work/')
  assert page.locator('#catalog a:visible').count()==len(projects)
  page.locator('#search').fill('maze')
  assert page.locator('#catalog a:visible').count()==1
  page.locator('#catalog a:visible').click()
  assert page.locator('#spotlight h2').inner_text()=='Maze'
  assert 'project=maze' in page.url
  page.go_back()
  assert page.locator('#spotlight h2').inner_text()=='Nexus Arcade'
  assert page.locator('#search').input_value()=='maze'
  page.locator('#search').fill('')
  page.locator('[data-filter="Mixed reality"]').click()
  assert page.locator('#catalog a:visible').count()>=1
  page.locator('[data-filter=""]').click()
  page.locator('[data-view=exhibition]').click()
  assert page.locator('[data-layout=exhibition]').count()==1
  assert page.locator('#catalog a:visible').count()==len(projects)
  page.screenshot(path=str(root/f'exhibition-{width}.jpg'),type='jpeg')
  page.locator('[data-view=library]').click()
  page.screenshot(path=str(root/f'library-{width}.jpg'),type='jpeg')
  page.goto(base)
  page.screenshot(path=str(root/f'home-{width}.jpg'),type='jpeg')
  assert not errors,errors
  page.close()
 page=browser.new_page(viewport={'width':1440,'height':900})
 for item in [x for x in projects if x.get('video')]:
  page.goto(base+'work/'+item['slug']+'/')
  v=page.locator('video')
  print(item['slug'],v.evaluate("""async v=>{await v.play(); await new Promise(r=>setTimeout(r,280)); let playback=v.currentTime;v.currentTime=v.duration/2;await new Promise((r,j)=>{v.addEventListener('seeked',r,{once:true});setTimeout(()=>j(Error('seek timeout')),5000)});let result={playback,time:v.currentTime,duration:v.duration,w:v.videoWidth};v.pause();if(!result.w||!playback||result.time<1)throw Error(JSON.stringify(result));return result}"""),flush=True)
 page.goto(base)
 page.wait_for_function("document.documentElement.dataset.motion==='on'")
 page.evaluate("scrollTo(0,540)");page.wait_for_timeout(140)
 a=page.locator('.arrival').evaluate("x=>x.style.getPropertyValue('--progress')")
 page.evaluate("scrollTo(0,230)");page.wait_for_timeout(140)
 b=page.locator('.arrival').evaluate("x=>x.style.getPropertyValue('--progress')")
 page.evaluate("scrollTo(0,540)");page.wait_for_timeout(140)
 c=page.locator('.arrival').evaluate("x=>x.style.getPropertyValue('--progress')")
 assert a==c and a!=b,(a,b,c)
 page.emulate_media(reduced_motion='reduce');page.wait_for_timeout(140)
 assert page.locator('html').get_attribute('data-motion')!='on'
 browser.close()
print('PASS all routes, responsive widths, search, selection, filters, views, history, video play and seek, scroll restore and reduced motion')
