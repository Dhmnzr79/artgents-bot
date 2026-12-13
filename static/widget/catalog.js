import { renderPriceBody } from './price_card.js';
import { createWidgetIcon } from './icons.js';

const element=(tag,cls,text)=>{const el=document.createElement(tag);if(cls)el.className=cls;if(text!=null)el.textContent=text;return el;};
const button=(text,action,cls='clinic-catalog__back')=>{const el=element('button',cls,text);el.type='button';
  if(cls==='clinic-catalog__back'&&text.startsWith('← ')){el.setAttribute('aria-label',text.slice(2));el.replaceChildren(createWidgetIcon('arrow','clinic-catalog__back-icon','left'),element('span',null,text.slice(2)));}
  el.addEventListener('click',action);return el;};
const arrow=()=>createWidgetIcon('arrow','clinic-catalog__arrow');
const summaryUnits=new Set(['implant','jaw','tooth_package','course']);
const searchBox=input=>{const box=element('label','clinic-catalog__search-box');box.append(createWidgetIcon('search'),input);return box;};

/** Read-only navigation state belongs to this widget instance, never the dialogue. */
export function mountCatalog(root,{apiBase,clientId,compactPrice,onApply,onAsk,onSearchAsk}){
  const state={data:null,loading:null,section:null,query:'',service:null,offer:null,offerQuery:'',offerScroll:0,listScroll:0,directionScroll:0};
  const scroller=()=>root.closest('[data-clinic-catalog-panel]')||root;
  const serviceById=id=>state.data.services.find(s=>s.service_id===id);
  const sectionById=id=>state.data.sections.find(s=>s.section_id===id);
  const choices=service=>(service.price?.rows||[]).map(row=>({offer_id:row.offer_id,label:row.variant_label||row.service_name}));
  function focusDestination(selector='h2,h3'){
    const target=root.querySelector(selector);
    if(!target)return;
    if(target.tagName!=='BUTTON')target.tabIndex=-1;
    target.focus({preventScroll:true});
  }

  function renderDetail(){
    const service=serviceById(state.service),detail=state.offer?service.details[state.offer]:null;
    const position=Boolean(detail&&service.price.rows.length>1);
    root.replaceChildren(button('← '+(position?service.name:state.query.trim()?'Результаты поиска':sectionById(state.section)?.title||'Все услуги'),()=>{
      if(position){
        const offerId=state.offer;
        state.offer=null;renderDetail();scroller().scrollTop=state.offerScroll;
        focusDestination(`[data-price-offer-id="${CSS.escape(offerId)}"]`);return;
      }
      state.service=null;state.offer=null;renderList();scroller().scrollTop=state.listScroll;
      focusDestination(`[data-service-id="${CSS.escape(service.service_id)}"]`);
    }));
    const price=detail?.price||service.price;
    if(!price||price.presentation==='options'){
      root.append(element('h2','clinic-catalog__title',service.name));
      if(service.subtitle&&!compactPrice)root.append(element('p','clinic-catalog__subtitle',service.subtitle));
    }
    if(price){
      const cardRoot=element('div');
      const renderPositions=()=>{
        cardRoot.replaceChildren();
        const query=state.offerQuery.trim().toLocaleLowerCase('ru');
        const rows=price.presentation==='options'?price.rows.filter(row=>[row.variant_label,row.service_name,row.scope_text,...service.offer_groups.filter(group=>group.offer_ids.includes(row.offer_id)).map(group=>group.title)].filter(Boolean).join(' ').toLocaleLowerCase('ru').includes(query)):price.rows;
        if(!rows.length){cardRoot.append(element('p','clinic-catalog__empty','Нет подходящих ценовых позиций'));return;}
        const groups=service.offer_groups.length?service.offer_groups.map(group=>({...group,offer_ids:group.offer_ids.filter(id=>rows.some(row=>row.offer_id===id))})).filter(group=>group.offer_ids.length):null;
        renderPriceBody(cardRoot,{revision:state.data.catalog_version,bodyParts:[{kind:'price_card',price:{...price,rows},choices:price.presentation==='options'?choices(service):[]},...(detail?.parts||((price.presentation==='detail'?service.details[price.rows[0].offer_id]?.parts:[])||[]))]},
        {clientId,compactPrice,rowGroups:groups,showTitle:false,catalog:true,isDisabled:()=>false,getLatestRevision:()=>state.data.catalog_version,
          offerIdForChoice:choice=>choice.offer_id,onSelect:choice=>{
            state.offerScroll=scroller().scrollTop;
            state.offer=choice.offer_id;renderDetail();scroller().scrollTop=0;
            focusDestination();
          }});
      };
      if(price.presentation==='options'&&price.rows.length>6){
        const search=element('input','clinic-catalog__search');search.type='search';search.placeholder='Найти зону или вариант…';search.setAttribute('aria-label','Поиск по прайсу');search.value=state.offerQuery;
        search.addEventListener('input',()=>{state.offerQuery=search.value;renderPositions();});root.append(searchBox(search));
      }
      renderPositions();root.append(cardRoot);
    }else{
      root.append(element('p','clinic-catalog__unpriced',state.data.unpriced_text));
    }
    const apply=button('Оставить заявку',()=>{
      const offer=state.offer||(service.price?.presentation==='detail'?service.price.rows[0].offer_id:null);
      onApply({service_id:service.service_id,offer_id:offer,catalog_version:state.data.catalog_version},formMount);
      apply.remove();
      ask?.remove();
    },'clinic-catalog__apply');
    apply.append(createWidgetIcon('arrow','clinic-cta-arrow'));
    const formMount=element('div','clinic-booking-mount');formMount.dataset.catalogForm='';
    const selectedRow=price?.presentation==='detail'?price.rows[0]:null;
    const offerInfo=[];
    if(selectedRow?.variant_label && selectedRow.variant_label!==service.name)offerInfo.push(selectedRow.variant_label);
    if(selectedRow && selectedRow.mode!=='no_public_price' && selectedRow.price_display_text)offerInfo.push(selectedRow.price_display_text);
    const ask=onAsk?button('Задать вопрос об услуге',()=>onAsk(service.name,offerInfo.join(', ')),'clinic-catalog__ask'):null;
    if(ask)ask.prepend(createWidgetIcon('question'));
    root.append(apply,...(ask?[ask]:[]),formMount);
  }

  function renderList(){
    root.replaceChildren();
    if(state.section)root.append(button('← Все направления',()=>{
      const sectionId=state.section;
      state.section=null;state.query='';renderList();scroller().scrollTop=state.directionScroll;
      focusDestination(`[data-section-id="${CSS.escape(sectionId)}"]`);
    }));
    const heading=element('div','clinic-catalog__heading');
    const title=element('h2','clinic-catalog__title');
    heading.append(title);
    const input=element('input','clinic-catalog__search');input.type='search';input.placeholder='Найти услугу или направление…';
    input.setAttribute('aria-label','Поиск по всему каталогу');input.value=state.query;
    const list=element('div','clinic-catalog__list');
    const renderRows=()=>{
      list.replaceChildren();const query=state.query.trim().toLocaleLowerCase('ru');
      list.classList.toggle('clinic-price-list',Boolean(query||state.section||!state.data.show_sections));
      title.textContent=query?'Результаты поиска':sectionById(state.section)?.title||'Услуги и цены';
      heading.hidden=!query&&!state.section;
      if(!query&&!state.section&&state.data.show_sections){
        for(const section of state.data.sections){
          const row=button('',()=>{state.directionScroll=scroller().scrollTop;state.section=section.section_id;renderList();scroller().scrollTop=0;focusDestination();},'clinic-catalog__row clinic-list-row');
          row.dataset.sectionId=section.section_id;
          const copy=element('span','clinic-catalog__direction-copy');
          copy.append(element('strong',null,section.title));
          if(!compactPrice)copy.append(element('small',null,section.subtitle));
          row.append(copy,arrow());list.append(row);
        }return;
      }
      const found=state.data.services.filter(service=>{
        const section=sectionById(service.section_id);
        return query?[service.name,service.subtitle,...service.aliases,section.title,...(service.price?.rows||[]).map(r=>r.variant_label||'')].join(' ').toLocaleLowerCase('ru').includes(query):!state.section||service.section_id===state.section;
      });
      if(query)found.sort((a,b)=>Number(b.name.toLocaleLowerCase('ru')===query)-Number(a.name.toLocaleLowerCase('ru')===query));
      if(!found.length){
        list.append(element('p','clinic-catalog__empty','Ничего не найдено. Попробуйте другое название.'));
        if(query && onSearchAsk)list.append(button('Спросить в чате',()=>onSearchAsk(state.query.trim()),'clinic-catalog__ask'));
      }
      for(const service of found){
        const row=button('',()=>{state.listScroll=scroller().scrollTop;state.service=service.service_id;state.offer=null;state.offerQuery='';state.offerScroll=0;renderDetail();scroller().scrollTop=0;focusDestination();},'clinic-catalog__row clinic-catalog__service clinic-list-row');
        row.dataset.serviceId=service.service_id;
        row.append(element('strong',null,service.name));
        if(service.price_summary_text){
          const amount=element('span','clinic-catalog__row-price',service.price_summary_text);
          const priced=(service.price?.rows||[]).filter(item=>item.mode!=='no_public_price');
          const scope=priced[0]?.card_copy?.scope;
          const unit=priced[0]?.billing_unit;
          if(compactPrice && scope && summaryUnits.has(unit) && priced.every(item=>item.billing_unit===unit && item.card_copy?.scope===scope)){
            row.append(element('span','clinic-catalog__price-unit',scope));
          }
          row.append(amount);
        }
        if(!compactPrice)row.append(element('small',null,service.subtitle));
        row.append(arrow());
        list.append(row);
      }
    };
    input.addEventListener('input',()=>{state.query=input.value;renderRows();});
    root.append(heading,searchBox(input),list);renderRows();
  }

  async function load(){
    if(state.data)return;
    if(state.loading)return state.loading;
    root.replaceChildren(element('p',null,'Загружаем услуги…'));
    state.loading=(async()=>{
      try{
        const response=await fetch(`${apiBase.replace(/\/$/,'')}/api/widget-catalog?client_id=${encodeURIComponent(clientId)}`);
        if(!response.ok)throw new Error('catalog_load_failed');
        const data=await response.json();
        if(data.client_id!==clientId||!Array.isArray(data.services)||!Array.isArray(data.sections))throw new Error('catalog_owner_invalid');
        state.data=data;renderList();
      }catch{
        root.replaceChildren(element('p',null,'Не удалось загрузить услуги.'),button('Попробовать ещё раз',()=>{state.loading=null;void load();}));
      }
    })();
    return state.loading;
  }
  return {load,async getData(){await load();if(!state.data)throw new Error("catalog_unavailable");return state.data;},reset(){state.data=null;state.loading=null;state.section=null;state.query='';state.service=null;state.offer=null;state.offerQuery='';state.offerScroll=0;root.replaceChildren();}};
}
