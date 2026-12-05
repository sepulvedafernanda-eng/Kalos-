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
// No tracker, pixel, or external analytics adapter is activated.
function conversion(name, details = {}) { window.dispatchEvent(new CustomEvent('kalos:conversion', { detail: { event: name, ...details } })); }
const params = new URLSearchParams(location.search);
const utmKeys = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'];
const campaignKey = 'kalos:campaign:v1';
let campaign = {};
// Session-scoped attribution only: no full URL, referrer, personal form fields or cookies.
try {
  const stored = JSON.parse(sessionStorage.getItem(campaignKey) || '{}');
  if (stored && typeof stored === 'object' && !Array.isArray(stored)) {
    for (const key of utmKeys) if (typeof stored[key] === 'string') campaign[key] = stored[key].slice(0, 120);
    if (typeof stored.landing_path === 'string' && /^\/[a-z0-9/-]*$/.test(stored.landing_path)) campaign.landing_path = stored.landing_path.slice(0, 160);
  }
} catch { /* Session storage is optional. */ }
if (utmKeys.some(key => params.has(key)) || location.pathname.startsWith('/soluciones/')) {
  campaign = { landing_path: location.pathname };
  for (const key of utmKeys) {
    const value = (params.get(key) || '').trim().slice(0, 120);
    if (value && !/[@<>]|https?:|[\u0000-\u001f]/i.test(value)) campaign[key] = value;
  }
  try { sessionStorage.setItem(campaignKey, JSON.stringify(campaign)); } catch { /* Current page remains usable. */ }
}
document.querySelectorAll('[data-event]').forEach(element => element.addEventListener('click', () => conversion(element.dataset.event, { service: element.dataset.service || '', type: element.dataset.type || '' })));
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
const form = document.querySelector('form[name="solicitud-comercial"]');
if (form) {
  function setAllowed(name, value) { if (value && [...form.elements[name].options].some(option => option.value === value)) form.elements[name].value = value; }
  setAllowed('tipo', params.get('tipo'));
  setAllowed('servicio', params.get('servicio'));
  const safeLabel = value => (value || '').replace(/[^\p{L}\p{N} ._-]/gu, '').slice(0, 120);
  form.elements.curso.value = safeLabel(params.get('curso'));
  form.elements.categoria.value = safeLabel(params.get('categoria'));
  for (const key of [...utmKeys, 'landing_path']) form.elements[key].value = campaign[key] || '';
  function updateWhatsapp() {
    const service = form.elements.servicio.selectedOptions[0]?.textContent || 'los servicios de KALOS';
    const intent = form.elements.tipo.selectedOptions[0]?.textContent || 'Consultar';
    const text = `Hola, quisiera ${intent.toLocaleLowerCase('es')} sobre ${service}.`;
    document.querySelectorAll('[data-contact-whatsapp], .whatsapp').forEach(link => { link.href = `https://wa.me/56987695102?text=${encodeURIComponent(text)}`; link.dataset.service = form.elements.servicio.value; });
  }
  form.elements.tipo.addEventListener('change', updateWhatsapp);
  form.elements.servicio.addEventListener('change', updateWhatsapp);
  updateWhatsapp();
  form.addEventListener('submit', async event => {
    if (!window.fetch) return;
    event.preventDefault();
    const status = form.querySelector('.form-status');
    const button = form.querySelector('button[type="submit"]');
    if (form.elements['bot-field'].value) { status.textContent = 'No pudimos procesar la solicitud. Revisa los campos e inténtalo nuevamente.'; return; }
    if (['localhost', '127.0.0.1', '[::1]'].includes(location.hostname) || location.protocol === 'file:') {
      status.textContent = 'Vista local: el envío requiere Netlify Forms. Puedes contactarnos por correo o WhatsApp.';
      return;
    }
    button.disabled = true;
    status.textContent = 'Enviando solicitud…';
    try {
      const body = new URLSearchParams(new FormData(form));
      const response = await fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: body.toString() });
      if (!response.ok) throw new Error('Delivery not confirmed');
      const type = form.elements.tipo.value;
      const service = form.elements.servicio.value;
      conversion('form_success', { type, service });
      const events = { cotizacion: 'quote_request', diagnostico: 'diagnostic_request', reunion: 'meeting_request', capacitacion: 'training_request', demo: 'demo_request' };
      if (events[type]) conversion(events[type], { service });
      // A meeting request is never counted as a confirmed booking.
      try { sessionStorage.removeItem(campaignKey); } catch { /* Optional storage. */ }
      location.assign('/gracias/');
    } catch {
      status.textContent = 'No pudimos confirmar el envío. Intenta nuevamente o usa el correo o WhatsApp indicados.';
      button.disabled = false;
    }
  });
}
