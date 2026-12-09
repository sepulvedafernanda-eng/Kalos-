'use strict';
document.documentElement.classList.remove('no-js');
document.documentElement.classList.add('js');
const toggle = document.querySelector('.menu-toggle');
const menu = document.querySelector('#menu');
const dropdowns = [...document.querySelectorAll('.nav-dropdown')];
function closeMenu() { menu?.classList.remove('open'); toggle?.setAttribute('aria-expanded', 'false'); dropdowns.forEach(item => { item.open = false; }); }
toggle?.addEventListener('click', () => { const open = toggle.getAttribute('aria-expanded') !== 'true'; toggle.setAttribute('aria-expanded', String(open)); menu.classList.toggle('open', open); });
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return;
  const openDropdown = dropdowns.find(item => item.open);
  if (openDropdown) { openDropdown.open = false; openDropdown.querySelector('summary').focus(); }
  else if (toggle?.getAttribute('aria-expanded') === 'true') { closeMenu(); toggle.focus(); }
});
menu?.addEventListener('click', event => { if (event.target.closest('a')) closeMenu(); });
document.addEventListener('click', event => { dropdowns.forEach(item => { if (!item.contains(event.target)) item.open = false; }); });
const config = window.KALOS_CONFIG;
const core = window.KalosCore;
const params = new URLSearchParams(location.search);
const isTestPage = config.build_context !== 'production' || params.get('prueba') === '1';
const readSession = (key, fallback) => { try { return JSON.parse(sessionStorage.getItem(key)) || fallback; } catch { return fallback; } };
const saveSession = (key, value) => { try { sessionStorage.setItem(key, JSON.stringify(value)); return true; } catch { return false; } };
let consent = {analytics:false, advertising:false};
try { const saved=JSON.parse(localStorage.getItem('kalos:consent:v3') || '{}'); if (saved.version===config.privacy.consent_version) consent={analytics:saved.analytics===true,advertising:saved.advertising===true}; } catch { /* Reject optional measurement by default. */ }
const storedEvents=readSession('kalos:events:v3',[]);
const seen = new Set(Array.isArray(storedEvents)?storedEvents:[]);
const conversion = core.createEvents({services:config.services, seen, remember:() => saveSession('kalos:events:v3',[...seen].slice(-150)), dispatch: detail => {
  window.dispatchEvent(new CustomEvent('kalos:conversion',{detail}));
  if (isTestPage) return;
  // Antes de agregar analítica/publicidad: revisar CSP, banner de consentimiento y política de privacidad.
  // Fail closed: no provider scripts are loaded here. Adapters must be separately reviewed and installed.
  for (const provider of ['ga4','gtm','meta']) {
    if (core.canSend(provider,config.marketing,consent) && typeof window.KalosAdapters?.[provider]==='function') {try {window.KalosAdapters[provider](Object.freeze({...detail}));}catch { /* An adapter failure never changes successful form reception. */ }}
  }
}});
const dialog=document.querySelector('#measurement-dialog');
document.querySelector('[data-open-consent]')?.addEventListener('click',()=>{dialog.querySelector('[name="analytics"]').checked=consent.analytics;dialog.querySelector('[name="advertising"]').checked=consent.advertising;dialog.showModal();});
function saveConsent(next) { consent={analytics:next.analytics===true,advertising:next.advertising===true};try { localStorage.setItem('kalos:consent:v3',JSON.stringify({...consent,version:config.privacy.consent_version})); } catch {} window.dispatchEvent(new CustomEvent('kalos:consent',{detail:{...consent}}));dialog.close(); }
dialog?.querySelector('[data-save-consent]').addEventListener('click',()=>saveConsent({analytics:dialog.querySelector('[name="analytics"]').checked,advertising:dialog.querySelector('[name="advertising"]').checked}));
dialog?.querySelector('[data-reject-consent]').addEventListener('click',()=>saveConsent({analytics:false,advertising:false}));
dialog?.querySelector('[data-close-consent]').addEventListener('click',()=>dialog.close());
const utmKeys=['utm_source','utm_medium','utm_campaign','utm_content','utm_term'];
const campaignKey='kalos:campaign:v3';
let campaign=readSession(campaignKey,{});
if (utmKeys.some(key=>params.has(key))) { campaign={...core.cleanCampaign(params),landing_path:location.pathname};saveSession(campaignKey,campaign); }
else if (!campaign.landing_path && location.pathname.startsWith('/soluciones/')) { campaign={landing_path:location.pathname};saveSession(campaignKey,campaign); }
const clickTimes=new WeakMap();
document.querySelectorAll('[data-event]').forEach(element=>element.addEventListener('click',()=>{
  const now=Date.now();if(now-(clickTimes.get(element)||0)<600)return;clickTimes.set(element,now);
  const detail={service:element.dataset.service||'',type:element.dataset.type||'',channel:element.dataset.channel||'whatsapp'};
  conversion(element.dataset.event,detail);
  if(element.dataset.event==='booking_click' && detail.channel==='whatsapp') conversion('whatsapp_click',detail);
}));
// Course filtering progressively enhances the server-rendered catalog.
const filters = [...document.querySelectorAll('[data-category]')];
const courses = [...document.querySelectorAll('[data-course-category]')];
const empty = document.querySelector('.catalog-empty');
const catalogStatus = document.querySelector('.catalog-status');
function filterCourses(category) {
  let count = 0;
  courses.forEach(course => { course.hidden = category !== 'Todas' && course.dataset.courseCategory !== category; if (!course.hidden) count++; });
  filters.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.category === category)));
  if (empty) {
    empty.hidden = count > 0;
    const link = empty.querySelector('a');
    if (link) { const url = new URL(link.href); if (category === 'Todas') url.searchParams.delete('categoria'); else url.searchParams.set('categoria', category); link.href = url.toString(); }
  }
  if (catalogStatus) catalogStatus.textContent = count ? `${count} programa${count === 1 ? '' : 's'} publicado${count === 1 ? '' : 's'}.` : category === 'Todas' ? 'Áreas de interés para conversar sobre un programa.' : `Área seleccionada: ${category}. Consulta por una propuesta.`;
}
filters.forEach(button => button.addEventListener('click', () => filterCourses(button.dataset.category)));
if (filters.length) filterCourses('Todas');
const form=document.querySelector('[data-lead-form]');
if(form) {
  form.noValidate=true;
  const fields=form.elements;
  function setAllowed(name,value) { if(value && [...fields[name].options].some(option=>option.value===value)) fields[name].value=value; }
  setAllowed('tipo',core.allowedQuery(params,'tipo',core.requestTypes));
  setAllowed('servicio',core.allowedQuery(params,'servicio',config.services));
  const safeLabel=value=>(value||'').replace(/[^\p{L}\p{N} ._-]/gu,'').slice(0,120);
  fields.curso.value=safeLabel(params.get('curso'));
  fields.categoria.value=safeLabel(params.get('categoria'));
  fields.campaign_id.value=safeLabel(config.marketing.campaign_ids[fields.campana_pagina.value]||'');
  for(const key of [...utmKeys,'landing_path']) fields[key].value=typeof campaign[key]==='string'?campaign[key].slice(0,160):'';
  const draftKey='kalos:draft:v3:'+location.pathname;
  let draft=readSession(draftKey,null);
  if(!draft?.id || draft.complete) draft={id:crypto.randomUUID(),complete:false};
  saveSession(draftKey,draft);
  fields.lead_id.value=draft.id;
  fields.submission_kind.value=isTestPage?'test':'real';
  form.querySelector('[data-test-note]').hidden=!isTestPage;
  const gate=core.createSubmissionGate();
  const status=form.querySelector('.form-status');
  const button=form.querySelector('button[type="submit"]');
  function startForm(event) {
    if(['input','select','textarea'].includes(event.target.tagName.toLowerCase()) && event.target.type!=='hidden' && event.target.name!=='bot-field') conversion('form_start',{service:fields.servicio.value,type:fields.tipo.value},draft.id);
  }
  form.addEventListener('input',startForm);form.addEventListener('change',startForm);
  function updateWhatsapp() {
    const selected=fields.servicio.selectedOptions[0];
    const service=fields.servicio.value?selected.textContent:'los servicios de KALOS';
    const intent=fields.tipo.selectedOptions[0].textContent.toLocaleLowerCase('es');
    document.querySelectorAll('[data-contact-whatsapp],.whatsapp').forEach(link=>{link.href='https://wa.me/56987695102?text='+encodeURIComponent(`Hola, quisiera ${intent} sobre ${service}.`);link.dataset.service=fields.servicio.value;});
  }
  fields.tipo.addEventListener('change',updateWhatsapp);fields.servicio.addEventListener('change',updateWhatsapp);updateWhatsapp();
  function validate() {
    const errors=core.validateLead({nombre:fields.nombre.value,empresa:fields.empresa.value,email:fields.email.value,telefono:fields.telefono.value,servicio:fields.servicio.value,consentimiento:fields.consentimiento.checked,mensaje:fields.mensaje.value,cargo:fields.cargo.value,rubro:fields.rubro.value,tipo:fields.tipo.value},config.services);
    form.querySelectorAll('[data-error-for]').forEach(el=>{el.textContent=errors[el.dataset.errorFor]||'';});
    for(const name of ['nombre','empresa','email','telefono','servicio','consentimiento','mensaje','cargo','rubro','tipo']) fields[name].setAttribute('aria-invalid',String(!!errors[name]));
    const summary=form.querySelector('.form-errors');summary.hidden=!Object.keys(errors).length;summary.textContent=[...new Set(Object.values(errors))].join(' ');
    return errors;
  }
  for(const field of ['nombre','empresa','email','telefono','servicio','consentimiento','mensaje','cargo','rubro','tipo']) fields[field].addEventListener('input',()=>{if(form.querySelector('[aria-invalid="true"]')) validate();});
  form.addEventListener('submit',async event=>{
    event.preventDefault();
    if(gate.state()!=='idle')return;
    const errors=validate();if(Object.keys(errors).length){form.querySelector('.form-errors').focus();return;}
    if(fields['bot-field'].value){status.textContent='No pudimos procesar la solicitud. Usa los datos de contacto indicados.';return;}
    if(['localhost','127.0.0.1','[::1]'].includes(location.hostname)||location.protocol==='file:'){status.textContent='Vista local: no se ha enviado la solicitud. El envío real requiere Netlify Forms.';return;}
    if(form.hasAttribute('data-netlify')){status.textContent='La recepción web todavía no está habilitada. Contacta a KALOS por WhatsApp o correo.';return;}
    if(form.dataset.turnstile==='true' && !fields['cf-turnstile-response']?.value){status.textContent='Completa la verificación antispam antes de enviar.';return;}
    if(!gate.start())return;
    button.disabled=true;form.setAttribute('aria-busy','true');status.textContent='Enviando solicitud…';
    fields.submitted_at.value=new Date().toISOString();
    try {
      const response=await fetch('/',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded','Accept':'application/json'},body:new URLSearchParams(new FormData(form)).toString()});
      if(!response.ok)throw new Error('Unconfirmed response');
      gate.succeed();draft.complete=true;saveSession(draftKey,draft);
      core.completeSubmission({emit:conversion,id:draft.id,type:fields.tipo.value,service:fields.servicio.value,isTest:isTestPage});
      const receipt={id:draft.id,at:Date.now(),isTest:isTestPage};
      status.textContent=isTestPage?'Solicitud de prueba recibida correctamente.':'Solicitud recibida correctamente. Gracias por contactar a KALOS.';
      form.setAttribute('aria-busy','false');
      try {sessionStorage.removeItem(campaignKey);}catch{}
      if(saveSession('kalos:receipt:v3',receipt))location.assign('/gracias/');
    } catch {
      gate.fail();if(form.dataset.turnstile==='true')window.turnstile?.reset();button.disabled=false;form.setAttribute('aria-busy','false');status.textContent='No pudimos confirmar la recepción. Puedes reintentar con el mismo identificador o contactar por WhatsApp. Tus datos permanecen en el formulario.';
    }
  });
}
const thankYou=document.querySelector('[data-thank-you]');
if(thankYou) {
  const receipt=readSession('kalos:receipt:v3',null);
  if(receipt?.id && typeof receipt.at==='number' && Date.now()>=receipt.at && Date.now()-receipt.at<3600000) {
    thankYou.querySelector('[data-receipt-heading]').textContent=receipt.isTest?'Solicitud de prueba recibida.':'Gracias. Recibimos tu solicitud.';
    thankYou.querySelector('[data-receipt-message]').textContent=receipt.isTest?'La prueba se registró correctamente. No se contabiliza como prospecto comercial.':'Revisaremos tu consulta y te contactaremos por el medio que indicaste. El envío no confirma una reserva de reunión.';
  }
  // Never emit a conversion on the thank-you page or from URL parameters.
}
