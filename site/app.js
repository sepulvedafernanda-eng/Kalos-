'use strict';
const toggle = document.querySelector('.menu-toggle');
const menu = document.querySelector('#menu');
function closeMenu() { menu?.classList.remove('open'); toggle?.setAttribute('aria-expanded', 'false'); }
toggle?.addEventListener('click', () => { const open = toggle.getAttribute('aria-expanded') !== 'true'; toggle.setAttribute('aria-expanded', String(open)); menu.classList.toggle('open', open); });
document.addEventListener('keydown', event => { if (event.key === 'Escape' && toggle?.getAttribute('aria-expanded') === 'true') { closeMenu(); toggle.focus(); } });
menu?.addEventListener('click', event => { if (event.target.closest('a')) closeMenu(); });
// Local, non-persistent events only. No third-party tracker or personal form data.
// Future consent-controlled adapters can subscribe to kalos:conversion.
function conversion(name, details = {}) { window.dispatchEvent(new CustomEvent('kalos:conversion', { detail: { event: name, ...details } })); }
document.querySelectorAll('[data-event]').forEach(element => element.addEventListener('click', () => conversion(element.dataset.event, element.dataset.service ? { service: element.dataset.service } : {})));
const form = document.querySelector('form[name="solicitud-comercial"]');
if (form) {
  const type = new URLSearchParams(location.search).get('tipo');
  if (['diagnostico', 'cotizacion', 'tecnologia'].includes(type)) form.elements.tipo.value = type;
  form.addEventListener('submit', async event => {
    if (!window.fetch) return;
    event.preventDefault();
    const status = form.querySelector('.form-status');
    const button = form.querySelector('button[type="submit"]');
    // Netlify Forms is unavailable on local preview: never simulate successful delivery.
    if (['localhost', '127.0.0.1'].includes(location.hostname) || location.protocol === 'file:') {
      status.textContent = 'Vista de prueba: el envío requiere Netlify Forms habilitado. Puedes contactarnos por correo o WhatsApp.';
      return;
    }
    button.disabled = true;
    status.textContent = 'Enviando solicitud…';
    try {
      const data = new URLSearchParams(new FormData(form));
      const response = await fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: data.toString() });
      if (!response.ok) throw new Error('No se pudo confirmar la recepción');
      conversion('form_success', { type: form.elements.tipo.value });
      if (form.elements.tipo.value === 'cotizacion') conversion('quote_request');
      if (form.elements.tipo.value === 'diagnostico') conversion('diagnostic_request');
      location.assign('/gracias/');
    } catch (error) {
      status.textContent = 'No pudimos confirmar el envío. Intenta nuevamente o contáctanos por correo o WhatsApp.';
      button.disabled = false;
    }
  });
}
