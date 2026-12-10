#!/usr/bin/env python3
"""Offline DOM integration test, using real Chromium without navigation/network.
In-memory Storage replaces browser persistence. Native bridge and actual URL navigation are not tested.
All stations, levels, languages, solution paths, sample retry/skip paths and dashboard.
CHROMIUM_PATH=/usr/bin/chromium python tools/dom-test.py
"""
from pathlib import Path
import os, re, json, sys
from playwright.sync_api import sync_playwright
WWW = Path(__file__).resolve().parents[1] / 'www'
with sync_playwright() as p:
    browser = p.chromium.launch(**({'executable_path':os.environ['CHROMIUM_PATH']} if os.environ.get('CHROMIUM_PATH') else {}))
    page = browser.new_page(viewport={'width':390,'height':844})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.on('console',lambda m: errors.append(m.text) if m.type=='error' else None)
    page.set_content('<meta name="viewport" content="width=device-width, initial-scale=1"><div id="app" class="app"></div><div id="sheet-root"></div><div id="toast" class="toast"></div>')
    page.add_style_tag(content=(WWW/'css/app.css').read_text())
    page.add_script_tag(content="""for(const name of ['localStorage','sessionStorage']) { const m=new Map(); Object.defineProperty(window,name,{value:{getItem:k=>m.has(k)?m.get(k):null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k),clear:()=>m.clear()}}); }""")
    scripts = re.findall(r'<script src="([^"]+)"', (WWW/'index.html').read_text())
    for script in scripts:
        if script == 'vendor/native.js': continue
        page.add_script_tag(content=(WWW/script).read_text())
    # Test uses actual app functions with no network or native dependencies, including the production solver used for skip.
    page.evaluate("Store.setMode('free'); Store.set('sound',false); TEST.fast=true; render()")
    stations=page.evaluate('CHAPTERS.flatMap(c=>c.stations.map(s=>s.id))')
    counts={'stations':0,'rounds':0,'checks':0}; fails=[]
    for lang in ['de','en']:
        for lvl in [1,2,3]:
            results=page.evaluate('''async ({lang,lvl,stations})=>{
                setLang(lang); Store.setLevel(lvl);
                const results=[]; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
                for(const sid of stations){
                    const entry={sid,rounds:0,fail:null};
                    try {
                        if(leaveCurrent) leaveCurrent(); TEST.solver=null; TEST.skip=null; root.replaceChildren(stationView(findStation(sid)));
                        for(let i=0;i<80;i++){
                            if(document.querySelector('.result')) break;
                            const fb=document.getElementById('fb');
                            if(fb.classList.contains('show')){
                                if(!fb.classList.contains('ok')) throw Error('feedback: '+fb.innerText);
                                document.getElementById('fb-btn').click(); entry.rounds++; continue;
                            }
                            if(/\\bundefined\\b|\\bNaN\\b|\\[object Object\\]/.test(root.innerText)) throw Error('invalid text');
                            if(!TEST.solver || TEST.solver()===false) throw Error('solver missing/failed');
                            let elapsed=0; while(!fb.classList.contains('show')&&!document.querySelector('.result')&&elapsed<4000){await sleep(10);elapsed+=10;}
                            if(!fb.classList.contains('show')&&!document.querySelector('.result')) throw Error('no feedback');
                        }
                        if(!document.querySelector('.result')) throw Error('no result');
                        if(Store.stars(sid,lvl)!==3) throw Error('not 3 stars');
                        if(!Store.current().levelStats[sid+'@'+lvl]?.n) throw Error('missing level stats');
                    } catch(e) {entry.fail=e.message;}
                    results.push(entry);
                }
                return results;
            }''',{'lang':lang,'lvl':lvl,'stations':stations})
            for r in results:
                counts['stations']+=1;counts['rounds']+=r['rounds']; counts['checks']+=3
                if r['fail']: fails.append(f'{lang}/L{lvl}/{r["sid"]}: {r["fail"]}')
            print(f'{lang}/L{lvl}: {len(results)} Stationen, {sum(r["rounds"] for r in results)} Aufgaben, {sum(bool(r["fail"]) for r in results)} Fehler',flush=True)
    # Retry/error and solution reveal from actual button interaction, every quiz in each language/level.
    result=page.evaluate('''async ()=>{
        const failures=[];let tests=0; const pause=ms=>new Promise(r=>setTimeout(r,ms));
        for(const lang of ['de','en']) for(const lvl of [1,2,3]){
          setLang(lang);Store.setLevel(lvl);
          for(const sid of CHAPTERS.flatMap(c=>c.stations.filter(s=>s.type==='quiz').map(s=>s.id))){
            try {
              if(leaveCurrent)leaveCurrent();root.replaceChildren(stationView(findStation(sid))); const opts=[...document.querySelectorAll('.opt')];
              // Do not identify correct answer by hidden production attribute. Match the first task's known wrong label.
              const st=resolveStation(findStation(sid).st,lvl),it=st.items[0];
              if(st.shuffleItems)continue;
              const bad=it.opts.find((o,i)=>i!==it.a);const label=bad.dev?L(bad.t||DEVICES[bad.dev].n):L(bad.icon?bad.t:bad);
              const wrong=opts.find(b=>b.lastElementChild.textContent===label);if(!wrong)continue;
              wrong.click();if(!document.querySelector('#fb.show.bad'))throw Error('wrong answer accepted');
              document.querySelector('#fb-btn').click();TEST.solver();if(!document.querySelector('#fb.show.ok'))throw Error('retry failed');
              tests++;
            }catch(e){failures.push(lang+'/'+lvl+'/'+sid+': '+e.message);}
          }
        }
        if(leaveCurrent)leaveCurrent();root.replaceChildren(stationView(findStation('kr-caesar'))); const input=document.querySelector('.stage input.field');
        for(let i=0;i<4;i++){input.value='QQQQ';input.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true})); if(!document.querySelector('#fb.show.bad')){failures.push('Caesar wrong input '+i);break;}if(i<3)document.querySelector('#fb-btn').click();}
        if(document.querySelector('#fb-skip').hidden)failures.push('skip unavailable');else {document.querySelector('#fb-skip').click();if(!document.querySelector('#fb.show.skip'))failures.push('skip feedback missing');}
        tests++;
        return {tests,failures};
    }''')
    counts['checks']+=result['tests']; fails.extend(result['failures'])
    # UI dashboard and separate training, native data and QR checks performed by validate.js.
    result=page.evaluate('''()=>{if(leaveCurrent)leaveCurrent();root.replaceChildren(homeView());const a=document.querySelectorAll('.learn-tile').length;const n=document.querySelectorAll('.ch-card').length;const stars=JSON.stringify(Store.current().stars);root.replaceChildren(trainingView());let rounds=0;while(!document.querySelector('.result')&&rounds<10){TEST.solver();document.querySelector('#fb-btn').click();rounds++;}return {a,n,rounds,unchanged:stars===JSON.stringify(Store.current().stars),hiddenTest:typeof window.__test==='undefined',hiddenAnswers:!document.querySelector('[data-correct]')};}''')
    if result != {'a':3,'n':12,'rounds':5,'unchanged':True,'hiddenTest':True,'hiddenAnswers':True}:fails.append('Dashboard/training '+str(result))
    counts['checks']+=6
    # Regression: real Playwright pointer clicks, not HTMLElement.click.
    def require(condition, message):
        counts['checks'] += 1
        if not condition: raise AssertionError(message)

    page.set_default_timeout(5000)
    for width, height in [(390, 844), (1024, 1366)]:
        page.set_viewport_size({'width':width, 'height':height})
        for lang in ['de', 'en']:
            for lvl in [1, 2, 3]:
                tag=f'Sortier-Info/{width}/{lang}/L{lvl}'
                try:
                    page.evaluate("""({lang,lvl})=>{closeSheet();if(leaveCurrent)leaveCurrent();setLang(lang);Store.setLevel(lvl);root.replaceChildren(stationView(findStation('hw-io')));window.scrollTo(0,0);}""", {'lang':lang,'lvl':lvl})
                    info=page.locator('.sort-card .info-btn')
                    expected=page.evaluate("""()=>{const s=resolveStation(findStation('hw-io').st,Store.level());const it=s.items.find(x=>itemText(x)===document.querySelector('.sort-card').getAttribute('aria-label'));return {bucket:it.b,why:L(it.why)};}""")
                    locked=lambda selector: page.locator(selector).first.evaluate("el=>!!el.closest('[inert]')")
                    info.click()
                    require(expected['why'] not in page.locator('.info-sheet p').inner_text(), 'Lösung vor Antwort sichtbar')
                    page.keyboard.press('Escape')
                    page.locator('.sheet-card').wait_for(state='detached')
                    page.locator(f".bucket:not([data-b='{expected['bucket']}'])").first.click()
                    page.locator('#fb.show.bad').wait_for()
                    require(locked('.sort-card .info-btn') and locked('.bucket'), 'Fehler-Rückmeldung sperrt Aufgabe nicht')
                    page.locator('#fb-btn').click()
                    require(not locked('.bucket') and not locked('.sort-card .info-btn'), 'Wiederholen gibt Aufgabe nicht frei')
                    target=page.locator(f".bucket[data-b='{expected['bucket']}']")
                    if width == 390:
                        # Reproduce the original smoke test using an actual drag.
                        page.wait_for_timeout(300)
                        card=page.locator('.sort-card'); card.scroll_into_view_if_needed()
                        c=card.bounding_box(); t=target.bounding_box()
                        page.mouse.move(c['x']+c['width']/2,c['y']+c['height']/2);page.mouse.down()
                        page.mouse.move(c['x']+c['width']/2+8,c['y']+c['height']/2+8,steps=3)
                        page.mouse.move(t['x']+t['width']/2,t['y']+t['height']/2+26,steps=15)
                        require(target.evaluate("el=>el.classList.contains('over')"), 'Zielkiste beim Ziehen nicht markiert')
                        page.mouse.up()
                    else:
                        target.click()
                    page.locator('#fb.show.ok').wait_for()
                    require(locked('.bucket') and not locked('.sort-card .info-btn'), 'Antwortsperre oder Info-Ausnahme fehlerhaft')
                    info.click()
                    require(expected['why'] in page.locator('.info-sheet p').inner_text(), 'Einordnung nach richtiger Antwort fehlt')
                    page.keyboard.press('Escape')
                    page.locator('.sheet-card').wait_for(state='detached')
                    require(page.locator('#fb.show.ok').count()==1, 'Info schließen verliert Rückmeldung')
                    page.locator('#fb-btn').click()
                    require(not locked('.bucket') and not locked('.sort-card .info-btn'), 'Nächste Aufgabe bleibt gesperrt')
                    print(tag+': OK',flush=True)
                except Exception as e:
                    page.mouse.up()
                    fails.append(tag+': '+str(e))
    for e in errors: fails.append('Browser: '+e)
    for e in fails: print('✗',e)
    print(json.dumps({**counts,'failed':len(fails)},ensure_ascii=False),flush=True)
    browser.close();sys.exit(bool(fails))
