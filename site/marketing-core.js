/* Pure business rules, shared by browser code and dependency-free Node tests. */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  root.KalosCore = api;
})(typeof window === 'object' ? window : globalThis, function () {
  'use strict';
  const events = new Set(['whatsapp_click','form_start','generate_lead','booking_click','demo_request','cta_click','service_interest']);
  const requestTypes = Object.freeze(['cotizacion','diagnostico','reunion','capacitacion','demostracion']);
  const fieldLimits = Object.freeze({nombre:100,empresa:100,email:254,telefono:20,mensaje:2000,cargo:100,rubro:100});
  function allowedQuery(params, name, allowed) {
    const values=params.getAll(name);
    return values.length===1 && allowed.includes(values[0]) ? values[0] : '';
  }
  function validateLead(data, services) {
    const errors = {};
    if (String(data.nombre || '').trim().length<2) errors.nombre = 'Escribe tu nombre.';
    if (String(data.empresa || '').trim().length<2) errors.empresa = 'Escribe el nombre de tu empresa.';
    const email = String(data.email || '').trim();
    const phone = String(data.telefono || '').trim();
    if (!email && !phone) errors.email = errors.telefono = 'Indica al menos un correo electrónico o un teléfono.';
    if (email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) errors.email = 'Revisa el formato del correo electrónico.';
    if (phone && (!/^\+[1-9][0-9 ().-]*[0-9]$/.test(phone) || phone.replace(/\D/g,'').length < 8 || phone.replace(/\D/g,'').length > 15)) errors.telefono = 'Revisa el teléfono: incluye el signo +, el código de país y entre 8 y 15 dígitos.';
    if (!services.includes(data.servicio)) errors.servicio = 'Selecciona un servicio de interés.';
    if (!data.consentimiento) errors.consentimiento = 'Necesitamos tu autorización para gestionar esta solicitud.';
    if (String(data.nombre || '').trim() && !/^[\p{L}\p{M} .’'\-]+$/u.test(String(data.nombre)) || (data.nombre && !/\p{L}/u.test(String(data.nombre)))) errors.nombre = 'Revisa el nombre: utiliza letras, espacios, puntos, apóstrofes o guiones.';
    for (const [name,limit] of Object.entries(fieldLimits)) {
      const value=String(data[name] || '');
      if (value.length>limit) errors[name]=`El máximo permitido es de ${limit} caracteres.`;
      const controls=name==='mensaje'?/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/:/[\u0000-\u001f\u007f]/;
      if (controls.test(value)) errors[name]='Elimina los caracteres de control de este campo.';
    }
    if (data.tipo!==undefined && !requestTypes.includes(data.tipo)) errors.tipo='Selecciona un motivo de consulta válido.';
    return errors;
  }
  function cleanCampaign(params) {
    const clean = {};
    for (const key of ['utm_source','utm_medium','utm_campaign','utm_content','utm_term']) {
      const value = String(params.get(key) || '').trim().slice(0,120);
      if (value && !/[@<>]|https?:|[\u0000-\u001f]/i.test(value)) clean[key] = value;
    }
    return clean;
  }
  function createEvents({ dispatch, services, seen = new Set(), remember = () => {} }) {
    return function emit(name, data = {}, onceKey = '') {
      // booking_confirmed is deliberately not emitted by the browser. It needs a verified server adapter.
      if (!events.has(name)) return false;
      const key = onceKey ? `${name}:${onceKey}` : '';
      if (key && seen.has(key)) return false;
      if (key) { seen.add(key); remember(key); }
      const safe = { event: name };
      if (services.includes(data.service)) safe.service = data.service;
      if (['cotizacion','diagnostico','reunion','capacitacion','demostracion'].includes(data.type)) safe.type = data.type;
      if (['whatsapp','web_form','google_calendar'].includes(data.channel)) safe.channel = data.channel;
      // No arbitrary string, ID, URL, UTM, contact detail or form value is forwarded.
      dispatch(safe);
      return true;
    };
  }
  function completeSubmission({ emit, id, type, service, isTest }) {
    if (isTest) return false;
    const accepted = emit('generate_lead', { service, type, channel:'web_form' }, id);
    if (type === 'demostracion') emit('demo_request', {service, type, channel:'web_form'}, id);
    return accepted;
  }
  function canSend(provider, settings, consent) {
    if (!settings.enabled) return false;
    if (provider === 'ga4') return settings.analytics_owner === 'ga4' && settings.ga4.enabled && /^G-[A-Z0-9]+$/.test(settings.ga4.measurement_id || '') && consent.analytics === true;
    if (provider === 'gtm') return settings.analytics_owner === 'gtm' && settings.gtm.enabled && /^GTM-[A-Z0-9]+$/.test(settings.gtm.container_id || '') && consent.analytics === true;
    if (provider === 'meta') return settings.meta.enabled && /^\d+$/.test(settings.meta.pixel_id || '') && consent.advertising === true;
    return false;
  }
  function createSubmissionGate() {
    let state = 'idle';
    return Object.freeze({
      start() { if (state !== 'idle') return false; state = 'pending'; return true; },
      fail() { if (state === 'pending') state = 'idle'; },
      succeed() { state = 'complete'; },
      state() { return state; }
    });
  }
  return Object.freeze({allowedQuery, requestTypes, fieldLimits, validateLead, cleanCampaign, createEvents, completeSubmission, canSend, createSubmissionGate});
});
