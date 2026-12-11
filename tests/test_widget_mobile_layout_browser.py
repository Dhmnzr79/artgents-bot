"""Embedded presentation: real Shadow bootstrap, bundled tenant fonts and reference tokens."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest
from tests.d2_ci_http import http_env
from tests.test_widget_catalog import admit_medical


@pytest.mark.skipif(sys.platform != 'win32', reason='Windows Chrome offline presentation proof')
@pytest.mark.parametrize('tenant', ['demo', 'demo_medical', 'nikadent'])
def test_embedded_fonts_reference_and_mobile_layout(http_env, monkeypatch, tmp_path, tenant):
    if tenant == 'demo_medical':
        admit_medical(http_env, monkeypatch)
    client = http_env[0]
    fixtures = {key: client.get(endpoint, query_string={'client_id': tenant}).get_json()
                for key, endpoint in [('config', '/api/widget-config'),
                                      ('catalog', '/api/widget-catalog'),
                                      ('definition', '/api/booking-form')]}
    # Capture real application CORS decisions. The Node fixture maps the allowed
    # loopback origin to its dynamically allocated host port, never inventing font permission.
    probe_origin = 'http://127.0.0.1:54321'
    fixtures['cors'] = {
        asset: client.get(asset, base_url=f'https://{tenant}.bot.artgents.ru',
                          headers={'Origin': probe_origin}).headers.get('Access-Control-Allow-Origin')
        for asset in ['/static/widget/embed.js',
                      '/static/fonts/inter-cyrillic-wght-normal.woff2',
                      '/static/fonts/inter-latin-wght-normal.woff2',
                      '/static/widget/fonts/Geist.ttf']}
    fixture_path = tmp_path / 'presentation.json'
    fixture_path.write_text(json.dumps(fixtures, ensure_ascii=False), encoding='utf-8')
    result = subprocess.run(['node', '--input-type=module', '-'], input=RUNNER,
                            cwd=Path(__file__).resolve().parents[1], text=True,
                            encoding='utf-8', capture_output=True, timeout=90,
                            env={**os.environ, 'LAYOUT_FIXTURES': str(fixture_path)})
    assert result.returncode == 0, result.stdout + result.stderr
    assert '"passed":true' in result.stdout


RUNNER = r'''
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url);
const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'C:/Users/denis/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root=process.cwd(),fixtures=JSON.parse(fs.readFileSync(process.env.LAYOUT_FIXTURES,'utf8'));
const tenant=fixtures.config.clientId, forbidden=[];
const server=http.createServer((req,res)=>{
  const url=new URL(req.url,'http://local');
  const policy=/\.(woff2|ttf)$/.test(url.pathname)?fixtures.cors[url.pathname]:fixtures.cors['/static/widget/embed.js'];
  if(req.headers.origin&&policy==='http://127.0.0.1:54321'){
    res.setHeader('Access-Control-Allow-Origin',req.headers.origin);
    res.setHeader('Access-Control-Allow-Methods','GET, POST, OPTIONS');
    res.setHeader('Access-Control-Allow-Headers','Content-Type');
  }
  if(req.method==='OPTIONS'){res.writeHead(204);return res.end();}
  const json=value=>{res.setHeader('Content-Type','application/json');res.end(JSON.stringify(value));};
  if(url.pathname==='/'){
    res.setHeader('Content-Type','text/html; charset=utf-8');
    return res.end('<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><body style="margin:0;min-height:2000px"><p>Host page</p></body>');
  }
  if(url.pathname==='/api/widget-config')return json(fixtures.config);
  if(url.pathname==='/api/widget-catalog')return json(fixtures.catalog);
  if(url.pathname==='/api/booking-form')return json(fixtures.definition);
  if(url.pathname==='/api/video-catalog')return json({videos:{}});
  if(url.pathname==='/api/widget-session')return json({client_id:tenant,entries:[]});
  if(url.pathname==='/api/widget-events' && req.method==='POST')return json({ok:true});
  if(req.method!=='GET'){forbidden.push(req.url);res.writeHead(400);return res.end();}
  const file=path.resolve(root,'.'+url.pathname);
  if(!file.startsWith(path.join(root,'static')+path.sep)||!fs.existsSync(file)){res.writeHead(404);return res.end();}
  res.setHeader('Content-Type',file.endsWith('.js')?'text/javascript':file.endsWith('.css')?'text/css':file.endsWith('.woff2')?'font/woff2':file.endsWith('.ttf')?'font/ttf':'application/octet-stream');
  res.end(fs.readFileSync(file));
});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const origin=`http://127.0.0.1:${server.address().port}`;
const hostServer=http.createServer((req,res)=>{
  res.setHeader('Content-Type','text/html; charset=utf-8');
  res.end('<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><body style="margin:0;min-height:2000px"><p>Host page on another origin</p></body>');
});
await new Promise(resolve=>hostServer.listen(0,'127.0.0.1',resolve));
const hostOrigin=`http://127.0.0.1:${hostServer.address().port}`;
const args=[`--explicitly-allowed-ports=${server.address().port},${hostServer.address().port}`];
if(tenant==='demo') args.push('--force-device-scale-factor=1.5');
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_EXECUTABLE || 'C:/Program Files/Google/Chrome/Application/chrome.exe',args});
try{
  const page=await browser.newPage({viewport:{width:390,height:900}}),errors=[];
  page.on('pageerror',error=>errors.push(error.message));
  await page.goto(hostOrigin);
  await page.evaluate(() => {
    document.body.style.setProperty('position','relative','important');
    document.body.style.left='2px';
    document.body.style.insetInlineStart='5px';
    document.body.style.top='7px';
    document.body.style.insetBlockStart='9px';
    document.body.style.width='96%';
    document.documentElement.style.overflowX='clip';
    document.documentElement.style.overflowY='auto';
  });
  await page.evaluate(({tenant,origin})=>{const script=document.createElement('script');script.src=origin+'/static/widget/embed.js';script.dataset.clientId=tenant;document.body.append(script);},{tenant,origin});
  await page.locator('[data-clinic-launcher-open],[data-clinic-launcher]').first().waitFor();
  const initialScroll=await page.evaluate(()=>{scrollTo(0,240.7);return scrollY;});
  await page.locator('[data-clinic-launcher-open],[data-clinic-launcher]').first().click();
  await page.getByRole('tab',{name:'Услуги и цены',exact:true}).click();
  const catalog=page.locator('[data-clinic-catalog-panel]');await catalog.locator('.clinic-catalog__row').first().waitFor();
  await page.evaluate(()=>document.fonts.ready);
  const cdp=await page.context().newCDPSession(page);await cdp.send('DOM.enable');await cdp.send('CSS.enable');
  const {nodes}=await cdp.send('DOM.getFlattenedDocument',{depth:-1,pierce:true});
  const aura=fixtures.config.design==='aura';
  const titleNode=nodes.find(node=>node.attributes?.includes(aura?'data-clinic-assistant-name':'data-clinic-header-name'));
  const {fonts}=await cdp.send('CSS.getPlatformFontsForNode',{nodeId:titleNode.nodeId});
  const family='Inter';
  if(!fonts.length||fonts.some(font=>!font.isCustomFont||!font.familyName.startsWith(family)))throw new Error('Bundled '+family+' not rendered: '+JSON.stringify(fonts));
  // Approved Aura list and the existing Orbit card, measured at 390 CSS pixels.
  const actual = await catalog.locator('.clinic-catalog__row').first().evaluate(row => {
    const panel = row.closest('[data-clinic-panel]');
    const nodes = [row, row.querySelector('strong'), row.querySelector('small'),
      panel.querySelector('.clinic-catalog__search'), panel.querySelector('.clinic-shell__tabs button')];
    return nodes.map(el => {
      const css = getComputedStyle(el);
      return [css.fontSize, css.lineHeight, css.backgroundColor, css.paddingTop, css.paddingRight, css.borderRadius];
    });
  });
  const transparent = 'rgba(0, 0, 0, 0)';
  const expected = [
    aura ? ['15.5px','23.25px',transparent,'10px','0px','0px']
      : ['15.5px','23.25px','rgb(255, 255, 255)','15px','16px','16px'],
    ['15px','21px',transparent,'0px','0px','0px'],
    ['13px','19.5px',transparent,'0px','0px','0px'],
    ['16px','22.4px',transparent,'8px','0px','0px'],
    aura ? ['14px','17.08px',transparent,'4px','4px','10px']
      : ['13px','16.9px',transparent,'8px','10px','9px'],
  ];
  if(JSON.stringify(actual)!==JSON.stringify(expected))throw new Error('Component geometry mismatch '+JSON.stringify({actual,expected}));

  async function checkPlaceholder(field) {
    const ratio = await field.evaluate(input => {
      const canvas = document.createElement('canvas');
      const ctx = canvas.getContext('2d');
      ctx.fillStyle = 'white';
      ctx.fillRect(0,0,1,1);
      const ancestors = [];
      for (let el=input; el; el=el.parentElement) ancestors.push(el);
      for (const el of ancestors.reverse()) {
        ctx.fillStyle = getComputedStyle(el).backgroundColor;
        ctx.fillRect(0,0,1,1);
      }
      function luminance() {
        const [r,g,b] = Array.from(ctx.getImageData(0,0,1,1).data).map(channel => {
          const v = channel/255;
          return v <= 0.04045 ? v/12.92 : ((v+0.055)/1.055)**2.4;
        });
        return 0.2126*r + 0.7152*g + 0.0722*b;
      }
      const bg = luminance();
      const placeholder = getComputedStyle(input,'::placeholder');
      ctx.fillStyle = placeholder.color;
      ctx.globalAlpha = Number(placeholder.opacity);
      ctx.fillRect(0,0,1,1);
      const fg = luminance();
      return (Math.max(fg,bg)+0.05)/(Math.min(fg,bg)+0.05);
    });
    if(ratio < 4.5) throw Error('Placeholder contrast '+ratio);
  }
  for(const mode of (aura ? ['light','dark'] : ['light'])) {
    if(mode === 'dark') await page.locator('.clinic-shell__theme-toggle').click();
    for(const [tab,field] of [
      ['catalog','.clinic-catalog__search'], ['assistant','.clinic-shell__textarea'],
      ['booking','.clinic-booking__field input[placeholder]'],
    ]) {
      await page.locator('[data-clinic-tab='+tab+']').click();
      await checkPlaceholder(page.locator(field+':visible').first());
    }
  }
  if(aura) await page.locator('.clinic-shell__theme-toggle').click();
  await page.locator('[data-clinic-tab=catalog]').click();
  if(process.env.THREE_TABS_SCREENSHOT_DIR){
    fs.mkdirSync(process.env.THREE_TABS_SCREENSHOT_DIR,{recursive:true});
    await page.locator('[data-clinic-panel]').screenshot({path:path.join(process.env.THREE_TABS_SCREENSHOT_DIR,tenant+'-embedded-reference-width390.png')});
  }
  for(const size of ['100%','200%'])for(const width of [320,360,390,430,1280]){
    await page.evaluate(size=>document.documentElement.style.fontSize=size,size);
    await page.setViewportSize({width,height:900});
    await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
    const border=await page.locator('[data-clinic-panel]').evaluate(panel=>getComputedStyle(panel).borderTopWidth);
    if(border!==(width<=520||!aura?'0px':'2px'))throw Error('Incorrect panel rim at '+width+': '+border);
    for(const tab of ['Услуги и цены','Запись',aura?'Чат с ИИ':'ИИ-помощник']){
      await page.getByRole('tab',{name:tab,exact:true}).click();
      const bad=await page.locator('[data-clinic-panel]').evaluate(panel=>{
        const bounds=panel.getBoundingClientRect();
        return [...panel.querySelectorAll('button,input,textarea,.clinic-catalog__row,.clinic-booking')].filter(el=>{
          const rect=el.getBoundingClientRect();return rect.width&&rect.height&&(rect.left<bounds.left-1||rect.right>bounds.right+1);
        }).map(el=>el.className);
      });
      if(aura && tab==='Чат с ИИ') {
        const button=page.locator('.clinic-shell__welcome-actions .clinic-msg__link').first();
        const padding=await button.evaluate(el=>getComputedStyle(el).paddingInlineStart);
        if(padding!=='14px')throw Error('Host font changed the widget spacing: '+padding);
      }
      if(bad.length)throw new Error(JSON.stringify({size,width,tab,bad}));
    }
  }
  await page.emulateMedia({reducedMotion:'reduce'});
  const motion=await page.locator('[data-clinic-panel]').evaluate(panel=>getComputedStyle(panel).animationName);
  if(motion!=='none')throw Error('Panel still animates with reduced motion');
  await page.evaluate(()=>document.documentElement.style.fontSize='100%');
  await page.setViewportSize({width:390,height:560});
  await page.getByRole('tab',{name:'Запись',exact:true}).click();
  const phone=page.locator('[data-clinic-booking-panel]').getByLabel('Телефон',{exact:true});
  await phone.fill('+79991234567');await phone.scrollIntoViewIfNeeded();
  const visible=await phone.evaluate(el=>{const a=el.getBoundingClientRect(),b=el.closest('[role=tabpanel]').getBoundingClientRect();return a.top>=b.top&&a.bottom<=b.bottom;});
  if(!visible)throw new Error('Active field inaccessible in shorter viewport');
  await page.evaluate(()=>document.body.style.color='teal');
  await page.locator('[data-clinic-close]').click();
  const restored=await page.evaluate(()=>[
    document.body.style.position,document.body.style.getPropertyPriority('position'),
    document.body.style.top,getComputedStyle(document.body).top,getComputedStyle(document.body).left,
    document.body.style.width,document.body.style.color,
    document.documentElement.style.overflowX,document.documentElement.style.overflowY,
  ]);
  if(JSON.stringify(restored)!==JSON.stringify(['relative','important','7px','9px','5px','96%','teal','clip','auto']))
    throw new Error('Host inline styles changed: '+JSON.stringify(restored));
  if(Math.abs(await page.evaluate(()=>window.scrollY)-initialScroll)>0.01)throw new Error('Host scroll was not restored');
  await page.locator('[data-clinic-launcher-open],[data-clinic-launcher]').first().click();
  await page.evaluate(()=>document.body.style.width='93%');
  await page.locator('[data-clinic-close]').click();
  if(await page.evaluate(()=>document.body.style.width)!=='93%')throw Error('Widget replaced a newer host style');
  // Model a keyboard that shrinks/pans the visual viewport only. Resizing the
  // whole page would also shrink the layout viewport and miss a covered input.
  const input=page.locator('[data-clinic-input]');
  for(const [width,height] of [[390,844],[844,390]]){
    await page.setViewportSize({width,height});
    await page.locator('[data-clinic-launcher-open],[data-clinic-launcher]').first().click();
    await page.locator('[data-clinic-tab=assistant]').click();
    await input.fill('Первая строка\nВторая строка\nТретья строка\nЧетвёртая строка\nПятая строка');
    const readings=await input.evaluate(async el=>{
      const viewport=window.visualViewport;
      const fullHeight=viewport.height;
      const draft=el.value;
      const send=el.form.querySelector('[data-clinic-send]');
      const results=[];
      try{
        for(const [height,top] of [[fullHeight-180,0],[fullHeight-230,0],[fullHeight-266,0],[fullHeight-230,35],[fullHeight,0]]){
          Object.defineProperty(viewport,'height',{configurable:true,value:height});
          Object.defineProperty(viewport,'offsetTop',{configurable:true,value:top});
          viewport.dispatchEvent(new Event('resize'));viewport.dispatchEvent(new Event('scroll'));
          await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
          for(const node of [el,send]){
            const r=node.getBoundingClientRect();
            const hit=node.getRootNode().elementFromPoint(r.x+r.width/2,r.bottom-2);
            if(r.top<top-1||r.bottom>top+height+1||!node.contains(hit))
              results.push({node:node.tagName,height,top,bottom:r.bottom,hit:hit?.tagName});
          }
          if(el.value!==draft||el.getRootNode().activeElement!==el)throw Error('Keyboard lost draft or focus');
        }
      }finally{
        delete viewport.height;delete viewport.offsetTop;viewport.dispatchEvent(new Event('resize'));
      }
      return results;
    });
    if(readings.length)throw Error('Keyboard covered composer at '+width+': '+JSON.stringify(readings));
    await page.locator('[data-clinic-close]').click();
  }
  if(errors.length||forbidden.length)throw new Error(JSON.stringify({errors,forbidden}));
  console.log(JSON.stringify({passed:true,fonts,provider:0}));
}finally{await browser.close();await Promise.all([new Promise(resolve=>server.close(resolve)),new Promise(resolve=>hostServer.close(resolve))]);}
'''
