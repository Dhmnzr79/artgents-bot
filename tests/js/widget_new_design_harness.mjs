// Appended to the existing isolated static-server test runner. All fetches are fixtures.
  let nikadentOffersCompared=0;
  for (const fixture of fixtures) {
    await page.goto(`http://127.0.0.1:${server.address().port}/`);
    await page.evaluate(async fixture => {
      const {mountWidget}=await import('/static/widget/widget.js');
      window.formRequests=[];window.fetches=[];window.askRequests=[];window.failLead=true;
      window.fetch=async (url,options={})=>{
        const address=String(url);window.fetches.push(address);
        const json=value=>new Response(JSON.stringify(value),{headers:{'Content-Type':'application/json'}});
        if(address.includes('/api/widget-catalog'))return json(fixture.catalog);
        if(address.includes('/api/booking-form'))return json(fixture.definition);
        if(address.includes('video-catalog'))return json({videos:{}});
        if(address.endsWith('/api/widget-session'))return json({messages:[]});
        if(address.endsWith('/ask/stream')&&fixture.dialogue){
          const body=JSON.parse(options.body);window.askRequests.push(body);
          const value=fixture.dialogue[body.ref||'initial'];
          if(!value)throw Error('Unpublished mock ref '+body.ref);
          return new Response('event: ui\ndata: '+JSON.stringify({...value,sid:body.sid,request_id:body.request_id})+'\n\nevent: done\ndata: {}\n\n',{headers:{'Content-Type':'text/event-stream'}});
        }
        if(address.endsWith('/lead')){
          window.formRequests.push(JSON.parse(options.body));
          if(window.failLead){window.failLead=false;throw Error('offline response lost');}
          return json({ok:true,message:'Заявка принята — подтверждённый ответ API'});
        }
        throw Error('Unexpected network call: '+address);
      };
      localStorage.clear();
      mountWidget(document.querySelector('#root'),{...fixture.config,apiBase:location.origin});
      document.querySelector('[data-clinic-dev-reset]')?.remove();
      document.querySelector('[data-clinic-launcher-open],[data-clinic-launcher]').click();
    },fixture);
    await page.evaluate(()=>document.fonts.ready);
    if(fixture.config.design==='aura'){
      const checked=await page.evaluate(async ({catalog,config,variantReplies=[]})=>{
        const {renderPriceBody}=await import('/static/widget/price_card.js');
        function compare(label,bodyParts,catalogMode){
          const root=document.createElement('div');
          renderPriceBody(root,{bodyParts,revision:1},{
            clientId:config.clientId,catalog:catalogMode,compactPrice:true,showTitle:!catalogMode,
            isDisabled:()=>false,onSelect:()=>{},getLatestRevision:()=>1,
          });
          const text=root.textContent.toLocaleLowerCase('ru');
          if(catalogMode){
            const row=bodyParts[0].price.rows[0];
            const promos=bodyParts.filter(p=>p.price_section==='promotion');
            if(root.querySelectorAll('.clinic-price-card__promotion>span').length!==promos.length ||
               root.querySelector('.clinic-price-card__promotion svg'))throw Error(label+' promotion layout');
            if(row.service_id==='prosthetics_consultation' && (promos.length || !text.includes('предварительная запись')))
              throw Error(label+' consultation repeats its own promotion or lacks booking condition');
            const stages=root.querySelectorAll('.clinic-price-card__stage-row');
            if(stages.length!==row.stages.length)throw Error(label+' payment stage count');
            row.stages.forEach((stage,index)=>{
              const line=stages[index];
              const amount=line.querySelector('strong')?.textContent;
              const timing=stage.split('. ').slice(1).join('. ');
              const note=line.nextElementSibling;
              const shownTiming=note?.tagName==='P' ? note.textContent : '';
              if(!amount||!stage.includes(' — '+amount)||shownTiming!==timing)
                throw Error(label+' missing stage amount or timing');
            });
          }
          for(const part of bodyParts){
            if(part.kind==='price_card'){
              for(const row of part.price.rows){
                const values=[row.price_display_text];
                if(part.price.presentation!=='options' && row.card_copy){
                  values.push(row.card_copy.scope,...row.card_copy.paragraphs.map(p=>p.replaceAll('**','')));
                }else{
                  values.push(row.scope_text);
                  if(part.price.presentation!=='options')values.push(...row.includes,...row.excludes,...row.condition_texts);
                }
                for(const value of values.filter(Boolean))if(!text.includes(value.toLocaleLowerCase('ru')))
                  throw Error(label+' missing '+value);
              }
            }else if(part.price_section==='promotion' && root.querySelector('.clinic-price-card--compact')){
              const copy={
                'Бесплатная консультация до 31.12.2026.':'До 31 декабря 2026 года консультация по имплантации и протезированию бесплатна.',
                'Скидка до 15% при оплате в день обращения.':'При оплате в день обращения действует скидка до 15%.',
              };
              const expected=copy[part.text]||part.text;
              if(!text.includes(expected.toLocaleLowerCase('ru')))throw Error(label+' missing promotion terms');
            }else if(part.price_owned && part.price_section && !part.text.includes('**') && !text.includes(part.text.toLocaleLowerCase('ru'))){
              throw Error(label+' missing '+part.text);
            }
          }
        }
        let count=0;
        for(const service of catalog.services){
          for(const [offer,detail] of Object.entries(service.details)){
            compare(offer,[{kind:'price_card',price:detail.price},...detail.parts],true);
            count++;
          }
        }
        variantReplies.forEach((reply,index)=>compare('chat:'+index,reply.ui.body_parts,false));
        return count;
      },fixture);
      if(fixture.config.clientId==='nikadent')nikadentOffersCompared=checked;
    }
    const shell=page.locator('[data-clinic-root]');
    if(await page.locator('[data-clinic-send] path').first().getAttribute('d')!=='m21 3-7.1 18-3.8-7.1L3 10.1 21 3Z')throw Error('Composer send is not a paper plane');
    if(await shell.getAttribute('data-design')!==fixture.config.design)throw Error('Wrong tenant theme');
    if(await page.locator('.clinic-shell__welcome-actions .clinic-msg__link').count()!==3)throw Error('Expected three start actions');
    if(await page.locator('.clinic-shell__welcome-actions .clinic-msg__link > .clinic-msg__link-icon').count()!==3)throw Error('Missing authored icons');
    const header=await page.locator('.clinic-shell__header').innerText();
    const aura=fixture.config.design==='aura';
    const assistantTab=aura?'Чат с ИИ':'ИИ-помощник';
    if(aura){
      if(!header.includes(fixture.config.botName)||!header.includes('ИИ-помощник клиники')||await page.locator('[data-clinic-header-avatar]').getAttribute('alt')!==fixture.config.onlineLabel)throw Error('Aura header');
      const buttons=await page.locator('.clinic-shell__header-actions button').evaluateAll(items=>items.map(button=>[button.offsetWidth,button.offsetHeight,getComputedStyle(button).borderRadius]));
      if(JSON.stringify(buttons)!==JSON.stringify([[44,44,'12px'],[44,44,'12px']]))throw Error('Unequal header controls '+JSON.stringify(buttons));
      const links=await page.locator('.clinic-shell__welcome-actions .clinic-msg__link').evaluateAll(items=>items.map(button=>{
        const style=getComputedStyle(button);
        return [style.borderTopWidth,style.padding,style.color,getComputedStyle(button.querySelector('.clinic-msg__link-icon')).display];
      }));
      if(links.some(link=>link.join(';')!=='1px;12px 14px;rgb(33, 35, 51);none'))throw Error('Aura link appearance '+JSON.stringify(links));
      if(!await page.locator('.clinic-shell__welcome-promo .clinic-msg__link-chevron').isVisible())throw Error('Missing promotion arrow');
      const toggle=page.getByRole('button',{name:'Тёмная тема'});
      if(await toggle.getAttribute('aria-pressed')!=='false')throw Error('Expected light appearance on mount');
      await toggle.click();
      const darkHeader=await page.locator('.clinic-shell__top').evaluate((el,brand)=>{
        const probe=document.createElement('span');
        probe.style.backgroundColor=`color-mix(in srgb,${brand} 15%,#11121c)`;
        el.append(probe);
        const matches=getComputedStyle(el).backgroundColor===getComputedStyle(probe).backgroundColor;
        probe.remove();
        return matches;
      },fixture.config.theme.brand);
      if(await toggle.getAttribute('aria-pressed')!=='true'||!darkHeader)throw Error('Dark appearance not applied');
      await toggle.click();
      if(await toggle.getAttribute('aria-pressed')!=='false')throw Error('Light appearance not restored');
      await toggle.click();
    }else if(!header.includes('Помощник клиники')||!header.includes(fixture.config.botName+' сейчас онлайн'))throw Error('Header content');
    const typography=await page.locator('.clinic-shell__welcome-text').evaluate(el=>{const s=getComputedStyle(el);return [s.fontSize,s.lineHeight,s.fontWeight,s.fontFamily];});
    if(typography[0] !== (aura?'15px':'15.5px')||typography[1] !== (aura?'22.5px':'23.25px')||typography[2]!=='400'||!typography[3].includes(aura?'Geist':'Inter'))throw Error('Dialogue typography '+typography);
    const layout=async state=>{
      if(aura){
        const toggle=page.getByRole('button',{name:'Тёмная тема'});
        for(const dark of [false,true]){
          if((await toggle.getAttribute('aria-pressed')==='true')!==dark)await toggle.click();
          await page.locator('[data-clinic-panel]').evaluate((panel,dark)=>{
            const primary=dark?'rgb(240, 242, 246)':'rgb(33, 35, 51)';
            const muted=dark?'rgb(186, 194, 206)':'rgb(104, 115, 133)';
            function check(selector,expected,pseudo=null){
              for(const el of panel.querySelectorAll(selector)){
                if(!el.getClientRects().length)continue;
                const actual=getComputedStyle(el,pseudo).color;
                if(actual!==expected)throw Error(el.className+' '+pseudo+' ink '+actual+', expected '+expected);
              }
            }
            check('[aria-selected="true"][role="tab"],.clinic-shell__welcome-text,.clinic-msg__link-text,.clinic-msg--bot,.clinic-msg--user,.clinic-list-row,.clinic-price-card__title,.clinic-price-card__amount:not(.clinic-price-card__amount--description),.clinic-booking__intro,.clinic-booking__field input',primary);
            check('[aria-selected="false"][role="tab"],.clinic-shell__role,.clinic-catalog__back,.clinic-list-row small,.clinic-list-row .clinic-price-card__caption,.clinic-price-card__promotion .clinic-price-card__detail-body,.clinic-booking__field,.clinic-booking__consent',muted);
            check('input[placeholder],textarea[placeholder]',muted,'::placeholder');
          },dark);
        }
      }
      for(const width of [320,360,390,412,440,1280]){
        await page.setViewportSize({width,height:844});
        const errors=await page.locator('[data-clinic-panel]').evaluate(panel=>{
          const bounds=panel.getBoundingClientRect(),errors=[];
          if(bounds.top<0||bounds.bottom>innerHeight+1)errors.push('vertical panel overflow');
          for(const el of panel.querySelectorAll('*')){
            const r=el.getBoundingClientRect(),s=getComputedStyle(el);
            if(!r.width||!r.height||s.display==='inline'||el instanceof SVGElement)continue;
            if(r.left<bounds.left-1||r.right>bounds.right+1)errors.push(el.className+' bounds');
            if(!el.matches('input,textarea,select')&&el.scrollWidth>el.clientWidth+2)errors.push(el.className+' text overflow');
          }
          for(const tab of panel.querySelectorAll('[role=tab]'))if(tab.clientHeight>44)errors.push('tabs wrapped');
          if(panel.closest('[data-design="aura"]')){
            for(const row of panel.querySelectorAll('.clinic-price-card__overview-row')){
              const bounds=row.getBoundingClientRect();
              if(!bounds.width)continue;
              const css=getComputedStyle(row);
              const name=row.querySelector('.clinic-price-card__overview-name').getBoundingClientRect();
              const price=row.querySelector('.clinic-price-card__amount:not(.clinic-price-card__amount--description)');
              const caption=row.querySelector('.clinic-price-card__caption')?.getBoundingClientRect();
              const arrow=row.querySelector('.clinic-price-card__row-arrow')?.getBoundingClientRect();
              if(css.borderInlineWidth!=='0px'||css.borderRadius!=='0px'||css.paddingInline!=='0px')errors.push('framed price option');
              if(arrow && (Math.abs(arrow.right-bounds.right)>1||arrow.top>=name.bottom))errors.push('option arrow position');
              if(caption && (caption.top<name.bottom-1||Math.abs(caption.left-name.left)>1))errors.push('option caption position');
              if(price){
                const amount=price.getBoundingClientRect();
                if(getComputedStyle(price).fontSize!=='14px'||amount.top>=name.bottom||amount.bottom<=name.top||
                    (caption && caption.right>amount.left)||(arrow && amount.right>arrow.left))errors.push('option price column');
              }
            }
          }
          return errors;
        });
        if(errors.length)throw Error(JSON.stringify({tenant:fixture.config.clientId,state,width,errors}));
      }
      await page.setViewportSize({width:390,height:844});
      if(process.env.WIDGET_DESIGN_SCREENSHOT_DIR){
        fs.mkdirSync(process.env.WIDGET_DESIGN_SCREENSHOT_DIR,{recursive:true});
        await page.locator('[data-clinic-panel]').screenshot({path:path.join(process.env.WIDGET_DESIGN_SCREENSHOT_DIR,`${fixture.config.clientId}-${state.replaceAll(' ','-')}.png`)});
      }
    };
    await layout('welcome');
    await page.getByRole('tab',{name:'Услуги и цены',exact:true}).click();
    const catalog=page.locator('[data-clinic-catalog-panel]');
    await catalog.locator('.clinic-catalog__row').first().waitFor();
    if(aura && await catalog.locator('.clinic-catalog__direction-copy small').count())throw Error('Direction descriptions remain');
    if(await catalog.locator('.clinic-catalog__heading').isVisible())throw Error('Duplicate root heading');
    const service=fixture.catalog.services.find(item=>item.price?.rows.length>1);
    if(!service)throw Error('Fixture lacks variants');
    await catalog.getByRole('searchbox').fill(service.name);
    const row=catalog.locator('.clinic-catalog__service').filter({hasText:service.name});
    if(await row.count()!==1)throw Error('Search service mismatch');
    const positions=await row.evaluate(el=>{
      const name=el.querySelector('strong').getBoundingClientRect(),subtitle=el.querySelector('small')?.getBoundingClientRect(),amount=el.querySelector('.clinic-catalog__row-price')?.getBoundingClientRect();
      const arrow=el.querySelector('.clinic-catalog__arrow').getBoundingClientRect();
      return {nameBottom:name.bottom,subtitleTop:subtitle?.top,subtitleRight:subtitle?.right,amountLeft:amount?.left,amountTop:amount?.top,arrowRight:arrow.right,rowRight:el.getBoundingClientRect().right};
    });
    if((aura&&positions.subtitleTop!==undefined)||(!aura&&positions.subtitleTop<positions.nameBottom)||
       (positions.subtitleRight!==undefined&&positions.amountLeft<positions.subtitleRight)||
       (positions.subtitleTop!==undefined&&positions.amountTop>=positions.subtitleTop)||
       Math.abs(positions.arrowRight-positions.rowRight)>1)throw Error('Service columns misaligned');
    await layout('service list');await row.click();
    if(aura&&(await catalog.locator('.clinic-catalog__subtitle,.clinic-price-card__overview-row .clinic-price-card__caption').count()))throw Error('Service or option descriptions remain');
    await layout('options');
    await catalog.locator('.clinic-price-card__overview-row').first().click();
    await catalog.locator('.clinic-price-card__summary').waitFor();
    if(aura){
      const details=await catalog.evaluate(panel=>{
        const summary=panel.querySelector('.clinic-price-card__summary');
        const price=summary.querySelector('.clinic-price-card__amount--single');
        const scope=summary.querySelector('.clinic-price-card__caption');
        const terms=summary.querySelector('details');
        return {
          border:getComputedStyle(summary).borderTopWidth,
          summaryBackground:getComputedStyle(summary).backgroundColor,
          compact:summary.closest('.clinic-price-card').classList.contains('clinic-price-card--compact'),
          price:price && getComputedStyle(price).fontSize,
          priceBackground:price && getComputedStyle(price).backgroundColor,
          scope:scope && getComputedStyle(scope).fontSize,
          scopeDisplay:scope && getComputedStyle(scope).display,
          disclosureCount:summary.querySelectorAll('details').length,
          termsLabel:terms?.querySelector('summary').textContent.trim(),
        };
      });
      const frameless=details.border==='0px'&&details.summaryBackground==='rgba(0, 0, 0, 0)'&&
        details.priceBackground==='rgba(0, 0, 0, 0)'&&details.scopeDisplay==='inline';
      if(!frameless||!details.compact||details.price!==typography[0]||details.scope!==typography[0]||
          details.disclosureCount>1||(details.termsLabel&&details.termsLabel!=='Сопровождение и документы')){
        throw Error('Inconsistent Aura card styling '+JSON.stringify(details));
      }
    }
    await catalog.locator('details').evaluateAll(items=>items.forEach(item=>item.open=true));
    if(await catalog.locator('.clinic-price-card__price-area .clinic-price-card__caption').count()>1)throw Error('Multiple price notes');
    await layout('detail');
    const paths=await catalog.locator('.clinic-catalog__back-icon path').getAttribute('d');
    if(paths!=='M5 12h14m-5-5 5 5-5 5')throw Error('Back arrow mismatch');
    await catalog.getByRole('button',{name:'Оставить заявку',exact:true}).click();
    await page.getByRole('tab',{name:'Запись',exact:true}).click();
    const booking=page.locator('[data-clinic-booking-panel]');
    await booking.getByLabel('Как к вам обращаться').fill('Анна');
    await booking.getByLabel('Телефон',{exact:true}).fill('+79991234567');
    await booking.getByLabel('Пожелания (необязательно)').fill('После 18:00');
    await booking.getByRole('checkbox').check();
    if(await booking.locator('select').count())throw Error('Native service picker remains');
    if(await booking.locator('h2').count())throw Error('Duplicate booking heading');
    await booking.getByRole('button',{name:'Убрать',exact:true}).click();
    await booking.locator('.clinic-booking__subject').waitFor({state:'detached'});
    if(await booking.getByLabel('Как к вам обращаться').inputValue()!=='Анна'||await booking.getByLabel('Телефон',{exact:true}).inputValue()!=='+79991234567'||await booking.getByLabel('Пожелания (необязательно)').inputValue()!=='После 18:00'||!await booking.getByRole('checkbox').isChecked())throw Error('Clear selection lost draft');
    if(await catalog.locator('.clinic-booking__subject').count())throw Error('Clear did not sync inline form');
    await layout('booking');
    await booking.getByRole('button',{name:'Отправить заявку',exact:true}).click();
    await booking.getByRole('button',{name:'Проверить отправку',exact:true}).waitFor();
    if(!await booking.getByLabel('Телефон',{exact:true}).isDisabled())throw Error('Retry body mutable');
    if(await booking.locator('.clinic-booking__success').count())throw Error('False success');
    await booking.getByRole('button',{name:'Проверить отправку',exact:true}).click();
    await booking.locator('.clinic-booking__success').waitFor();
    const requests=await page.evaluate(()=>window.formRequests);
    if(requests.length!==2||JSON.stringify(requests[0])!==JSON.stringify(requests[1]))throw Error('Retry changed payload');
    if(requests[0].selection!==null||requests[0].name!=='Анна'||requests[0].wish!=='После 18:00'||!requests[0].consent.accepted)throw Error('Cleared context/private fields not delivered');
    if(await page.evaluate(()=>window.fetches.some(url=>url.endsWith('/ask')||url.endsWith('/ask/stream'))))throw Error('Browsing/form called model');
    if(await page.evaluate(()=>JSON.stringify({...localStorage}).includes('Анна')))throw Error('Contact persisted');
    await page.getByRole('tab',{name:assistantTab,exact:true}).click();
    if(await page.locator('.clinic-shell__welcome-screen').count()!==1)throw Error('Switch changed dialogue');
    if(fixture.dialogue){
      await page.getByRole('textbox',{name:'Введите сообщение',exact:true}).fill('Сколько стоит лечение?');
      await page.getByRole('button',{name:'Отправить сообщение',exact:true}).click();
      const card=page.locator('[data-clinic-feed] .clinic-price-card');
      await card.locator('.clinic-price-card__volumes button').first().waitFor();
      await page.waitForFunction(()=>!document.querySelector('[data-clinic-feed] .clinic-price-card__volumes button').disabled);
      await layout('dialogue-overview');
      for(const [index,extent] of ['one_tooth','full_arch','unknown'].entries()){
        await card.locator('.clinic-price-card__volumes button').nth(index).click();
        await page.waitForFunction(()=>!document.querySelector('[data-clinic-feed] .clinic-price-card__volumes button').disabled);
        const ref=Object.keys(fixture.dialogue).find(key=>key.endsWith(':'+extent));
        const expected=fixture.dialogue[ref].ui.body_parts.find(part=>part.kind==='price_card');
        const amounts=await card.locator('.clinic-price-card__amount').allTextContents();
        if(JSON.stringify(amounts)!==JSON.stringify(expected.price.rows.map(row=>row.price_display_text)))throw Error('Volume prices changed '+extent);
        if(await card.count()!==1||await card.locator('.clinic-price-card__volumes button').count()!==3)throw Error('Volume appended/removed navigation');
        if(await page.locator('.clinic-msg--user').count()!==1)throw Error('Volume added user echo');
        await layout('dialogue-'+extent);
      }
      const asks=await page.evaluate(()=>window.askRequests);
      const expectedRevisions=[fixture.dialogue.initial.revision,...['one_tooth','full_arch'].map(extent=>fixture.dialogue[Object.keys(fixture.dialogue).find(key=>key.endsWith(':'+extent))].revision)];
      if(asks.length!==4||asks.slice(1).some((body,index)=>body.ui_revision!==expectedRevisions[index]))throw Error('Published volume revision lost: '+JSON.stringify(asks));
    }
  }
  if(failures.length)throw Error(failures.join('\n'));
  console.log(JSON.stringify({tenants:3,provider:0,nikadentOffersCompared}));
} finally {await browser.close();await new Promise(resolve=>server.close(resolve));}
