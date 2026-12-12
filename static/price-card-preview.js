import { createWidgetIcon } from './widget/icons.js';

const $ = selector => document.querySelector(selector);
const params = new URLSearchParams(location.search);
const face = $('#face');
face.value = params.get('font') === 'Onest' ? 'Onest' : 'Geist';
function applyFace() {
  document.documentElement.style.setProperty('--face', face.value);
}
applyFace();
face.onchange = () => {
  applyFace();
  const url = new URL(location.href);
  url.searchParams.set('font', face.value);
  history.replaceState(null, '', url);
};
const tenant = params.get('client') === 'nikadent' ? 'nikadent' : 'demo';
$('#tenant').value = tenant;
document.documentElement.style.setProperty('--brand', tenant === 'demo' ? '#0c2fe0' : '#662482');
function href(id, hash='price') {
  const url = new URL(location.href);
  url.searchParams.set('client',tenant);
  url.searchParams.set('offer',id);
  url.hash=hash;
  return url.href;
}
function el(tag, text) {
  const node=document.createElement(tag);
  if(text) node.textContent=text;
  return node;
}
function rich(text) {
  const p=el('p');
  text.split('**').forEach((value,i)=>p.append(i%2 ? el('strong',value) : value));
  return p;
}
function link(text,url) {
  const a=el('a',text); a.href=url; return a;
}
function renderOffer(row, parts) {
  const article=$('article');
  const {scope,paragraphs}=row.card_copy || {scope:row.scope_text,paragraphs:row.condition_texts};
  const title=el('h1');
  title.append(el('strong',row.variant_label || row.service_name));
  if(row.mode!=='no_public_price'){
    title.append(' — ',el('strong',row.price_display_text));
    if(scope) title.append(' '+scope);
  }
  const header=el('header'); header.append(title); article.replaceChildren(header);
  if(row.mode==='no_public_price') article.append(el('p',row.price_display_text));
  for(const text of paragraphs)article.append(rich(text));
  if(row.stages.length){
    const stages=el('section');stages.className='stages';
    stages.append(el('h2',row.stages.length===2?'Оплата в два этапа':'Этапы оплаты'));
    for(const stage of row.stages){
      const cut=stage.indexOf('. ');
      const line=el('p');
      const heading=cut<0 ? stage : stage.slice(0,cut);
      const amount=/^(.*) — ([\d\s]+₽)$/u.exec(heading);
      if(amount){
        const label=el('span');
        label.className='stage-heading';
        label.append(el('span',amount[1]),el('strong',amount[2]));
        line.append(label);
      }else line.append(heading);
      if(cut>=0){
        const note=el('span',stage.slice(cut+2));
        note.className='stage-note';
        line.append(note);
      }
      stages.append(line);
    }
    article.append(stages);
  }
  const benefits=parts.filter(p=>p.price_section==='benefits');
  if(benefits.length){
    const details=el('details');details.append(el('summary','Сопровождение и документы'));
    for(const part of benefits)details.append(el('p',part.text));
    article.append(details);
  }
  const promos=parts.filter(p=>p.price_section==='promotion');
  if(promos.length){
    const block=el('p');block.className='offer';
    promos.forEach(({text},i)=>{
      if(i)block.append(' ');
      if(text==='Бесплатная консультация до 31.12.2026.') {
        block.append('До 31 декабря 2026 года консультация по имплантации и протезированию ',el('strong','бесплатна'),'.');
      }else if(text==='Скидка до 15% при оплате в день обращения.'){
        block.append('При оплате в день обращения действует ',el('strong','скидка до 15%'),'.');
      }else{
        const match=/^(Бесплатная консультация|Скидка (?:до )?\d+%)(.*)$/su.exec(text);
        if(match)block.append(el('strong',match[1]),match[2]);else block.append(text);
      }
    });
    article.append(block);
  }
  for(const part of parts.filter(p=>!['promotion','benefits'].includes(p.price_section)))article.append(el('p',part.text));
  $('#price .action').hidden=false;
}

async function start(){
  const response=await fetch('/api/widget-catalog?client_id='+tenant);
  if(!response.ok)throw Error('catalog');
  const catalog=await response.json();
  const positions=new Map();
  for(const service of catalog.services){
    const group=el('optgroup');group.label=service.name;
    for(const [id,detail] of Object.entries(service.details)){
      const row=detail.price.rows[0];positions.set(id,{service,detail,row});
      group.append(new Option(row.variant_label || service.name,id));
    }
    if(group.children.length)$('#position').append(group);
  }
  const initial=tenant==='demo'?'sinus_lift.one_site.closed':'classic.default';
  const id=positions.has(params.get('offer'))?params.get('offer'):initial;
  $('#position').value=id;$('#position').disabled=false;
  $('#position').onchange=e=>location.assign(href(e.target.value));
  const {service,detail,row}=positions.get(id);
  renderOffer(row,detail.parts);
  const section=catalog.sections.find(item=>item.section_id===service.section_id);
  const firstInService=s=>Object.keys(s.details)[0];
  const directory=$('#directory');
  function page(){
    const view=location.hash.slice(1)||'price';
    const dir=['catalog','section','service'].includes(view);
    directory.hidden=!dir;$('#price').hidden=dir||view==='booking';$('#booking').hidden=view!=='booking';
    const titles={catalog:'Услуги и цены',section:section.title,service:service.name,price:row.variant_label||service.name};
    const parent={booking:'price',price:'service',service:'section',section:'catalog'}[view];
    const nav=$('nav');nav.replaceChildren();nav.hidden=!parent;
    if(parent){const back=link('',href(id,parent));back.append(createWidgetIcon('arrow','back-icon','left'),titles[parent]);nav.append(back);}
    if(dir){
      const h=el('h1');h.append(el('strong',titles[view]));directory.replaceChildren(h);
      if(view==='catalog')for(const entry of catalog.sections){
        const s=catalog.services.find(s=>s.section_id===entry.section_id && firstInService(s));
        if(s)directory.append(link(entry.title,href(firstInService(s),'section')));
      }
      if(view==='section')for(const s of catalog.services.filter(s=>s.section_id===section.section_id && firstInService(s)))
        directory.append(link(s.name,href(firstInService(s),'service')));
      if(view==='service')for(const [key,item] of positions)
        if(item.service===service)directory.append(link(item.row.variant_label||service.name,href(key)));
    }
    $('#booking h1').textContent='Заявка · '+service.name+(row.variant_label?' · '+row.variant_label:'');
  }
  window.addEventListener('hashchange',page);page();
}
$('#tenant').onchange=e=>location.assign('?client='+e.target.value);
$('form').onsubmit=e=>{e.preventDefault();$('[role=status]').textContent='Форма заполнена. В прототипе отправка отключена.';};
start().catch(()=>{$('article').textContent='Не удалось загрузить каталог. Обновите страницу.';});
