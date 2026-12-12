import { visitorIdForClient } from './api.js';
import { createWidgetIcon } from './icons.js';

const el=(tag,cls,text)=>{const node=document.createElement(tag);if(cls)node.className=cls;if(text!=null)node.textContent=text;return node;};

function formatBookingPhone(input, event, previousValue) {
  const raw = input.value;
  const digits = raw.replace(/\D/g, '');
  const capacity = /^[78]/.test(digits) ? 11 : 10;
  if (digits.length > capacity) {
    const caret = Math.max(0, (input.selectionEnd ?? raw.length) - (raw.length - previousValue.length));
    input.value = previousValue;
    input.setSelectionRange(caret, caret);
    return;
  }
  if (event.isComposing || !/^\+?[\d\s()-]*$/.test(raw)) return;
  if (!digits) {
    if (event.inputType?.startsWith('delete')) input.value = '';
    return;
  }
  if (raw.startsWith('+') && !raw.startsWith('+7')) return;
  // Let a deletion remove punctuation as well as digits.
  if (event.inputType?.startsWith('delete')) {
    if (digits === '7' && raw.startsWith('+7')) input.value = '';
    return;
  }
  // Keep the original leading digit while typing. A pasted ten-digit
  // national number may itself start with 7 or 8.
  const typedPrefix = /^[78]/.test(raw) &&
    (event.inputType === 'insertText' || /^[78] \(/.test(raw) || digits.length === 11);
  const hasPrefix = raw.startsWith('+7') || typedPrefix;
  const national = hasPrefix ? digits.slice(1) : digits;
  const groups = [national.slice(0,3), national.slice(3,6), national.slice(6,8), national.slice(8)];
  const prefix = typedPrefix && digits.length < 11 ? digits[0] : '+7';
  const formatted = prefix + (groups[0] ? ' (' + groups[0] : '') +
    (groups[1] ? ') ' + groups[1] : '') + (groups[2] ? '-' + groups[2] : '') +
    (groups[3] ? '-' + groups[3] : '');
  if (formatted === raw) return;
  const leftDigits = raw.slice(0, input.selectionStart ?? raw.length).replace(/\D/g, '').length;
  const target = leftDigits + (hasPrefix ? 0 : 1);
  let caret = 0, count = 0;
  while (caret < formatted.length && count < target) {
    if (/\d/.test(formatted[caret++])) count++;
  }
  input.value = formatted;
  input.setSelectionRange(caret, caret);
}

/** One ephemeral draft, handler and delivery result for every form location. */
export function createBookingForm({apiBase,clientId,getSid,getCatalog,onEvent=()=>{}}){
  const observe=(kind,ids)=>{try{onEvent(kind,ids);}catch{}};
  const draft={name:'',phone:'',consent:false,wish:'',selection:null};
  const mounts=new Map();
  let definition=null,loading=null,pending=false,result=null,body=null,error='';
  const base=apiBase.replace(/\/$/,'');
  const sync=(field,value)=>{
    draft[field]=value;if(!pending)body=null;
    for(const mount of mounts.keys())for(const input of mount.querySelectorAll(`[data-booking-field="${field}"]`)){
      if(input===document.activeElement)continue;
      if(field==='consent')input.checked=value;else input.value=value;
    }
  };
  async function load(){
    if(loading)return loading;
    loading=(async()=>{const response=await fetch(`${base}/api/booking-form?client_id=${encodeURIComponent(clientId)}`);
      if(!response.ok)throw new Error('booking_config');const data=await response.json();
      if(data.client_id!==clientId)throw new Error('booking_owner');definition=data;await getCatalog();})();
    try{await loading;}catch(e){loading=null;throw e;}
  }
  function renderAll(){for(const [mount,extended]of mounts){if(mount.isConnected)void render(mount,{extended});else mounts.delete(mount);}}
  async function render(mount,{extended=false}={}){
    mounts.set(mount,extended);
    if(result?.ok){mount.replaceChildren(el('div','clinic-booking__success',result.message));return;}
    mount.replaceChildren(el('p',null,'Открываем форму…'));
    let catalog;
    try{await load();catalog=await getCatalog();}catch{
      const retry=el('button','clinic-booking__submit','Попробовать ещё раз');retry.type='button';retry.onclick=()=>void render(mount,{extended});
      mount.replaceChildren(el('p',null,'Не удалось открыть форму.'),retry);return;
    }
    mount.replaceChildren();
    const form=el('form','clinic-booking');form.noValidate=true;
    if(extended)form.append(el('p','clinic-booking__intro',
      'Оставьте имя и телефон — администратор свяжется с вами и согласует время приёма.'));
    const service=draft.selection?catalog.services.find(s=>s.service_id===draft.selection.service_id):null;
    const row=service?.price?.rows.find(r=>r.offer_id===draft.selection?.offer_id);
    if(service){
      const subject=el('div','clinic-booking__subject');
      const clear=el('button','clinic-booking__clear','Убрать');clear.type='button';clear.dataset.bookingClear='';
      clear.disabled=pending||Boolean(body)||Boolean(result);
      clear.onclick=()=>{if(pending||body||result)return;draft.selection=null;renderAll();};
      subject.append(el('span',null,'Интересует: '+[service.name,row?.variant_label].filter(Boolean).join(' · ')),clear);form.append(subject);
    }
    const field=(key,labelText,type='text')=>{
      const label=el('label','clinic-booking__field',labelText),input=el(type==='textarea'?'textarea':'input');
      if(type!=='textarea')input.type=type;
      input.dataset.bookingField=key;input.name=key;input.value=draft[key];
      input.required=key==='name'||key==='phone';
      if(key!=='phone')input.maxLength=key==='wish'?500:120;
      if(key==='name')input.autocomplete='name';
      if(key==='phone'){
        input.autocomplete='tel';input.inputMode='tel';input.placeholder='+7 (999) 999-99-99';
        input.addEventListener('input',event=>formatBookingPhone(input,event,draft.phone));
      }
      if(key==='wish')input.placeholder='Например, услуга или удобное время для звонка';
      input.addEventListener('input',()=>{input.setCustomValidity('');sync(key,input.value);});
      label.append(input);form.append(label);return input;
    };
    const name=field('name','Как к вам обращаться');const phone=field('phone','Телефон','tel');
    if(extended)field('wish','Пожелания (необязательно)','textarea');
    const consentLabel=el('label','clinic-booking__consent');const consent=el('input');consent.type='checkbox';
    consent.dataset.bookingField='consent';consent.checked=draft.consent;consent.required=true;
    consent.onchange=()=>{consent.setCustomValidity('');sync('consent',consent.checked);};
    consentLabel.append(consent,el('span',null,definition.checkbox_text));form.append(consentLabel);
    const links=el('p','clinic-booking__links');
    for(const [label,url] of [['Согласие на обработку',definition.consent_url],['Политика обработки данных',definition.policy_url]]){
      if(!url)continue;let parsed;try{parsed=new URL(url);}catch{continue;}
      if(parsed.protocol!=='https:'||parsed.username||parsed.password)continue;
      const link=el('a',null,label);link.href=parsed.href;link.target='_blank';link.rel='noopener noreferrer';links.append(link);
    }
    if(links.children.length)form.append(links);
    const status=el('p','clinic-booking__error',error||(!result?.ok?result?.message||'':''));status.setAttribute('role','status');form.append(status);
    const submit=el('button','clinic-booking__submit',pending?'Отправляем…':body?'Проверить отправку':'Отправить заявку');submit.type='submit';
    submit.append(createWidgetIcon('arrow','clinic-cta-arrow'));form.append(submit);
    const terminalFailure=result&&!result.ok;
    for(const input of form.querySelectorAll('input,select,textarea'))input.disabled=pending||Boolean(body)||Boolean(terminalFailure);
    submit.disabled=pending||Boolean(terminalFailure);
    form.onsubmit=async event=>{
      event.preventDefault();if(pending||terminalFailure)return;
      if(!body){
        name.setCustomValidity(name.value.trim()?'':'Укажите имя');
        const complete = /^(?:\+7|[78])\d{10}$/.test(phone.value.replace(/[\s()-]/g,''))
          || /^\d{10}$/.test(phone.value);
        phone.setCustomValidity(complete?'':'Проверьте номер телефона');
        consent.setCustomValidity(consent.checked?'':'Подтвердите согласие перед отправкой');
        if(!form.reportValidity())return;
        body={client_id:clientId,sid:getSid(),request_id:crypto.randomUUID(),visitor_id:visitorIdForClient(clientId),
          name:draft.name.trim(),phone:draft.phone,wish:draft.wish,selection:draft.selection,
          consent:{accepted:draft.consent,definition_fingerprint:definition.definition_fingerprint}};
      }
      pending=true;error='';renderAll();
      observe('submit',{sid:body.sid,request_id:body.request_id});
      try{
        const response=await fetch(`${base}/lead`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
        const data=await response.json();
        if(response.ok){result=data;if(data.ok){draft.name='';draft.phone='';draft.wish='';draft.consent=false;draft.selection=null;body=null;}}
        else if(response.status===400||response.status===429){
          const messages={lead_consent_required:'Подтвердите согласие перед отправкой.',lead_consent_changed:'Условия согласия обновились. Откройте форму ещё раз.',
            catalog_changed:'Предложение обновилось. Обновите страницу и выберите услугу заново.',bad_phone:'Проверьте номер телефона.',visitor_lead_limit:'Лимит заявок исчерпан. Свяжитесь с клиникой напрямую.'};
          error=messages[data.error_code]||'Проверьте заполненные поля.';body=null;
          if(data.error_code==='lead_consent_changed'){definition=null;loading=null;draft.consent=false;}
        }else error='Подтверждение пока не получено. Можно проверить отправку тем же запросом.';
      }catch{error='Не удалось получить подтверждение. Проверьте отправку тем же запросом.';}
      finally{pending=false;renderAll();}
    };
    mount.append(form);
    if(mount.isConnected&&!mount.closest('[hidden]'))observe('form');
  }
  return {render,select(selection){if(!result&&!pending&&!body){draft.selection=selection;renderAll();}},open(selection,mount){if(selection!==undefined&&!result&&!pending&&!body){draft.selection=selection;renderAll();}void render(mount);},
    reset(){if(pending)return;Object.assign(draft,{name:'',phone:'',consent:false,wish:'',selection:null});body=null;result=null;error='';renderAll();},
    get pending(){return pending;}};
}
