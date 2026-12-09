"""Shared commercial form: contact and campaigns use exactly the same Netlify contract."""
import html,os

def esc(value):return html.escape(str(value),quote=True)

def render_form(labels,service='',kind='cotizacion',campaign='',consent_version='2026-12-v3'):
 test='real' if os.environ.get('CONTEXT')=='production' else 'test'
 kinds={'cotizacion':'Solicitar cotización','diagnostico':'Solicitar diagnóstico','reunion':'Agendar reunión exploratoria','capacitacion':'Consultar capacitaciones','demo':'Solicitar demostración'}
 def selected(actual,expected):return ' selected' if actual==expected else ''
 def field(name,label,typ='text',auto='off',required=False,limit=150):
  constraints={'nombre':r" pattern="+'"'+r"[\p{L}\p{M} .’'\-]+"+'"', 'email':" pattern="+'"'+r"[^\s@]+@[^\s@]+\.[^\s@]+"+'"', 'telefono':" pattern="+'"'+r"[+\(\)0-9 .\-]{7,40}"+'"'}.get(name,'')
  return f'<div class="form-field"><label>{label}<input name="{name}" type="{typ}" autocomplete="{auto}" maxlength="{limit}"{constraints}'+(' required' if required else '')+f' aria-describedby="error-{name}"></label><span class="field-error" id="error-{name}" data-error-for="{name}"></span></div>'
 fields=field('nombre','Nombre *',auto='name',required=True,limit=100)+field('empresa','Empresa *',auto='organization',required=True)+field('email','Correo electrónico',typ='email',auto='email',limit=200)+field('telefono','Teléfono',typ='tel',auto='tel',limit=40)
 purpose=''.join(f'<option value="{key}"{selected(key,kind)}>{label}</option>' for key,label in kinds.items())
 services='<option value="">Selecciona un servicio</option>'+''.join(f'<option value="{key}"{selected(key,service)}>{esc(label)}</option>' for key,label in labels.items())
 hidden={'form-name':'solicitud-comercial','tipo_origen':kind,'campana_pagina':campaign,'campaign_id':'','lead_id':'','submitted_at':'','source_channel':'web_form','submission_kind':test,'consent_version':consent_version,'curso':'','categoria':'','landing_path':'','utm_source':'','utm_medium':'','utm_campaign':'','utm_content':'','utm_term':''}
 return '''<form id="solicitud" name="solicitud-comercial" method="POST" action="/gracias/" data-netlify="true" netlify-honeypot="bot-field" data-netlify-honeypot="bot-field" data-lead-form>
 <h2>Cuéntanos qué necesitas.</h2><p class="form-note">* Obligatorio. Puedes dejarnos correo o teléfono: basta con uno.</p>
 <p class="test-note" data-test-note hidden>Vista de prueba: esta solicitud se registrará como prueba y no contará como un prospecto comercial.</p>
 <div class="form-errors" role="alert" tabindex="-1" hidden></div>
 <p class="honeypot" aria-hidden="true"><label>No completar<input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
 '''+''.join(f'<input type="hidden" name="{key}" value="{esc(value)}">' for key,value in hidden.items())+f'''<div class="form-grid">{fields}
 <p class="full contact-help" id="contact-help">Indica al menos un correo válido o un teléfono con código de país.</p>
 <noscript><label>Correo o teléfono de contacto *<input name="contacto_sin_js" required maxlength="200" autocomplete="off"></label><p>Sin JavaScript, completa también este dato de contacto y conserva la confirmación del proveedor. Puedes usar WhatsApp como alternativa.</p></noscript>
 <div class="form-field"><label>Servicio de interés *<select name="servicio" required aria-describedby="error-servicio">{services}</select></label><span class="field-error" id="error-servicio" data-error-for="servicio"></span></div>
 <label>Motivo de la consulta<select name="tipo">{purpose}</select></label>
 <label class="full">Mensaje (opcional)<textarea name="mensaje" rows="3" maxlength="4000" aria-describedby="error-mensaje" placeholder="Puedes indicar tu necesidad y el plazo que tienes en mente."></textarea></label><span class="field-error full" id="error-mensaje" data-error-for="mensaje"></span></div>
 <details class="optional-fields"><summary>Agregar cargo y rubro (opcional)</summary><div class="form-grid">'''+field('cargo','Cargo',auto='organization-title',limit=100)+field('rubro','Rubro')+'''</div></details>
 <label class="consent"><input type="checkbox" name="consentimiento" value="aceptado" required aria-describedby="error-consentimiento"><span>Autorizo a KALOS SpA a tratar estos datos para responder y gestionar mi solicitud según la <a href="/privacidad/">política de privacidad</a>. *</span></label><span class="field-error" id="error-consentimiento" data-error-for="consentimiento"></span>
 <p class="form-note">No incluyas información sensible o de terceros. Este consentimiento no autoriza publicidad.</p>
 <button type="submit" class="button">Enviar solicitud</button><p class="form-status" role="status" aria-live="polite"></p></form>'''
