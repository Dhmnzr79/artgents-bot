import { setBotAnswerBody } from "./answer_format.js";
import { createWidgetIcon } from './icons.js';

export function renderPriceBody(bubble, message, {clientId, isDisabled, onSelect, getLatestRevision, rowGroups = null, showTitle = true, catalog = false, compactPrice = false, offerIdForChoice = choice => String(choice.reply_id || "").replace(/^price_select:/, "")}) {
  let texts = [];
  let financialCard = null;
  const sections = new Map();
  const variantLists = new Map();
  let promotionCount = 0;
  const svg = (name) => {
    if(name==='arrow'||name==='wallet'||name==='gift')return createWidgetIcon(name==='gift'?'promotion':name,'clinic-price-card__icon');
    const paths = {layers:'m12 3 9 5-9 5-9-5 9-5ZM3 12l9 5 9-5M3 16l9 5 9-5',
      clock:'M12 7v5l4 2',info:'M12 11v6M12 7v1',
      gift:'M3 9h18v4H3ZM5 13v8h14v-8M12 9v12M12 9C5 9 5 3 8 3c3 0 4 6 4 6s1-6 4-6c3 0 3 6-4 6Z',
      chevron:'m9 5 7 7-7 7',arrow:'M4 12h16M14 6l6 6-6 6',extent:'m12 3 8 4.5v9L12 21l-8-4.5v-9L12 3ZM4 7.5l8 4.5 8-4.5M12 12v9'};
    const el = document.createElementNS('http://www.w3.org/2000/svg','svg');
    el.setAttribute('viewBox','0 0 24 24'); el.setAttribute('aria-hidden','true');
    el.classList.add('clinic-price-card__icon');
    if (name === 'info' || name === 'clock') {
      const circle = document.createElementNS(el.namespaceURI,'circle');
      circle.setAttribute('cx','12');circle.setAttribute('cy','12');circle.setAttribute('r','9');el.appendChild(circle);
    }
    const path = document.createElementNS(el.namespaceURI,'path');path.setAttribute('d',paths[name]);el.appendChild(path);
    return el;
  };
  const flushText = () => {
    if (!texts.length) return;
    const body = document.createElement('div');body.className='clinic-msg__body';
    setBotAnswerBody(body,texts.join('\n\n'));bubble.appendChild(body);texts=[];
  };
  const detail = (key, label, icon) => {
    if (sections.has(key)) return sections.get(key);
    const el=document.createElement('details');el.className='clinic-price-card__detail';
    el.dataset.priceSection=key;
    const summary=document.createElement('summary');summary.appendChild(svg(icon));
    const title=document.createElement('span');title.textContent=label;summary.appendChild(title);
    const arrow=svg('chevron');arrow.classList.add('clinic-price-card__chevron');summary.appendChild(arrow);
    el.appendChild(summary);financialCard.appendChild(el);sections.set(key,el);return el;
  };
  const addText = (target,text) => {
    const body=document.createElement('div');body.className='clinic-price-card__detail-body';
    setBotAnswerBody(body,text);target.appendChild(body);
  };
  // The first three disclosures share one list renderer in chat and catalog.
  const addItems = (target, lines, rich = false) => {
    let list = target.querySelector('ul.clinic-price-card__list');
    if (!list) { list=document.createElement('ul');list.className='clinic-price-card__list';target.appendChild(list); }
    for (const line of lines) {
      const content=document.createElement('div');
      if (rich) setBotAnswerBody(content,line); else content.textContent=line;
      const entries=rich ? [...content.children].flatMap(block=>
        ['UL','OL'].includes(block.tagName) ? [...block.children] : [block]) : [content];
      for (const entry of entries) {
        const li=document.createElement('li');li.append(...entry.childNodes);
        if (!li.textContent.trim()) continue;
        const walker=document.createTreeWalker(li,NodeFilter.SHOW_TEXT);
        let first;
        while ((first=walker.nextNode())) {
          if (!first.nodeValue.trim()) continue;
          first.nodeValue=first.nodeValue.replace(/^(\s*)(\p{L})/u,(_,space,letter)=>space+letter.toLocaleUpperCase('ru-RU'));
          break;
        }
        // Ignore exact repeats after presentation casing; do not infer semantic equivalence.
        if (![...list.children].some(item=>item.textContent===li.textContent))list.appendChild(li);
      }
    }
    if (!list.children.length) { sections.delete(target.dataset.priceSection);target.remove(); }
  };
  const disabled = isDisabled;
  const select = (choice, revision) => onSelect(choice, revision);
  for (const part of message.bodyParts) {
    if (part.kind==='text' && part.price_owned && part.price_section && financialCard) {
      flushText();
      if (financialCard.classList.contains('clinic-price-card--compact')) {
        appendCompactPart(financialCard, part, svg);
      } else if (part.price_section==='promotion' && promotionCount++===0) {
        const promo=document.createElement('section');promo.className='clinic-price-card__promotion';
        promo.appendChild(svg('gift'));
        const content=document.createElement('div');addText(content,part.text);promo.appendChild(content);financialCard.appendChild(promo);
      } else {
        const payment=part.price_section==='consultation';
        const section=detail(payment?'payment':'conditions',payment?'Порядок оплаты':'Условия и преимущества',payment?'clock':'info');
        if(payment)addText(section,part.text);else addItems(section,[part.text],true);
      }
      continue;
    }
    if(part.kind==='text'){texts.push(part.text);continue;}
    if(part.kind!=='price_card'||part.price?.source_client_id!==clientId)continue;
    flushText();
    const rows=part.price.rows||[];
    if(!rows.length||rows.some(row=>row.source_client_id!==clientId))continue;
    const card=document.createElement('section');card.className='clinic-price-card';
    const overview=Boolean(part.overview);
    const options=part.price.presentation==='options';
    if(options && compactPrice)card.classList.add('clinic-price-list');
    card.setAttribute('aria-label',overview?'Услуги и цены':rows[0].service_name);
    financialCard=card;sections.clear();promotionCount=0;
    if(part.overview?.volume_choices?.length){
      message.volumeNavigation={
        revision:message.revision,
        choices:part.overview.volume_choices.map(choice=>choice.candidate),
        selectedReplyId:message.volumeNavigation?.selectedReplyId,
      };
    }
    if(overview&&message.volumeNavigation?.choices.length){
      const nav=document.createElement('div');nav.className='clinic-price-card__tabs clinic-price-card__volumes';
      nav.setAttribute('role','group');nav.setAttribute('aria-label','Объём лечения');
      for(const choice of message.volumeNavigation.choices){
        const button=document.createElement('button');button.type='button';button.className='clinic-price-card__tab';
        button.textContent=choice.label;button.disabled=disabled();
        const selected=message.volumeNavigation.selectedReplyId
          || (part.overview.applied_extent ? `volume:${part.overview.topic_id}:${part.overview.applied_extent}` : null);
        button.setAttribute('aria-pressed',String(choice.reply_id===selected));
        button.addEventListener('click',()=>select(choice,message.volumeNavigation.revision));nav.appendChild(button);
      }
      card.appendChild(nav);
      if(message.volumeNavigation.selectedReplyId===`volume:${part.overview.topic_id}:unknown`){
        const hint=document.createElement('p');
        hint.className='clinic-price-card__volume-hint';
        hint.setAttribute('role','status');
        hint.textContent='Не уверены, какой вариант подходит? На консультации врач оценит состояние зубов и предложит варианты лечения с понятной стоимостью.';
        card.appendChild(hint);
      }
    }
    if(!options)card.classList.add('clinic-price-card--detail');
    if(!overview&&(showTitle||!options)){const title=document.createElement('h3');title.className='clinic-price-card__title';
      title.textContent=!options?(rows[0].variant_label||rows[0].service_name):rows[0].service_name;card.appendChild(title);}
    if(!catalog&&!options&&(part.choices||[]).length>1) variantLists.set(card,{part,row:rows[0]});
    const allChoices=[...(part.choices||[]),...(part.service_choices||[])];
    const displayRows=options&&rowGroups!==null?rowGroups.flatMap(group=>group.offer_ids.map((id,index)=>({row:rows.find(row=>row.offer_id===id),heading:index===0?group.title:null}))).filter(item=>item.row):rows.map(row=>({row,heading:null}));
    for(const {row,heading} of displayRows){
      if(heading){const label=document.createElement('h4');label.className='clinic-price-card__group-title';label.textContent=heading;card.appendChild(label);}
      const choice=allChoices.find(choice=>offerIdForChoice(choice)===row.offer_id);
      const item=document.createElement(options&&choice?'button':'div');
      item.className=options?'clinic-price-card__overview-row':'clinic-price-card__price-area';
      if(options)item.dataset.priceOfferId=row.offer_id;
      if(options && compactPrice)item.classList.add('clinic-list-row');
      if(options&&choice){item.type='button';item.disabled=disabled();item.addEventListener('click',()=>select(choice,message.revision));}
      if(options){const name=document.createElement('span');name.className='clinic-price-card__overview-name';name.textContent=overview?row.service_name:(row.variant_label||row.service_name);item.appendChild(name);}
      const amount=document.createElement(row.mode==='no_public_price'?'span':'strong');amount.className='clinic-price-card__amount';
      amount.textContent=row.price_display_text;
      if(row.mode==='no_public_price')amount.classList.add('clinic-price-card__amount--description');
      else if(!options)amount.classList.add('clinic-price-card__amount--single');
      if(!catalog||!options||row.mode!=='no_public_price')item.appendChild(amount);
      if(options&&choice){const arrow=svg('arrow');arrow.classList.add('clinic-price-card__row-arrow');item.appendChild(arrow);}
      const prose = compactPrice && !options && rows.length===1;
      const scopeText = prose && row.card_copy ? row.card_copy.scope : row.scope_text;
      if(prose){
        const title=card.querySelector('.clinic-price-card__title');
        if(title){
          item.prepend(title);
          if(row.mode!=='no_public_price')title.after(' — ');
        }
      }
      if(scopeText&&!(catalog&&options&&compactPrice)){
        const caption=document.createElement(prose?'span':'p');caption.className='clinic-price-card__caption';
        if(!options&&!compactPrice)caption.appendChild(svg('extent'));
        const scope=document.createElement('span');scope.textContent=scopeText;caption.append(scope);
        if(prose)item.append(' ');
        item.appendChild(caption);
      }
      card.appendChild(item);
    }
    bubble.appendChild(card);
    if(!options&&rows.length===1){
      const row=rows[0];
      if (compactPrice) {
        card.classList.add('clinic-price-card--compact');
        card.dataset.priceTenant=clientId;
        renderCompactBody(card,row,clientId);
        continue;
      }
      if(clientId==='demo' && row.card_copy?.paragraphs?.length){
        const section=detail('includes','Что входит в стоимость','layers');
        for(const text of row.card_copy.paragraphs)addText(section,text);
        const conditions=extraConditions(row);
        if(conditions.length)addItems(detail('conditions','Условия и преимущества','info'),conditions);
      }else{
        if(row.includes?.length)addItems(detail('includes','Что входит в стоимость','layers'),row.includes);
        if(row.excludes?.length)addItems(detail('excludes','Оплачивается отдельно','wallet'),row.excludes);
        const terms=[...new Set(row.condition_texts||[])].filter(term=>term!==row.scope_text&&!(row.excludes||[]).includes(term));
        if(terms.length)addItems(detail('conditions','Условия и преимущества','info'),terms);
      }
      if(row.stages?.length){
        const el=detail('payment','Порядок оплаты','clock');
        for(const line of row.stages){
          // Frozen stage formatter separates its heading/amount from timing with '. '.
          const separator=line.indexOf('. ');
          const body=document.createElement('div');body.className='clinic-price-card__detail-body clinic-price-card__payment-stage';
          const heading=document.createElement('strong');heading.className='clinic-price-card__stage-title';
          heading.textContent=separator<0?line:line.slice(0,separator+1);body.appendChild(heading);
          if(separator>=0){const timing=document.createElement('p');timing.textContent=line.slice(separator+2);body.appendChild(timing);}
          el.appendChild(body);
        }
      }
    }
  }
  // Commercial parts may arrive after the promotion; keep the open promo last.
  for(const card of bubble.querySelectorAll('.clinic-price-card')){
    if (!card.classList.contains('clinic-price-card--compact')) for(const key of ['includes','excludes','conditions','payment']){const section=card.querySelector(`[data-price-section="${key}"]`);if(section)card.appendChild(section);}
    const promo=card.querySelector('.clinic-price-card__promotion');if(promo)card.appendChild(promo);
    if(card.classList.contains('clinic-price-card--detail')){
      const summary=document.createElement('div');summary.className='clinic-price-card__summary';
      const disclosures=document.createElement('div');disclosures.className='clinic-price-card__sections';
      for(const child of [...card.children]){
        if(child.classList.contains('clinic-price-card__detail'))disclosures.append(child);
        else if(!child.classList.contains('clinic-price-card__promotion'))summary.append(child);
      }
      card.prepend(summary);
      if(disclosures.children.length)summary.after(disclosures);
    }
    const variants=variantLists.get(card);
    if(variants){
      const {part,row}=variants;
      const content=[...card.children];
      const list=document.createElement('div');
      list.className='clinic-price-card__variants';
      if(compactPrice)list.classList.add('clinic-price-list');
      list.setAttribute('role','group');
      list.setAttribute('aria-label','Варианты');
      list.hidden=true;
      const back=document.createElement('button');
      back.type='button';
      back.className='clinic-catalog__back clinic-price-card__variants-back';
      const backLabel=document.createTextNode('Все варианты');
      back.append(createWidgetIcon('arrow','clinic-catalog__back-icon','left'),backLabel);
      back.setAttribute('aria-expanded','false');
      const setListVisible=visible=>{
        list.hidden=!visible;
        backLabel.textContent=visible?'К выбранному варианту':'Все варианты';
        back.setAttribute('aria-expanded',String(visible));
        for(const child of content) child.hidden=visible;
        if(visible) (list.querySelector('[aria-current="true"]:enabled')||list.querySelector('button:enabled'))?.focus();
        else back.focus();
      };
      for(const choice of part.choices){
        const id=offerIdForChoice(choice);
        const active=id===row.offer_id;
        const displayed=active ? row : part.variantRows?.find(item=>item.offer_id===id && item.source_client_id===clientId);
        const button=document.createElement('button');
        button.type='button';
        button.className='clinic-price-card__overview-row';
        if(compactPrice)button.classList.add('clinic-list-row');
        button.disabled=!(active && message.revision===getLatestRevision()) && disabled();
        if(active) button.setAttribute('aria-current','true');
        const name=document.createElement('span');
        name.className='clinic-price-card__overview-name';
        name.textContent=displayed?.variant_label||choice.label;
        button.append(name);
        if(displayed?.scope_text){
          const caption=document.createElement('span');
          caption.className='clinic-price-card__caption';
          caption.textContent=displayed.scope_text;
          button.append(caption);
        }
        if(displayed){
          const amount=document.createElement(displayed.mode==='no_public_price'?'span':'strong');
          amount.className='clinic-price-card__amount';
          if(compactPrice && displayed.mode==='no_public_price')amount.classList.add('clinic-price-card__amount--description');
          amount.textContent=displayed.price_display_text;
          button.append(amount);
        }
        const arrow=svg('arrow');
        arrow.classList.add('clinic-price-card__row-arrow');
        button.append(arrow);
        button.addEventListener('click',()=>{
          if(active && message.revision===getLatestRevision()) setListVisible(false);
          else select(choice,message.revision);
        });
        list.append(button);
      }
      back.addEventListener('click',()=>setListVisible(list.hidden));
      card.prepend(back,list);
    }
  }
  flushText();
}

function paragraph(parent, text) {
  const node=document.createElement('p');
  node.textContent=text;
  parent.append(node);
  return node;
}

function sentence(text) {
  const trimmed=text.trim();
  return /[.!?…]$/u.test(trimmed) ? trimmed : trimmed+'.';
}

function renderPackageFields(card, row) {
  const shown=new Set([row.scope_text,...(row.includes||[]),...(row.excludes||[])]);
  for (const [key,items] of [['includes',row.includes],['excludes',row.excludes]]) {
    if (!items?.length) continue;
    const complete=items.every(item=>/[.!?…]$/u.test(item.trim()));
    const text=complete ? items.join(' ') : items.map(item=>item.replace(/^([А-ЯЁ])(?=[а-яё])/u,
      letter=>letter.toLowerCase())).join(', ');
    const node=paragraph(card,'');
    node.dataset.priceSection=key;
    if (complete) {
      // Preserve complete authored sentences, including exclusions with their own verb.
      const pieces=text.split(/(не вход(?:ит|ят) в (?:эту сумму|стоимость)|оплачива(?:ется|ются) отдельно)/iu);
      pieces.forEach((piece,index)=>{
        if (key==='excludes' && index%2) {
          const emphasis=document.createElement('strong');emphasis.textContent=piece;node.append(emphasis);
        } else node.append(piece);
      });
    } else {
      const prefix=document.createElement(key==='includes'?'span':'strong');
      prefix.textContent=key==='includes' ? (items.length===1?'В цену входит':'В цену входят') :
        (items.length===1?'Отдельно оплачивается':'Отдельно оплачиваются');
      node.append(prefix,' '+sentence(text));
    }
  }
  for(const term of new Set(row.condition_texts||[])){
    if (shown.has(term)) continue;
    const note=paragraph(card,sentence(term));
    note.dataset.priceSection='conditions';
  }
}

function extraConditions(row) {
  const shown=new Set(row.card_copy.paragraphs.map(p=>p.replaceAll('**','')));
  return (row.condition_texts||[]).filter(text=>!shown.has(text));
}

function renderCompactBody(card, row, clientId) {
  if(row.card_copy){
    for(const text of row.card_copy.paragraphs){
      const node=paragraph(card,'');
      node.dataset.priceSection='description';
      text.split('**').forEach((value,index)=>{
        if(index%2){
          const emphasis=document.createElement('strong');emphasis.textContent=value;node.append(emphasis);
        }else node.append(value);
      });
    }
    if(clientId==='demo'){
      for(const text of extraConditions(row))paragraph(card,text);
    }
  }else renderPackageFields(card,row);
  if (!row.stages?.length) return;
  const section=document.createElement('section');section.dataset.priceSection='payment';
  const heading=document.createElement('h4');
  heading.textContent=row.stages.length===2?'Оплата в два этапа':'Этапы оплаты';
  section.append(heading);
  for(const stage of row.stages){
    // Frozen row format is “label — formatted amount. Optional timing”.
    const separator=stage.indexOf('. ');
    const title=separator<0?stage:stage.slice(0,separator);
    const boundary=title.lastIndexOf(' — ');
    const line=document.createElement('div');line.className='clinic-price-card__stage-row';
    line.append(boundary<0?title:title.slice(0,boundary));
    if(boundary>=0){
      const amount=document.createElement('strong');amount.textContent=title.slice(boundary+3);line.append(amount);
    }
    section.append(line);
    if(separator>=0)paragraph(section,stage.slice(separator+2));
  }
  card.append(section);
}

function appendCompactPart(card, part, svg) {
  if(part.price_section==='promotion'){
    let panel=card.querySelector('.clinic-price-card__promotion');
    if(!panel){panel=document.createElement('section');panel.className='clinic-price-card__promotion';card.append(panel);}
    const line=document.createElement('span');
    const text=part.text.trim();
    const benefit=/^(Бесплатная консультация|Скидка (?:до )?\d+(?:[.,]\d+)?%)(.*)$/su.exec(text);
    if(benefit){
      const strong=document.createElement('strong');
      strong.textContent=benefit[1];line.append(strong,benefit[2]);
    }else line.textContent=text;
    if(panel.childElementCount)panel.append(' ');
    panel.append(line);
    return;
  }
  if(part.price_section==='benefits'){
    let terms=card.querySelector('.clinic-price-card__terms');
    if(!terms){
      terms=document.createElement('details');terms.className='clinic-price-card__terms';
      const label=document.createElement('summary');label.append('Сопровождение и документы',svg('chevron'));
      terms.append(label,document.createElement('ul'));card.append(terms);
    }
    const list=terms.querySelector('ul');
    const item=document.createElement('li');setBotAnswerBody(item,part.text);list.append(item);
    return;
  }
  const normalized=text=>text.trim().replace(/[.!?]+$/u,'').toLocaleLowerCase('ru');
  if([...card.querySelectorAll('p')].some(node=>normalized(node.textContent)===normalized(part.text)))return;
  const note=document.createElement('div');note.dataset.priceSection='conditions';
  setBotAnswerBody(note,part.text);
  const anchor=card.querySelector('[data-price-section="payment"]') || card.querySelector('.clinic-price-card__terms');
  card.insertBefore(note,anchor);
}

export function mergePriceMessage(old, turn, selectedRef) {
  const cardIndex=old.bodyParts.findIndex(part=>part.kind==='price_card');
  const nextCardIndex=turn.bodyParts.findIndex(part=>part.kind==='price_card');
  if(cardIndex<0||nextCardIndex<0)return false;
  const previousCard=old.bodyParts[cardIndex];
  const nextCard=turn.bodyParts[nextCardIndex],overview=previousCard.overview;
  const isVariantSelection=String(selectedRef).startsWith("price_select:");
  let replacement=nextCard;
  if(isVariantSelection){
    const allowedOffers=new Set((nextCard.choices||[]).map(choice=>String(choice.reply_id).replace(/^price_select:/,'')));
    const rowsByOffer=new Map();
    for(const row of [...(previousCard.variantRows||[]),...(previousCard.price?.rows||[]),...(nextCard.price?.rows||[])]){
      if(row.source_client_id===nextCard.price?.source_client_id && allowedOffers.has(row.offer_id)){
        rowsByOffer.set(row.offer_id,row);
      }
    }
    replacement={...nextCard,variantRows:[...rowsByOffer.values()]};
  }
  if(!old.volumeNavigation&&overview?.volume_choices?.length)old.volumeNavigation={revision:old.revision,choices:overview.volume_choices.map(c=>c.candidate)};
// Replace price-owned content at its existing anchors. Independent
// text (e.g. an address between price and promotion) stays in place.
const before = turn.bodyParts.slice(0, nextCardIndex).filter(p => p.price_owned);
const after = turn.bodyParts.slice(nextCardIndex + 1).filter(p => p.price_owned);
const merged = [];
let beforeInserted = false, afterInserted = false;
old.bodyParts.forEach((part, index) => {
  if (part.price_owned) {
    if (index < cardIndex && !beforeInserted) { merged.push(...before); beforeInserted = true; }
    if (index > cardIndex && !afterInserted) { merged.push(...after); afterInserted = true; }
  } else if (index === cardIndex) {
    if (!beforeInserted) { merged.push(...before); beforeInserted = true; }
    merged.push(replacement);
  } else merged.push(part);
});
if (!afterInserted) merged.push(...after);
Object.assign(old, turn, {bodyParts: merged});
if(String(selectedRef).startsWith("volume:")&&old.volumeNavigation)old.volumeNavigation.selectedReplyId=selectedRef;
  return true;
}
