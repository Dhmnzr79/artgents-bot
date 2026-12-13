"""Real widget DOM with real offline-produced D2 receipts; no live provider."""
import json
import os
import subprocess
from pathlib import Path

import pytest
from tests.demo_pricebook import separate_variant

from tests.d2_ci_http import send, click
from tests.test_d2_http_contract import FakeProvider, http_env, post
from tests.test_d2_sim2_dialogues import raw, price, explanation, forbidden
from tests.test_nikadent_price_authority_offline import native, request
from tests.test_widget_catalog import admit_medical


RUNNER = r'''
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import {createRequire} from 'node:module';
const require = createRequire(import.meta.url);
let playwright;
try { playwright = require('playwright'); }
catch { playwright = require(process.env.PLAYWRIGHT_MODULE ||
  'C:/Users/denis/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'); }
const root = process.cwd();
const fixtures = JSON.parse(fs.readFileSync(process.env.CARDS_PAYLOADS, 'utf8'));
const server = http.createServer((req, res) => {
  if (req.url === '/') {
    res.setHeader('Content-Type', 'text/html; charset=utf-8');
    res.end('<html><head><meta name="viewport" content="width=device-width,initial-scale=1">' +
      '<link rel="stylesheet" href="/static/widget/widget.css"></head><body style="margin:0"><div id="root"></div></body></html>');
    return;
  }
  const filename = path.resolve(root, '.' + req.url);
  if (!filename.startsWith(path.join(root, 'static') + path.sep) || !fs.existsSync(filename)) {
    res.writeHead(404); res.end(); return;
  }
  res.setHeader('Content-Type', filename.endsWith('.js') ? 'text/javascript' :
    filename.endsWith('.css') ? 'text/css' : 'application/octet-stream');
  res.end(fs.readFileSync(filename));
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const browser = await playwright.chromium.launch({headless:true,
  args:[`--explicitly-allowed-ports=${server.address().port}`],
  executablePath: process.env.CHROME_EXECUTABLE || 'C:/Program Files/Google/Chrome/Application/chrome.exe'});
try {
  const page = await browser.newPage({viewport:{width:390, height:844}});
  const failures = [];
  page.on('pageerror', e => failures.push(e.message));
  await page.goto(`http://127.0.0.1:${server.address().port}/`);
  await page.evaluate(async fixtures => {
    const {mountWidget} = await import('/static/widget/widget.js');
    window.sent = [];
    window.failedSelectionAttempts = fixtures.responses ? 0 : 2;
    window.fetch = async (url, options) => {
      if (String(url).includes('video-catalog')) return new Response('{"videos":{}}');
      if (!String(url).endsWith('/ask/stream')) throw new Error('Unexpected request: '+url);
      const body = JSON.parse(options.body);
      window.sent.push(body);
      if (body.ref && window.failedSelectionAttempts > 0) {
        window.failedSelectionAttempts--;
        throw new TypeError('Failed to fetch');
      }
      if (body.ref) await new Promise(resolve => setTimeout(resolve,
        body.ref.endsWith('.nobel') ? 4000 : 300));
      const selected = window.returnTextSelection && body.ref ? fixtures.textSelected : fixtures.responses ? fixtures.responses[body.ref || body.q] : body.ref?.endsWith('.nobel') ? fixtures.nobel :
        body.ref?.endsWith('.implantium') ? fixtures.back : body.ref ? fixtures.selected : body.q === 'Отбеливание' ? fixtures.whitening :
        body.q === 'Цена без суммы' ? fixtures.noPublic : body.q === 'Обычный ответ' ? fixtures.plain : fixtures.first;
      const payload = {...selected, sid:body.sid || selected.sid, request_id:body.request_id};
      return new Response('event: ui\ndata: '+JSON.stringify(payload)+'\n\nevent: done\ndata: {}\n\n',
        {headers:{'content-type':'text/event-stream'}});
    };
    mountWidget(document.querySelector('#root'), {schemaVersion:1,apiBase:location.origin,
      clientId:'demo',botName:'Надежда',onlineLabel:'ИИ-консультант клиники',
      welcomeText:'Здравствуйте!',starterPrompts:[],launcherCtaLabel:'Посмотреть демо',
      launcherSubtitle:null,videoAspect:'horizontal',demoLauncher:true,launcherTeaser:false});
    document.querySelector('[data-clinic-launcher-open], [data-clinic-launcher]').click();
  }, fixtures);
  await page.evaluate(() => {
    window.streamedBubbles = 0;
    new MutationObserver(records => {
      for (const record of records) for (const node of record.addedNodes) {
        if (node.nodeType === 1 && (node.matches('[data-live-bubble]') || node.querySelector('[data-live-bubble]')))
          window.streamedBubbles++;
      }
    }).observe(document.querySelector('#root'), {childList:true,subtree:true});
  });
  const send = async q => {
    await page.locator('[data-clinic-input]').fill(q);
    await page.locator('[data-clinic-send]').click();
  };
  await send('Классическая имплантация');
  await page.locator('.clinic-price-card').waitFor();
  const cards = page.locator('.clinic-price-card');
  if (await cards.count() !== 1) throw new Error('Price duplicated');
  if (await cards.locator('.clinic-price-card__variants button').count() !== 3) throw new Error('Missing brands');
  if (!(await cards.textContent()).includes('76')) throw new Error('Missing exact price');
  if ((await page.locator('.clinic-turn .clinic-msg__body').allTextContents()).some(t => t.includes('76 200')))
    throw new Error('Duplicate prose price');
  const initialSid = fixtures.first.sid;
  const initialBodies = await page.locator('.clinic-turn:not(.clinic-turn--error)').count();
  const initialUsers = await page.locator('.clinic-msg--user').count();
  const activePrice = cards.locator('.clinic-price-card__summary .clinic-price-card__amount');
  if (await cards.locator('.clinic-price-card__title').innerText() !== 'Implantium') throw new Error('Initial detail not opened');
  const variantBack = page.getByRole('button',{name:'Все варианты',exact:true});
  const openingCalls = await page.evaluate(()=>window.sent.length);
  await variantBack.click();
  await cards.locator('[aria-current="true"]').click();
  if (await page.evaluate(()=>window.sent.length) !== openingCalls) throw new Error('Local navigation sent a request');
  await variantBack.click();
  await cards.locator('button', {hasText:'Impro'}).click();
  await page.locator('[data-clinic-err]').waitFor();
  if (!(await activePrice.innerText()).includes('76')) throw new Error('Failed request changed visible price');
  if (await cards.locator('.clinic-price-card__title').innerText() !== 'Implantium') throw new Error('Optimistic selection change');
  await page.getByRole('button', {name:'Повторить запрос',exact:true}).click();
  await page.waitForFunction(() => document.querySelector('.clinic-price-card__summary .clinic-price-card__amount').textContent.includes('85'));
  const chosen = cards.last();
  if (!(await chosen.textContent()).includes('85')) throw new Error('Chosen offer not rendered');
  if (await cards.count() !== 1 || await page.locator('.clinic-msg--user').count() !== initialUsers
      || await page.locator('.clinic-turn:not(.clinic-turn--error)').count() !== initialBodies)
    throw new Error('Tab click appended a dialogue turn');
  if (await chosen.locator('.clinic-price-card__variants button:enabled').count() !== 3) throw new Error('Variants lost after selection');
  if (!(await page.locator('#root').textContent()).includes('Адрес')) throw new Error('Independent address lost');
  // Observe every animation frame, including pending and final renders. A
  // settled final position alone misses the up/down jump reported by the owner.
  await page.waitForTimeout(600);
  await chosen.getByRole('button',{name:'Все варианты',exact:true}).click();
  await page.evaluate(() => {
    const card = document.querySelector('.clinic-price-card');
    let scroller = card.parentElement;
    while (scroller && !['auto','scroll'].includes(getComputedStyle(scroller).overflowY))
      scroller = scroller.parentElement;
    if (!scroller || scroller.scrollHeight <= scroller.clientHeight + 40)
      throw new Error('Scroll fixture has no scrollable content');
    scroller.scrollTo({top:40,behavior:'instant'});
    window.cardTopBefore = card.getBoundingClientRect().top;
    window.cardTops = [];
    window.selectionWaitingIndicators = 0;
    window.observeCardScroll = true;
    const sample = () => {
      window.cardTops.push(document.querySelector('.clinic-price-card').getBoundingClientRect().top);
      if (document.querySelector('.clinic-shell__typing-wrap.is-visible'))
        window.selectionWaitingIndicators++;
      if (window.observeCardScroll) requestAnimationFrame(sample);
    };
    requestAnimationFrame(sample);
  });
  await chosen.getByRole('group',{name:'Варианты',exact:true}).getByRole('button',{name:/Nobel/}).click();
  await page.waitForFunction(() => document.querySelector('.clinic-price-card__summary .clinic-price-card__amount').textContent.includes('101'));
  await page.waitForTimeout(600);
  const scroll = await page.evaluate(() => {
    window.observeCardScroll = false;
    return {before:window.cardTopBefore,tops:window.cardTops,
      waitingIndicators:window.selectionWaitingIndicators};
  });
  if (scroll.tops.length < 10 || scroll.tops.some(top => Math.abs(top-scroll.before)>1))
    throw new Error('Brand switch moved card viewport: '+JSON.stringify(scroll));
  if (scroll.waitingIndicators)
    throw new Error('Brand switch displayed a waiting indicator');
  await chosen.getByRole('button',{name:'Все варианты',exact:true}).click();
  await chosen.locator('button', {hasText:'Implantium'}).click();
  await page.waitForFunction(() => document.querySelector('.clinic-price-card__summary .clinic-price-card__amount').textContent.includes('76'));
  const sent = await page.evaluate(() => window.sent);
  if (sent.length !== 6 || sent[1].ref !== 'price_select:classic.one_tooth.impro'
      || sent[1].ui_revision !== fixtures.first.revision || sent[1].q !== '' || sent[1].sid !== initialSid)
    throw new Error('UI authority or session lost: '+JSON.stringify(sent));
  if (JSON.stringify(sent[1]) !== JSON.stringify(sent[2]) || JSON.stringify(sent[1]) !== JSON.stringify(sent[3]))
    throw new Error('Retry did not preserve exact request');
  if (sent[4].ui_revision !== fixtures.selected.revision || sent[5].ui_revision !== fixtures.nobel.revision
      || sent.slice(1).some(body => body.priceMessage || body.userEcho || body.sid !== initialSid || body.q !== ''))
    throw new Error('Selection binding leaked or revision did not advance');
  if (await cards.count() !== 1 || await page.locator('.clinic-msg--user').count() !== initialUsers)
    throw new Error('Repeated switching duplicated card or user bubble');
  for (const width of [390,360]) {
    await page.setViewportSize({width,height:844});
    const measurements = await chosen.evaluate(el => {
      const text = el.querySelector('.clinic-price-card__condition');
      return {body:getComputedStyle(el).fontSize,note:getComputedStyle(text).fontSize,
        overflow:el.scrollWidth>el.clientWidth+1};
    });
    if (measurements.body !== '16px' || measurements.note !== '14px' || measurements.overflow)
      throw new Error('Small font or overflow: '+JSON.stringify(measurements));
  }
  await page.setViewportSize({width:390,height:844});
  await chosen.scrollIntoViewIfNeeded();
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({path:process.env.CARDS_SCREENSHOT,fullPage:true});
  await send('Отбеливание');
  await page.waitForFunction(() => document.querySelectorAll('.clinic-price-card').length === 2);
  if (await cards.first().locator('button:enabled').count() !== 3) throw new Error('Historical tabs unavailable');
  const whitening = cards.last();
  if (!(await whitening.textContent()).includes('от 18')) throw new Error('From qualifier missing');
  if (await whitening.locator('button').count()) throw new Error('Invented brand choice');
  if (await page.evaluate(() => window.streamedBubbles) !== 0)
    throw new Error('Numeric card was preceded by transient typed prose');
  await send('Цена без суммы');
  await page.waitForFunction(() => document.querySelector('#root').textContent.includes('Стоимость определяют после осмотра.') &&
    !document.querySelector('[data-live-bubble]'));
  if (await cards.count() !== 2) throw new Error('Text-only price created a card');
  if (await page.locator('.clinic-msg--bot').last().locator('.clinic-price-card__amount').count())
    throw new Error('Approved description has numeric price styling');
  const previousStreams = await page.evaluate(() => window.streamedBubbles);
  await send('Обычный ответ');
  await page.waitForFunction(n => window.streamedBubbles > n, previousStreams);
  await page.waitForFunction(() => !document.querySelector('[data-live-bubble]') &&
    document.querySelector('#root').textContent.includes('Обычный текстовый ответ сохраняет постепенное появление текста.'));
  if (await cards.count() !== 2) throw new Error('Ordinary prose created a card');
  await page.evaluate(() => { window.returnTextSelection = true; });
  await cards.first().getByRole('button',{name:'Все варианты',exact:true}).click();
  await cards.first().locator('button', {hasText:'Nobel Biocare'}).click();
  await page.waitForFunction(() => document.querySelector('.clinic-msg--bot:last-child')?.textContent.includes('Стоимость Nobel определяют после осмотра.') ||
    [...document.querySelectorAll('.clinic-msg--bot')].at(-1)?.textContent.includes('Стоимость Nobel определяют после осмотра.'));
  if (await cards.count() !== 2 || await page.locator('[data-clinic-err]').count())
    throw new Error('Accepted text selection created an error or an empty card');
  if (failures.length) throw new Error(failures.join('\n'));
  console.log(JSON.stringify({passed:true,widths:[390,360],provider:0}));
} finally { await browser.close(); await new Promise(r=>server.close(r)); }
'''


@pytest.mark.parametrize("tenant,service,count", [
    ("nikadent", "removable_dentures", 4),
    ("demo", "classic", 3),
    ("demo_medical", "thyroid_ultrasound", 2),
])
def test_variant_list_returns_from_detail_in_browser(http_env, monkeypatch, tmp_path, tenant, service, count):
    if tenant == "demo_medical":
        admit_medical(http_env, monkeypatch)
    client, _, use, _ = http_env
    native(use, request(service))
    sid = "variant-list"
    first = send(client, client_id=tenant, sid=sid, request_id="first", q="Какие варианты и цены?")
    part = next(part for part in first["ui"]["body_parts"] if part["kind"] == "price_card")
    assert len(part["price"]["rows"]) == count
    ref = part["choices"][-1]["reply_id"]
    chosen = click(client, first, ref, request_id="chosen", client_id=tenant, sid=sid)
    next_ref = part["choices"][0]["reply_id"]
    next_choice = click(client, chosen, next_ref, request_id="next", client_id=tenant, sid=sid)
    config = client.get("/api/widget-config", query_string={"client_id": tenant}).get_json()
    payloads = tmp_path / "variant-list.json"
    payloads.write_text(json.dumps(dict(config=config, first=first, chosen=chosen, ref=ref,
                                       next_ref=next_ref, next_choice=next_choice, count=count)), encoding="utf-8")
    runner = RUNNER.split("  await page.evaluate(async fixtures => {", 1)[0] + r'''
  await page.setViewportSize({width:320,height:844});
  await page.evaluate(async fixtures => {
    const {mountWidget}=await import('/static/widget/widget.js');
    window.sent=[];
    window.fetch=async (url,options={})=>{
      if(!String(url).endsWith('/ask/stream')) return Response.json({});
      const body=JSON.parse(options.body);
      window.sent.push(body);
      const result=body.ref===fixtures.next_ref?fixtures.next_choice:body.ref?fixtures.chosen:fixtures.first;
      const payload={...result,sid:body.sid||result.sid,request_id:body.request_id};
      return new Response('event: ui\ndata: '+JSON.stringify(payload)+'\n\nevent: done\ndata: {}\n\n',
        {headers:{'Content-Type':'text/event-stream'}});
    };
    mountWidget(document.querySelector('#root'),{...fixtures.config,apiBase:location.origin});
    document.querySelector('[data-clinic-launcher-open],[data-clinic-launcher]').click();
  },fixtures);
  await page.locator('[data-clinic-input]').fill('Какие варианты и цены?');
  await page.locator('[data-clinic-send]').click();
  const card=page.locator('.clinic-price-card');
  const selectedOffer=fixtures.ref.slice('price_select:'.length);
  await card.locator(`[data-price-offer-id="${selectedOffer}"]`).click();
  const back=card.getByRole('button',{name:'Все варианты',exact:true});
  await back.click();
  const group=card.getByRole('group',{name:'Варианты',exact:true});
  if(await group.getByRole('button').count()!==fixtures.count)throw Error('Missing variants');
  if(await group.locator('.clinic-price-card__amount').count()!==fixtures.count)throw Error('Missing previously published prices');
  if(await card.locator('.clinic-price-card__summary').isVisible())throw Error('Detail still shown');
  if(await group.getByRole('button').evaluateAll(buttons=>buttons.some(b=>b.scrollWidth>b.clientWidth)))throw Error('Overflow at 320 px');
  if(await page.evaluate(()=>window.sent.length)!==2)throw Error('Returning to list sent a request');
  await group.locator('[aria-current="true"]').click();
  if(!await card.locator('.clinic-price-card__summary').isVisible())throw Error('Selected detail not restored');
  if(await page.evaluate(()=>window.sent.length)!==2||await card.count()!==1)throw Error('Local navigation changed dialogue');
  await back.click();
  await group.getByRole('button').first().click();
  await back.click();
  if(await group.locator('.clinic-price-card__amount').count()!==fixtures.count)throw Error('Repeated selection lost prices');
  const sent=await page.evaluate(()=>window.sent);
  if(sent.length!==3||sent[2].ref!==fixtures.next_ref||sent[2].ui_revision!==fixtures.chosen.revision)throw Error('Lost selection revision');
  if(failures.length)throw Error(failures.join('\n'));
} finally { await browser.close(); await new Promise(resolve=>server.close(resolve)); }
'''
    result = subprocess.run(["node", "--input-type=module", "-"], input=runner,
                            cwd=Path(__file__).resolve().parents[1],
                            env={**os.environ, "CARDS_PAYLOADS": str(payloads)},
                            text=True, encoding="utf-8", capture_output=True, timeout=70)
    assert result.returncode == 0, result.stdout + result.stderr


def test_real_card_fonts_selection_and_session_in_browser(http_env, tmp_path):
    client, _, use, tmp = http_env
    fake = use(FakeProvider(raw(price("classic", "service"),
        {"kind":"contact","request_id":"r2","contact_fields":["contact_address"]})))
    first = post(client, q="Классическая имплантация").get_json()
    fake.generate = forbidden
    selected_response = post(client, request_id="selected", q="",
        ref="price_select:classic.one_tooth.impro", ui_revision=first["revision"])
    assert selected_response.status_code == 200
    nobel = post(client, request_id="nobel", q="", ref="price_select:classic.one_tooth.nobel",
                 ui_revision=selected_response.get_json()["revision"])
    assert nobel.status_code == 200
    back = post(client, request_id="back", q="", ref="price_select:classic.one_tooth.implantium",
                ui_revision=nobel.get_json()["revision"])
    assert back.status_code == 200
    fake.generate = FakeProvider.generate.__get__(fake)
    fake.raw = raw(price("professional_whitening", "service"))
    whitening = post(client, request_id="white", q="Отбеливание").get_json()
    filename = tmp / "clients/demo/target_response/pricebook/services/professional_whitening.default.json"
    offer = json.loads(filename.read_text(encoding="utf-8"))
    offer["price"] = {"mode":"no_public_price","approved_text":"Стоимость определяют после осмотра."}
    filename.write_text(json.dumps(offer,ensure_ascii=False),encoding="utf-8")
    no_public_response = post(client, sid="no-public-card", request_id="no-public", q="Отбеливание")
    assert no_public_response.status_code == 200
    fake.raw = raw(explanation("Обычный текстовый ответ сохраняет постепенное появление текста."))
    plain = post(client, sid="no-public-card", request_id="plain", q="Обычный ответ").get_json()
    # Isolated active brand without a published number remains an authenticated
    # exact offer; its accepted selection must render text without a UI error.
    nobel_path = separate_variant(tmp / "clients/demo/target_response/pricebook/services", "classic.one_tooth.nobel")
    nobel_offer = json.loads(nobel_path.read_text(encoding="utf-8"))
    nobel_offer["price"] = {"mode":"no_public_price", "approved_text":"Стоимость Nobel определяют после осмотра."}
    nobel_path.write_text(json.dumps(nobel_offer,ensure_ascii=False),encoding="utf-8")
    fake.raw = raw(price("classic", "service"))
    text_source = post(client, sid="text-selection", request_id="source").get_json()
    fake.generate = forbidden
    text_selected = post(client, sid="text-selection", request_id="text-selection", q="",
        ref="price_select:classic.one_tooth.nobel", ui_revision=text_source["revision"])
    assert text_selected.status_code == 200
    assert not any(p["kind"] == "price_card" for p in text_selected.get_json()["ui"]["body_parts"])
    payloads = tmp_path / "payloads.json"
    payloads.write_text(json.dumps({"first":first,"selected":selected_response.get_json(),
                                   "nobel":nobel.get_json(),"back":back.get_json(),
                                   "whitening":whitening,"noPublic":no_public_response.get_json(),
                                   "plain":plain,"textSelected":text_selected.get_json()},ensure_ascii=False),encoding="utf-8")
    screenshot = os.environ.get("D2_CARDS_SCREENSHOT", str(tmp_path / "price-cards.png"))
    env = {**os.environ, "CARDS_PAYLOADS":str(payloads), "CARDS_SCREENSHOT":screenshot}
    result = subprocess.run(["node", "--input-type=module", "-"], input=RUNNER,
        cwd=Path(__file__).resolve().parents[1], env=env, text=True,encoding="utf-8",
        capture_output=True,timeout=80,check=False)
    assert result.returncode == 0, result.stdout + result.stderr
    assert '"passed":true' in result.stdout
    assert len(fake.inputs) == 5


def test_overview_same_card_navigation_and_unknown_volume_in_browser(http_env, tmp_path):
    client, _, use, _ = http_env
    fake = use(FakeProvider(raw(price())))
    first = post(client, q="Обзор").get_json()
    fake.generate = forbidden
    jaw = post(client, request_id="jaw", q="", ref="volume:implantation:full_arch",
               ui_revision=first["revision"]).get_json()
    selected = post(client, request_id="service", q="", ref="price_select:all_on_6.jaw.implantium",
                    ui_revision=jaw["revision"]).get_json()
    unknown = post(client, request_id="unknown", q="", ref="volume:implantation:unknown",
                   ui_revision=first["revision"]).get_json()
    assert unknown["revision"] > selected["revision"] and not unknown["ui"]["body_parts"]
    responses = {"Обзор":first, "volume:implantation:full_arch":jaw,
                 "price_select:all_on_6.jaw.implantium":selected, "volume:implantation:unknown":unknown}
    payloads = tmp_path / "overview-payloads.json"
    payloads.write_text(json.dumps({"responses":responses},ensure_ascii=False),encoding="utf-8")
    # Reuse only the common isolated widget/API bootstrap, not the brand scenario.
    runner = RUNNER.split("  await send('Классическая имплантация');", 1)[0] + r'''
  await send('Обзор');
  const cards = page.locator('.clinic-price-card');
  await cards.waitFor();
  if (await page.locator('.clinic-msg__volume-chip').count()) throw new Error('Duplicate external volume controls');
  if (await cards.locator('.clinic-price-card__volumes button').count() !== 3) throw new Error('Missing volume navigation');
  const originalIntro = fixtures.responses['Обзор'].ui.body_parts.filter(p=>p.kind==='text' && p.price_owned).map(p=>p.text);
  await cards.locator('.clinic-price-card__volumes button').nth(1).click();
  await page.waitForFunction(() => document.querySelector('.clinic-price-card')?.textContent.includes('All-on-6') &&
    document.querySelectorAll('.clinic-price-card__services button').length === 2);
  await cards.locator('.clinic-price-card__services button', {hasText:'All-on-6'}).click();
  await page.waitForFunction(() => document.querySelectorAll('.clinic-price-card__variants button').length === 3);
  if (await cards.count() !== 1) throw new Error('Navigation appended card');
  for (const intro of originalIntro) {
    if ((await page.locator('.clinic-msg__body').allTextContents()).includes(intro)) throw new Error('Stale overview introduction');
  }
  if (!(await cards.locator('details').count())) throw new Error('Missing authored accordions');
  const calls = await page.evaluate(()=>window.sent.length);
  await cards.locator('details summary').first().click();
  if (await page.evaluate(()=>window.sent.length) !== calls) throw new Error('Accordion sent request');
  await cards.locator('.clinic-price-card__volumes button').nth(2).click();
  await page.waitForFunction(() => document.querySelectorAll('.clinic-msg--bot').length === 2 &&
    !document.querySelector('[data-live-bubble]'));
  if (!(await page.locator('.clinic-msg--bot').last().textContent()).includes(fixtures.responses['volume:implantation:unknown'].answer))
    throw new Error('Authored clarification changed');
  if (await cards.count() !== 1 || await page.locator('[data-clinic-err]').count()) throw new Error('Accepted clarification became error');
  if (await page.locator('.clinic-msg--bot').count() !== 2) throw new Error('Clarification not published once');
  const sent = await page.evaluate(()=>window.sent);
  if (sent[3].ui_revision !== fixtures.responses['Обзор'].revision) throw new Error('Lost original volume revision');
  if (failures.length) throw new Error(failures.join('\n'));
  console.log(JSON.stringify({passed:true,provider:0}));
} finally { await browser.close(); await new Promise(r=>server.close(r)); }
'''
    result = subprocess.run(["node","--input-type=module","-"],input=runner,
        cwd=Path(__file__).resolve().parents[1],
        env={**os.environ,"CARDS_PAYLOADS":str(payloads)},text=True,encoding="utf-8",
        capture_output=True,timeout=80,check=False)
    assert result.returncode == 0, result.stdout+result.stderr
    assert '"passed":true' in result.stdout and len(fake.inputs) == 1
