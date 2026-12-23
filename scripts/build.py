from pathlib import Path
import re, json, html, os
ROOT=Path(__file__).resolve().parents[1]; SITE=ROOT/'site'

old=(SITE/'index.html').read_text()
logo=re.search(r'<img src="data:image/png;base64,([^" ]+)"',old)
if logo:
 import base64
 (SITE/'images/logo-original.png').write_bytes(base64.b64decode(logo[1]))
from urllib.parse import urlencode, urlsplit
from commercial import render_form

def read_content(name):
 return json.loads((ROOT/'content'/f'{name}.json').read_text())
services=read_content('services')
digital=read_content('digital-services')
digital_by_id={p['id']:p for p in digital}
products=read_content('products')
media=read_content('media')
settings=read_content('settings')
BASE=settings['site']['production_url'].rstrip('/')
base_parts=urlsplit(BASE)
if base_parts.scheme!='https' or not base_parts.hostname or base_parts.username or base_parts.password or base_parts.query or base_parts.fragment or base_parts.path or 'deploy-preview-' in base_parts.hostname:raise ValueError('Use the final production HTTPS origin, never a preview URL')
turnstile_flag=os.environ.get('TURNSTILE_ENABLED','false')
if turnstile_flag not in ['true','false']:raise ValueError('TURNSTILE_ENABLED must be true or false')
turnstile={**settings['security']['turnstile'],'enabled':turnstile_flag=='true'}
if turnstile['enabled'] and (turnstile['site_key']=='SITE_KEY_AQUI' or not re.fullmatch(r'[A-Za-z0-9_-]{3,100}',turnstile['site_key'])):raise ValueError('Configure a real Turnstile site key before enabling it')
settings['security']['turnstile']=turnstile
retention=settings['privacy']['retention_months']
if not isinstance(retention,int) or not 1<=retention<=120:raise ValueError('Review the retention period in months')
public_email=settings.get('contact',{}).get('public_email')
if public_email is not None and not re.fullmatch(r'[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}',public_email):raise ValueError('Invalid public contact email')
def contact_link(css=''):
 href='mailto:'+public_email if public_email else '/contacto/#solicitud'
 label=public_email or 'Formulario de contacto'
 return '<a'+(' class="'+css+'"' if css else '')+' href="'+html.escape(href,quote=True)+'">'+html.escape(label)+'</a>'
booking_url=settings['booking']['appointment_url']
proposed_minutes=int(settings['booking']['proposed_duration_minutes'])
if not 5<=proposed_minutes<=120:raise ValueError('Meeting duration must be between 5 and 120 minutes')
if booking_url:
 parsed=urlsplit(booking_url)
 if parsed.scheme!='https' or parsed.hostname not in ['calendar.google.com','calendar.app.google'] or parsed.username or parsed.password:
  raise ValueError('Appointment URL must be an official Google Calendar HTTPS booking URL')
public_config={**settings,'build_context':os.environ.get('CONTEXT','local'),'services':list(services)+list(digital_by_id)+['formacion','capacitacion','seremiok','kalostasks','tecnologia','otro']}
(SITE/'config.js').write_text('window.KALOS_CONFIG = Object.freeze('+json.dumps(public_config,ensure_ascii=False).replace('<','\\u003c')+');\n')
nav=[('consultoria','Consultoría'),('formacion','Formación empresarial'),('tecnologia','Tecnología'),('nosotros','Nosotros'),('recursos','Recursos')]
SERVICE_LABELS={**{k:v['name'] for k,v in services.items()},**{p['id']:p['name'] for p in digital},'formacion':'Formación empresarial','capacitacion':'Capacitación','seremiok':'SeremiOK','kalostasks':'KalosTasks','tecnologia':'Tecnología','otro':'Necesito orientación'}
def link(k):return '/'+k+'/'
def cta(label='Solicitar diagnóstico',kind='diagnostico',cls='button',service='',course=''):
 if kind=='reunion':return booking_link(service,cls)
 params={k:v for k,v in {'tipo':kind,'servicio':service,'curso':course}.items() if v}
 return f'<a class="{cls}" href="/contacto/?{html.escape(urlencode(params),quote=True)}" data-event="cta_click" data-service="{service}" data-type="{kind}">{html.escape(label)}</a>'
def whatsapp(service='',kind=''):
 subject=SERVICE_LABELS.get(service,'los servicios de KALOS')
 intent={'cotizacion':'solicitar una cotización','diagnostico':'solicitar un diagnóstico','demostracion':'coordinar una demostración','capacitacion':'consultar por formación empresarial','reunion':f'coordinar una reunión exploratoria de {proposed_minutes} minutos'}.get(kind,'consultar')
 return 'https://wa.me/56987695102?'+urlencode({'text':f'Hola, quisiera {intent} sobre {subject}.'})
def booking_link(service='',cls='button'):
 href=booking_url or whatsapp(service,'reunion')
 channel='google_calendar' if booking_url else 'whatsapp'
 return f'<a class="{cls}" href="{html.escape(href,quote=True)}" data-event="booking_click" data-service="{service}" data-channel="{channel}">Agendar reunión exploratoria</a>'
def consent_dialog():
 return '<dialog id="measurement-dialog" aria-labelledby="measurement-title"><h2 id="measurement-title">Preferencias de medición</h2><p>Tu elección no afecta la atención de tu consulta. En esta versión no hay herramientas de terceros activas.</p><label class="consent"><input type="checkbox" name="analytics"><span>Autorizar analítica de uso</span></label><label class="consent"><input type="checkbox" name="advertising"><span>Autorizar medición publicitaria</span></label><div class="actions"><button type="button" class="button" data-save-consent>Guardar preferencias</button><button type="button" class="button secondary" data-reject-consent>Rechazar todo</button></div><button type="button" class="text-button" data-close-consent>Cerrar sin cambiar</button></dialog>'
def nav_html(slug):
 current=lambda k:' aria-current="page"' if slug==k else ''
 active=' active' if slug in services else ''
 children=''.join(f'<a href="/{k}/"{current(k)} data-event="service_interest" data-service="{k}">{v["name"]}</a>' for k,v in services.items())
 return f'<details class="nav-dropdown{active}"><summary>Consultoría<span aria-hidden="true" class="chevron"></span></summary><div class="dropdown-panel"><span class="dropdown-caption">CONSULTORÍA ESPECIALIZADA</span>{children}<a href="/contacto/?tipo=diagnostico&amp;servicio=consultoria" class="dropdown-cta">Solicitar diagnóstico</a></div></details>'+''.join(f'<a href="{link(k)}"{current(k)}>{v}</a>' for k,v in nav if k!='consultoria')
def shell(slug,title,description,body,noindex=False,service="",kind=""):
 body=body.replace('20 minutos',f'{proposed_minutes} minutos')
 description=description.replace('20 minutos',f'{proposed_minutes} minutos')
 path='/' if not slug else link(slug)
 current=lambda k:' aria-current="page"' if slug==k else ''
 social_image='formacion.webp' if slug.startswith('formacion') else 'kalos-logo-completo.webp' if slug.startswith('tecnologia') or not slug else 'auditoria-industrial.webp'
 data={'@context':'https://schema.org','@type':'ProfessionalService','name':'Kalos SpA','url':BASE,'areaServed':{'@type':'Country','name':'Chile'},'description':description,'sameAs':['https://www.linkedin.com/in/fernanda-sepulveda-inocuidad/']}
 body=body.replace('{{CONTACT_LINK}}',contact_link()).replace('{{RETENTION_MONTHS}}',str(retention)).replace('{{TURNSTILE_PRIVACY}}', 'La protección antispam utiliza Cloudflare Turnstile. Cloudflare procesa información técnica del navegador para verificar el envío, conforme a su política de privacidad.' if turnstile['enabled'] else 'La integración antispam con Cloudflare Turnstile está preparada, pero no está activa en esta versión y no carga recursos de Cloudflare.')
 captcha_script='<script defer src="https://challenges.cloudflare.com/turnstile/v0/api.js"></script>' if turnstile['enabled'] and 'data-lead-form' in body else ''
 schema=json.dumps(data,ensure_ascii=False).replace('<','\\u003c')
 out=f'''<!doctype html><html lang="es-CL" class="no-js"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} | KALOS SpA</title><meta name="description" content="{html.escape(description,quote=True)}"><meta name="robots" data-indexable="{str(not noindex).lower()}" content="{'noindex,follow' if noindex else 'index,follow,max-image-preview:large'}"><meta name="theme-color" content="#0B1F3A"><link rel="canonical" href="{BASE}{path}"><meta property="og:type" content="website"><meta property="og:locale" content="es_CL"><meta property="og:title" content="{title} | KALOS SpA"><meta property="og:description" content="{html.escape(description,quote=True)}"><meta property="og:url" content="{BASE}{path}"><meta property="og:image" content="{BASE}/images/{social_image}"><meta name="twitter:card" content="summary_large_image"><link rel="icon" href="/images/kalos-simbolo.webp"><link rel="preload" href="/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/styles.css"><script defer src="/config.js"></script><script defer src="/marketing-core.js"></script>{captcha_script}<script defer src="/app.js"></script><script type="application/ld+json">{schema}</script></head><body><a class="skip" href="#contenido">Saltar al contenido</a><header><div class="wrap header"><a class="brand" href="/"><img src="/images/kalos-simbolo.webp" width="40" height="40" alt=""><span>KALOS <b>SpA</b><small>CONSULTORÍA · FORMACIÓN · TECNOLOGÍA</small></span></a><button class="menu-toggle" aria-expanded="false" aria-controls="menu">Menú</button><nav id="menu" aria-label="Navegación principal">{nav_html(slug)}<a class="nav-contact" href="/contacto/"{current('contacto')}>Conversemos</a></nav></div></header><main id="contenido">{body}</main><footer><div class="wrap footer-grid"><div><a class="brand light" href="/">KALOS <small>SpA</small></a><p>Consultoría, formación y tecnología.<br>Criterio técnico para crecer.</p><p>Chile · Atención presencial y online</p></div><div><h2>Explora</h2>{''.join(f'<a href="{link(k)}">{v}</a>' for k,v in nav)}</div><div><h2>Hablemos</h2><a href="{whatsapp(service,kind)}" data-event="whatsapp_click" data-service="{service}">+56 9 8769 5102</a>{contact_link()}<a href="https://www.linkedin.com/in/fernanda-sepulveda-inocuidad/" rel="noopener noreferrer" target="_blank">LinkedIn · Fernanda Sepúlveda</a><a href="/privacidad/">Privacidad y datos personales</a></div></div><div class="wrap foot-bottom"><span>© 2026 KALOS SpA</span><button type="button" class="text-button" data-open-consent>Preferencias de medición</button></div></footer>{consent_dialog()}<a class="whatsapp" href="{whatsapp(service,kind)}" data-event="whatsapp_click" data-service="{service}" aria-label="Conversemos por WhatsApp"><svg viewBox="0 0 24 24" width="23" height="23" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M20 11.5a8 8 0 0 1-11.8 7L4 20l1.4-4.1A8 8 0 1 1 20 11.5Z"/><path d="M9 7.5c-2 2.5 2.5 7 5 6l1-1-2-1-1 1-2-2 1-1-1-2Z"/></svg><span>Conversemos</span></a></body></html>'''
 dest=SITE/(slug+'/index.html' if slug else 'index.html');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(out)
def intro(label,title,text):return f'<section class="page-intro wrap"><p class="eyebrow">{label}</p><h1>{title}</h1><p class="lede">{text}</p></section>'
def band(service="",kind="diagnostico",label="Solicitar diagnóstico"):return '<section class="cta-band"><div class="wrap"><div><p class="eyebrow">El siguiente paso</p><h2>Definamos el siguiente paso<br>para tu organización.</h2></div>'+cta(label,kind,service=service)+'</div></section>'

def esc(value):
 return html.escape(str(value),quote=True)

def ul(items,cls='detail-list'):
 return f'<ul class="{cls}">'+''.join(f'<li>{esc(item)}</li>' for item in items)+'</ul>'

def photo(key,cls='',priority=False):
 item=media[key]
 loading='fetchpriority="high"' if priority else 'loading="lazy"'
 srcset=', '.join(f'{x["src"]} {x["width"]}w' for x in item.get('srcset',[]))
 sizes='(min-width:1467px) 1320px, 90vw' if key=='formacion' else '(max-width:700px) 90vw, (min-width:1467px) 610px, 43vw'
 responsive=f' srcset="{srcset}" sizes="{sizes}"' if srcset else ''
 return f'<img class="{cls}" src="{item["src"]}" alt="{esc(item["alt"])}" width="{item["width"]}" height="{item["height"]}" {loading} decoding="async"{responsive}>'

def faq(items):
 return '<section class="wrap section faq"><div><p class="eyebrow">ANTES DE COMENZAR</p><h2>Preguntas frecuentes</h2></div><div>'+''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q,a in items)+'</div></section>'

def cases_html():
 cases=read_content('cases')
 approved=[c for c in cases if c.get('approved') and c.get('source') and all(c.get(k) for k in ['title','industry','initial_situation','challenge','intervention','results'])]
 if not approved:return ''
 out='<section class="section wrap"><p class="eyebrow">CASOS DE ÉXITO</p><h2>Del desafío a la evidencia.</h2><div class="case-list">'
 for c in approved:
  out+=f'<article class="case"><p class="eyebrow">{esc(c["industry"])}</p><h3>{esc(c["title"])}</h3><dl>'
  for key,label in [('initial_situation','Situación inicial'),('challenge','Desafío'),('intervention','Intervención'),('results','Resultados')]:out+=f'<dt>{label}</dt><dd>{esc(c[key])}</dd>'
  out+='</dl>'
  for metric in c.get('metrics',[]):
   if metric.get('verified') and metric.get('source'):out+=f'<p class="verified-metric">{esc(metric["label"])}: {esc(metric["value"])}</p>'
  out+='</article>'
 return out+'</div></section>'

def team_html():
 out=''
 for member in read_content('team')['members']:
  if not member.get('approved') or not member.get('source'):continue
  portrait=f'<img class="team-photo" src="{esc(member["photo"])}" alt="{esc(member["name"])}" width="440" height="550" loading="lazy">' if member.get('photo') else '<div class="monogram" aria-hidden="true">FS</div>'
  out+=f'<article class="profile">{portrait}<p class="eyebrow">DIRECCIÓN EJECUTIVA Y TÉCNICA</p><h2>{esc(member["name"])}</h2><p class="role">{esc(member["role"])}</p><p>{esc(member["experience"])}</p>'+ul(member['specialties'],'specialties')
  for key,label in [('education','Formación académica'),('certifications','Certificaciones y formación especializada')]:
   approved=[e for e in member.get(key,[]) if e.get('approved') and e.get('source') and e.get('status') in ['finalizado','en_curso']]
   if approved:
    out+=f'<h3>{label}</h3><ul>'
    for e in approved:out+=f'<li>{esc(e["name"])} <span class="status-label">{"Finalizado" if e["status"]=="finalizado" else "En curso"}</span></li>'
    out+='</ul>'
  out+=f'<a class="text-link" href="{esc(member["linkedin"])}" rel="noopener noreferrer" target="_blank">Ver perfil profesional en LinkedIn</a></article>'
 return out

def digital_cards(prefix, ids=None):
 chosen=[p for p in digital if p['route'].startswith(prefix+'/') and (ids is None or p['id'] in ids)]
 return '<div class="business-lines">'+''.join(f'<article><h3><a href="/{esc(p["route"])}/">{esc(p["name"])}</a></h3><p>{esc(p["intro"])}</p><a class="text-link" href="/{esc(p["route"])}/">Conocer más</a></article>' for p in chosen)+'</div>'

home='''<section class="hero hero-v2"><div class="wrap hero-grid"><div class="hero-copy"><p class="eyebrow"><span class="line"></span> KALOS SpA · CONSULTORÍA · FORMACIÓN · TECNOLOGÍA</p><h1>Transformamos procesos e <em>impulsamos la innovación.</em></h1><p>Consultoría especializada, formación empresarial y soluciones tecnológicas para organizaciones que buscan mejorar su gestión, fortalecer equipos y adoptar nuevas capacidades.</p><div class="actions">'''+cta()+'''<a class="button secondary" href="#lineas">Explorar soluciones</a></div><p class="hero-note">Chile · Empresas y organizaciones de distintos sectores</p></div><figure class="hero-visual">'''+photo('auditoria-industrial',priority=True)+'''<figcaption><span>CRITERIO TÉCNICO EN TERRENO</span><strong>Del diagnóstico<br>a la implementación.</strong></figcaption></figure></div></section><section class="credentials"><div class="wrap credentials-grid"><div><strong>+14 años</strong><span>de experiencia profesional</span></div><div><strong>BPM · HACCP</strong><span>Gestión de inocuidad alimentaria</span></div><div><strong>ISO 9001 · ISO 22000</strong><span>Implementación y auditorías</span></div><div><strong>Atención en Chile</strong><span>Presencial y online, según alcance</span></div></div></section><section id="lineas" class="section wrap"><div class="section-heading"><div><p class="eyebrow">TRES LÍNEAS. UNA VISIÓN INTEGRAL.</p><h2>El apoyo que necesitas.<br>En la etapa que estás.</h2></div><p>Identificamos la necesidad y definimos un alcance concreto para trabajar con tu organización.</p></div><div class="business-lines"><article><p class="eyebrow">GESTIÓN Y CUMPLIMIENTO</p><h3>Consultoría</h3><p>Inocuidad, auditorías y asuntos regulatorios. De la brecha identificada a un plan de acción.</p><div class="line-links"><a href="/consultoria/">Calidad e inocuidad</a><a href="/auditorias/">Auditorías</a><a href="/asuntos-regulatorios/">Asuntos regulatorios</a></div></article><article><p class="eyebrow">CONOCIMIENTO EN LA PRÁCTICA</p><h3>Formación empresarial</h3><p>Necesidades, objetivos y contenidos alineados con el trabajo de tu equipo.</p><div class="line-links"><a href="/formacion/">Explorar áreas de formación</a><a href="/capacitacion/">Capacitación en alimentos y calidad</a><a href="/formacion/inteligencia-artificial/">Inteligencia artificial y Copilot</a><a href="/formacion/ciberseguridad/">Ciberseguridad</a></div></article><article><p class="eyebrow">HERRAMIENTAS PARA LA GESTIÓN</p><h3>Tecnología</h3><p>Consultoría en IA, automatización, transformación digital, seguridad y software empresarial.</p><div class="line-links"><a href="/tecnologia/seremiok/">SeremiOK</a><a href="/tecnologia/kalostasks/">KalosTasks</a><a href="/tecnologia/consultoria-ia/">Consultoría en IA</a><a href="/tecnologia/automatizacion/">Automatización</a><a href="/tecnologia/ciberseguridad/">Ciberseguridad</a><a href="/tecnologia/">Todos los servicios tecnológicos</a></div></article></div></section><section class="editorial-band"><div class="wrap editorial-grid"><figure>'''+photo('laboratorio')+'''<figcaption>Imagen de contexto · Análisis y control de calidad</figcaption></figure><div><p class="eyebrow">CONSULTORÍA CON APLICACIÓN REAL</p><h2>Que el sistema funcione<br>más allá del documento.</h2><p>Revisamos procesos y evidencias. Priorizamos las brechas y acompañamos a las personas que necesitan aplicar los controles.</p><ul class="plain-list"><li>Procedimientos conectados con la operación</li><li>Registros y responsabilidades definidos</li><li>Seguimiento de acciones de mejora</li></ul><a class="text-link" href="/consultoria/">Conocer la consultoría</a></div></div></section><section class="section wrap"><div class="section-heading"><div><p class="eyebrow">TECNOLOGÍA KALOS</p><h2>La información organizada.<br>El trabajo a la vista.</h2></div><a class="text-link" href="/tecnologia/">Explorar tecnología</a></div><div class="product-grid">'''+''.join(f'<article class="product-detail"><p class="eyebrow">SOFTWARE KALOS</p><h3>{esc(p["name"])}</h3><p>{esc(p["tagline"])}</p><a class="text-link" href="/tecnologia/{p["id"]}/">Conocer {esc(p["name"])}</a></article>' for p in products)+'''</div></section><section class="industries"><div class="wrap split"><div><p class="eyebrow">CÓMO TRABAJAMOS</p><h2>Primero comprender.<br>Después implementar.</h2><p>La misma exigencia técnica, con un plan proporcional a tu organización.</p></div><ol class="method-list"><li><strong>Diagnóstico</strong><span>Situación actual, procesos y necesidades.</span></li><li><strong>Evaluación de brechas</strong><span>Riesgos y prioridades de intervención.</span></li><li><strong>Plan de trabajo</strong><span>Alcance, entregables y responsables.</span></li><li><strong>Implementación</strong><span>Documentación, controles y acompañamiento.</span></li><li><strong>Seguimiento</strong><span>Evidencias y mejora continua.</span></li></ol></div></section><section class="section wrap industries-compact"><p class="eyebrow">INDUSTRIAS Y ORGANIZACIONES</p><h2>Una mirada ajustada a tu operación.</h2><ul class="sector-tags"><li>Plantas elaboradoras</li><li>Servicios de alimentación</li><li>Distribuidores de alimentos</li><li>Restaurantes y cadenas</li><li>Panaderías y pastelerías</li><li>Emprendimientos alimentarios</li><li>Instituciones educacionales</li><li>Servicios profesionales</li><li>Equipos administrativos y TI</li><li>Otros sectores con sistemas de gestión</li></ul></section>'''+cases_html()+band('consultoria')
shell('', 'Consultoría, formación y tecnología para empresas en Chile','KALOS SpA: consultoría en calidad e inocuidad, capacitación corporativa, inteligencia artificial, automatización y servicios tecnológicos en Chile.',home,service='consultoria')

for key,s in services.items():
 body=intro(s['name'],esc(s['title']),esc(s['intro']))+f'<section class="wrap service-overview"><div class="service-summary"><h2>¿Qué necesita resolver<br>tu organización?</h2><p>{esc(s["problem"])}</p><h3>Para quién está pensado</h3><p>{esc(s["audience"])}</p><div class="actions">'+cta('Solicitar cotización','cotizacion',service=key)+f'<a class="text-link" data-event="whatsapp_click" data-service="{key}" href="{whatsapp(key,"cotizacion")}">Consultar por WhatsApp</a></div></div><figure>'+photo(s['image'])+'<figcaption>Imagen de contexto · Gestión y control de calidad</figcaption></figure></section><section class="section wrap split"><div><p class="eyebrow">ALCANCE DEL SERVICIO</p><h2>Qué podemos trabajar.</h2>'+ul(s['includes'])+'</div><div><p class="eyebrow">ENTREGABLES</p><h2>Qué recibe tu empresa.</h2>'+ul(s['deliverables'])+'<p class="scope-note">Los entregables, plazos y modalidad se acuerdan en la propuesta.</p></div></section><section class="industries"><div class="wrap"><p class="eyebrow">METODOLOGÍA</p><h2>Así avanzamos.</h2><ol class="process process-four">'+''.join(f'<li><h3>{esc(title)}</h3><p>{esc(text)}</p></li>' for title,text in s['steps'])+'</ol></div></section><section class="section wrap benefits"><div><p class="eyebrow">BENEFICIOS ESPERADOS</p><h2>Para tomar mejores decisiones.</h2></div>'+ul(s['benefits'])+'</section>'+faq(s['faq'])+band(key,'cotizacion','Solicitar cotización')
 shell(key,s['name'],s['description'],body,service=key,kind='cotizacion')

course_data=read_content('courses'); categories=course_data['categories']
confirmed=[c for c in course_data['courses'] if c.get('approved') and c.get('source') and c.get('available')]
filters='<div class="course-filters" role="group" aria-label="Filtrar catálogo">'+''.join(f'<button type="button" class="filter-button" data-category="{esc(c)}" aria-pressed="{str(i==0).lower()}">{esc(c)}</button>' for i,c in enumerate(['Todas',*categories]))+'</div>'
catalog='<section id="catalogo" class="section wrap catalog"><div class="section-heading"><div><p class="eyebrow">FORMACIÓN EMPRESARIAL</p><h2>Conversemos sobre<br>lo que tu equipo necesita.</h2></div><p>Explora las áreas de interés. Cada programa se confirma mediante una propuesta con sus objetivos, duración y modalidad.</p></div>'+filters+'<p class="catalog-status" role="status" aria-live="polite"></p><div class="course-grid">'
for c in confirmed:
 catalog+=f'<article class="course" data-course-category="{esc(c["category"])}"><p class="eyebrow">{esc(c["category"])}</p><h3>{esc(c["name"])}</h3><p>{esc(c["description"])}</p><dl><dt>Duración</dt><dd>{esc(c.get("duration") or "A definir en la propuesta")}</dd><dt>Modalidad</dt><dd>{esc(c.get("modality") or "A definir")}</dd><dt>Dirigido a</dt><dd>{esc(c["audience"])}</dd></dl>'+ul(c['contents'])
 if c.get('sence_confirmed') and c.get('sence_code'):catalog+=f'<p>Código SENCE confirmado: {esc(c["sence_code"])}</p>'
 if c.get('page'):catalog+=f'<a class="text-link" href="/{esc(c["page"])}/">Ver programa</a>'
 catalog+=cta('Cotizar este programa','capacitacion',service='formacion',course=c['id'])+'</article>'
catalog+='</div><div class="catalog-empty"><p class="eyebrow">PROGRAMA A MEDIDA</p><h3>Definamos objetivos y contenidos.</h3><p>No hay programas con fechas y condiciones publicadas en esta área. Cuéntanos el tema, el público y el resultado que necesitas trabajar.</p>'+cta('Consultar formación','capacitacion',service='formacion')+'</div></section>'
shell('formacion','Formación empresarial y catálogo de capacitaciones','Áreas de formación empresarial de KALOS: inocuidad, calidad, auditorías, liderazgo, regulación, inteligencia artificial y ciberseguridad.',intro('FORMACIÓN EMPRESARIAL','Conocimiento que se aplica<br>al trabajo de tu equipo.','Partimos de una necesidad concreta. Definimos objetivos, contenidos y condiciones antes de confirmar un programa.')+'<section class="wrap formation-image">'+photo('formacion',priority=True)+'</section>'+ '<section class="wrap section"><h2>Formación tecnológica para empresas</h2>'+digital_cards('formacion')+'</section>'+catalog+band('formacion','capacitacion','Consultar capacitaciones'),service='formacion',kind='capacitacion')
shell('capacitacion','Capacitación en inocuidad y calidad alimentaria','Capacitación empresarial en manipulación de alimentos, BPM, HACCP y auditorías: diagnóstico de necesidades y propuesta para tu equipo.',intro('CAPACITACIÓN ESPECIALIZADA','Del procedimiento<br>a la práctica cotidiana.','Fortalece conocimientos y criterios de trabajo en inocuidad, calidad y cumplimiento sanitario.')+'<section class="wrap section compact split"><div><h2>Aprender desde los desafíos de la operación.</h2><p>Un procedimiento requiere comprensión para aplicarse. Revisamos las necesidades del equipo y proponemos objetivos y contenidos vinculados a sus tareas.</p><h3 class="spaced-small">Áreas de especialidad</h3>'+ul(['Manipulación de alimentos y BPM','HACCP e inocuidad alimentaria','Limpieza y desinfección','Auditorías internas y cumplimiento sanitario'])+'</div><div><h2>Una propuesta antes de comenzar.</h2>'+ul(['Levantamiento de necesidades del equipo','Objetivos y público objetivo','Contenidos y metodología de formación','Duración, modalidad y condiciones por confirmar'])+'<p class="scope-note">No se publican cursos, precios ni códigos SENCE sin confirmación. Si necesitas una modalidad específica, inclúyela en tu consulta.</p>'+cta('Consultar capacitación','capacitacion',service='capacitacion')+'</div></section>'+faq([('¿Hay cursos con inscripción abierta?','Los programas disponibles y sus condiciones se confirman directamente. Puedes consultar por un tema o solicitar una propuesta para tu empresa.'),('¿La capacitación puede acceder a SENCE?','Debe revisarse para cada programa y modalidad. No se atribuye código SENCE ni elegibilidad sin confirmación.')])+'<section class="wrap notice"><h2>Más áreas de formación</h2><p>Explora también liderazgo, inteligencia artificial y ciberseguridad para revisar las necesidades de tu equipo.</p><a class="text-link" href="/formacion/">Ir a formación empresarial</a></section>'+band('capacitacion','capacitacion','Consultar capacitación'),service='capacitacion',kind='capacitacion')

technology=intro('TECNOLOGÍA','Inteligencia artificial, automatización y transformación digital.','Consultoría tecnológica para organizaciones de distintos sectores: soluciones a medida, seguridad y software para ordenar y mejorar procesos.')+'<section class="wrap section compact"><h2>Servicios tecnológicos</h2>'+digital_cards('tecnologia')+'</section>'+'<section class="wrap section compact product-grid">'+''.join(f'<article class="product-detail" id="{p["id"]}"><p class="eyebrow">SOFTWARE KALOS</p><h2>{esc(p["name"])}</h2><p>{esc(p["description"])}</p><a class="text-link" href="/tecnologia/{p["id"]}/">Explorar {esc(p["name"])}</a></article>' for p in products)+'</section><section id="servicios-digitales" class="industries"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">SERVICIOS DIGITALES</p><h2>El proceso define<br>la herramienta.</h2></div><p>Revisamos qué conviene digitalizar y qué requiere una intervención especializada.</p></div><div class="split"><article class="service-ownership"><p class="eyebrow">SERVICIOS PROPIOS · KALOS</p><h3>Digitalización y gestión</h3>'+ul(['Digitalización de registros y gestión documental','Automatización de procesos y seguimiento','Inteligencia artificial aplicada a la gestión empresarial'])+cta('Consultar proyecto digital','diagnostico',service='tecnologia')+'</article><article class="service-ownership partner"><p class="eyebrow">CON PARTNERS ESPECIALIZADOS</p><h3>Seguridad y continuidad</h3>'+ul(['Diagnóstico y apoyo en ISO 27001','Seguridad de la información y ciberseguridad','Continuidad operacional y servicios TI','Gestión y protección de datos personales'])+'<p class="scope-note">La participación de partners y sus responsabilidades se definen en la propuesta.</p>'+cta('Consultar proyecto especializado','reunion',service='tecnologia')+'</article></div></div></section>'+band('tecnologia','reunion','Coordinar una reunión')
technology+='<section class="wrap section"><p class="eyebrow">DOS NECESIDADES DISTINTAS</p><h2>Elige qué necesitas organizar.</h2><div class="comparison-table"><table><caption>Diferencias entre las soluciones KALOS</caption><thead><tr><th scope="col">Solución</th><th scope="col">Ámbito principal</th><th scope="col">Procesos documentados</th></tr></thead><tbody><tr><th scope="row">SeremiOK</th><td>Gestión documental, inocuidad y cumplimiento</td><td>Versiones documentales, HACCP, auditorías, no conformidades e indicadores</td></tr><tr><th scope="row">KalosTasks</th><td>Organización del trabajo y los equipos</td><td>Responsables, avance, subtareas, pausas, bloqueos y supervisión</td></tr></tbody></table></div><p class="scope-note">Revisa el alcance de cada producto en una demostración. No se publican funcionalidades en desarrollo ni disponibilidad operativa sin confirmación.</p></section>'
shell('tecnologia','Consultoría tecnológica, IA y automatización en Chile','Consultoría de inteligencia artificial, automatización, agentes IA, transformación digital, ciberseguridad, ISO 27001 y software empresarial.',technology,service='tecnologia')
for p in digital:
 prefix=p['route'].split('/')[0]
 parent_label='Formación empresarial' if prefix=='formacion' else 'Tecnología'
 related=[]
 for key in p['related']:
  if key in digital_by_id:
   r=digital_by_id[key];related.append((r['route'],r['name']))
  else:
   product=next(x for x in products if x['id']==key)
   related.append(('tecnologia/'+key,product['name']))
 related_html='<section class="wrap section"><h2>Soluciones relacionadas</h2><div class="line-links">'+''.join(f'<a href="/{esc(route)}/">{esc(label)}</a>' for route,label in related)+'</div></section>'
 body='<nav class="wrap digital-breadcrumb" aria-label="Ruta de navegación"><a href="/'+prefix+'/">'+parent_label+'</a> · <span aria-current="page">'+esc(p['name'])+'</span></nav>'+intro(parent_label.upper(),esc(p['title']),esc(p['intro']))
 body+='<section class="wrap service-overview digital-overview"><div class="service-summary"><h2>Para quién está pensado</h2><p>'+esc(p['audience'])+'</p><div class="actions">'+cta('Solicitar propuesta',p['kind'],service=p['id'])+booking_link(p['id'],'button secondary')+'</div></div><aside class="service-ownership"><h2>Cómo trabajamos</h2><p>Levantamos necesidades, acordamos objetivos y alcance, implementamos o formamos al equipo y revisamos los resultados.</p><p class="scope-note">'+esc(p['note'])+'</p></aside></section>'
 body+='<section class="section wrap split"><div><h2>Qué podemos trabajar</h2>'+ul(p['scope'])+'</div><div><h2>Entregables</h2>'+ul(p['deliverables'])+'</div></section>'+faq(p['faq'])+related_html+band(p['id'],p['kind'],'Solicitar propuesta')
 shell(p['route'],p['title'],p['description'],body,service=p['id'],kind=p['kind'])

def product_features(product):
 out=''
 for state,label in [('disponible','Disponibles y confirmadas'),('documentada','Documentadas para revisar en demostración'),('en_desarrollo','En desarrollo')]:
  items=[f['name'] for f in product['features']+product.get('development_features',[]) if f.get('status')==state and f.get('approved') and f.get('source') and (state!='disponible' or f.get('availability_confirmed'))]
  if items:out+='<h3 class="feature-state">'+label+'</h3>'+ul(items)
 if not any(f.get('status')=='disponible' and f.get('availability_confirmed') for f in product['features']):out+='<p class="scope-note">La documentación confirma estas capacidades del proyecto. La disponibilidad operativa de cada módulo debe validarse con KALOS; no se anuncia como acceso público disponible.</p>'
 return out
for p in products:
 gallery=''
 for shot in p['screenshots']:
  if shot.get('approved') and shot.get('source'):
   gallery+=f'<figure><img src="{esc(shot["src"])}" alt="{esc(shot["alt"])}" width="{shot["width"]}" height="{shot["height"]}" loading="lazy"><figcaption>{esc(shot.get("caption",""))}</figcaption></figure>'
 for video in p.get('videos',[]):
  if video.get('approved') and video.get('source') and video.get('src','').startswith('/videos/'):
   gallery+=f'<figure><video controls preload="none" aria-label="{esc(video["title"])}"><source src="{esc(video["src"])}" type="video/mp4"><track kind="captions" srclang="es" label="Español" src="{esc(video["captions"])}" default></video><figcaption>{esc(video["title"])}</figcaption></figure>'
 if gallery:gallery='<section class="wrap section product-gallery"><h2>Dentro de la plataforma</h2>'+gallery+'</section>'
 access=f'<a class="button secondary" href="{esc(p["app_url"])}" rel="noopener noreferrer" target="_blank">Acceder a la aplicación</a>' if p.get('app_url') else ''
 body=intro('SOFTWARE KALOS · '+esc(p['name']),esc(p['tagline']),esc(p['description']))+f'<section class="wrap product-intro"><div><h2>Qué ayuda a ordenar</h2><p>{esc(p["problem"])}</p><div class="actions">'+cta('Solicitar demostración','demostracion',service=p['id'])+access+'</div></div><aside class="product-identity"><img src="/images/kalos-simbolo.webp" alt="" width="84" height="74"><span>TECNOLOGÍA KALOS</span><strong>'+esc(p['name'])+'</strong><p>'+esc(p['availability'])+'</p></aside></section><section class="wrap section split"><div><p class="eyebrow">CAPACIDADES DEL PROYECTO</p><h2>Qué puedes revisar<br>en una demostración.</h2>'+product_features(p)+'</div><div><p class="eyebrow">PROPÓSITO DE LA SOLUCIÓN</p><h2>Una forma de trabajar<br>con más claridad.</h2>'+ul(p['benefits'])+'<p class="scope-note">El alcance de los módulos y las condiciones de acceso se validan antes de implementar.</p></div></section>'+gallery+band(p['id'],'demostracion','Solicitar demostración')
 shell('tecnologia/'+p['id'],p['name']+' — Software KALOS',p['description'],body,service=p['id'],kind='demostracion')

shell('nosotros','Nosotros — experiencia y especialización','Conoce la dirección técnica y el enfoque de KALOS SpA en consultoría, formación empresarial y tecnología aplicada.',intro('KALOS SpA','La especialización está<br>en cómo abordamos tu desafío.','Reunimos criterio técnico, experiencia en operación y herramientas de gestión para acompañar a tu empresa.')+'<section class="wrap section compact about-v2"><div><img class="corporate-logo" src="/images/kalos-logo-completo.webp" alt="Logo corporativo KALOS SpA" width="315" height="348" loading="lazy"><h2>Consultoría.<br>Formación. Tecnología.</h2><p>Tres líneas de trabajo bajo una misma razón social: KALOS SpA. Conectamos el diagnóstico con la implementación y el seguimiento.</p></div><div>'+team_html()+'</div></section><section class="industries"><div class="wrap split"><div><p class="eyebrow">NUESTRO ENFOQUE</p><h2>Entender la operación.<br>Definir prioridades.</h2></div><div>'+ul(['Alcances acordados antes de iniciar','Recomendaciones vinculadas a evidencias','Controles que las personas puedan aplicar','Seguimiento y mejora continua'])+'</div></div></section>'+cases_html()+band('consultoria'),service='consultoria')

contact_choices='<section class="wrap contact-choices" aria-label="Alternativas de contacto"><article><p class="eyebrow">CONVERSEMOS</p><h2>Reunión exploratoria</h2><p>Propongamos una primera conversación de 20 minutos para entender tu necesidad.</p>'+booking_link()+'<p class="small-note">'+('Elige un horario en la agenda de Google Calendar.' if booking_url else 'Por ahora coordinamos fecha y hora por WhatsApp.')+'</p></article><article><p class="eyebrow">DEFINAMOS EL ALCANCE</p><h2>Solicita una cotización</h2><p>Indica el servicio y un medio de contacto. El mensaje adicional es opcional.</p><a class="button secondary" href="#solicitud">Solicitar cotización</a></article><article><p class="eyebrow">CONTACTO DIRECTO</p><h2>Escríbenos por WhatsApp</h2><p>Conversa directamente con KALOS y cuéntanos qué necesita tu empresa.</p><a class="button secondary" data-event="whatsapp_click" href="'+whatsapp()+'">Contactar por WhatsApp</a></article></section>'
contact_form='<section class="wrap section contact-form-layout"><aside><p class="eyebrow">TU SOLICITUD</p><h2>Un punto de partida claro.</h2><p>Nombre, empresa, servicio y un medio de contacto. Con esos datos podemos retomar la conversación.</p><a class="contact-link" data-contact-whatsapp data-event="whatsapp_click" href="'+whatsapp()+'">+56 9 8769 5102</a>'+contact_link('contact-link')+'<p class="small-note">Las reuniones se confirman cuando acordemos fecha y hora; enviar el formulario no reserva un horario.</p></aside>'+render_form(SERVICE_LABELS,consent_version=settings['privacy']['consent_version'],turnstile=turnstile)+'</section>'
shell('contacto','Contacto — reunión exploratoria, cotización y WhatsApp','Agenda una reunión exploratoria de 20 minutos, solicita una cotización o contacta a KALOS por WhatsApp.',intro('CONTACTO','Elige cómo prefieres<br>dar el primer paso.','Una conversación inicial, una propuesta de servicio o una consulta directa. Estamos para entender tu necesidad.')+contact_choices+contact_form)

campaigns=read_content('campaigns')
for c in campaigns:
 credentials='<section class="campaign-credentials"><div class="wrap"><strong>Dirección técnica: Fernanda Sepúlveda</strong><p>Más de 14 años de experiencia profesional en calidad e inocuidad alimentaria, auditorías y asesorías.</p><a class="text-link" href="/nosotros/">Conocer la experiencia profesional</a></div></section>'
 body=intro('SOLUCIONES PARA EMPRESAS · KALOS SpA',esc(c['title']),esc(c['description']))+'<section class="wrap campaign-hero"><div><h2>El desafío que abordamos</h2><p>'+esc(c['problem'])+'</p><h3>Para quién</h3><p>'+esc(c['audience'])+'</p><div class="actions"><a class="button" href="#solicitud">'+esc(c['cta'])+'</a><a class="text-link" href="'+whatsapp(c['service'],c['type'])+'" data-event="whatsapp_click" data-service="'+c['service']+'">Consultar por WhatsApp</a></div></div><aside class="campaign-promise"><p class="eyebrow">BENEFICIOS ESPERADOS</p><h2>Una gestión más clara.</h2>'+ul(c['benefits'])+'</aside></section>'+credentials+'<section class="wrap section split"><div><p class="eyebrow">ALCANCE</p><h2>Qué podemos trabajar.</h2>'+ul(c['includes'])+'</div><div><p class="eyebrow">ENTREGABLES</p><h2>Con qué puedes contar.</h2>'+ul(c['deliverables'])+'<p class="scope-note">'+esc(c['note'])+'</p></div></section>'+faq(c['faq'])+'<section class="campaign-form-band"><div class="wrap contact-form-layout"><div><p class="eyebrow">CONVERSEMOS SOBRE TU PROYECTO</p><h2>'+esc(c['cta'])+'</h2><p>Deja un correo o teléfono para que podamos responder. Revisaremos contigo el alcance antes de iniciar.</p>'+booking_link(c['service'],'text-link')+'<a class="contact-link" data-event="whatsapp_click" data-service="'+c['service']+'" href="'+whatsapp(c['service'],c['type'])+'">WhatsApp +56 9 8769 5102</a></div>'+render_form(SERVICE_LABELS,c['service'],c['type'],c['slug'],consent_version=settings['privacy']['consent_version'],turnstile=turnstile)+'</div></section>'
 shell('soluciones/'+c['slug'],c['title'],c['description'],body,noindex=True,service=c['service'],kind=c['type'])

# Preserve the existing editorial and privacy content, with the shared v2 shell.
for slug,title,description,noindex in [('recursos','Blog y recursos','Orientación inicial para preparar un diagnóstico y próximos recursos técnicos de KALOS.',False),('privacidad','Privacidad y datos personales','Información sobre el uso de los datos enviados a KALOS SpA y los parámetros de campaña.',False),('gracias','Solicitud recibida','Confirmación de recepción de la solicitud comercial.',True)]:
 body=(ROOT/'content/fragments'/f'{slug}.html').read_text()
 if slug=='gracias':body='<section class="wrap page-intro" data-thank-you><p class="eyebrow">ESTADO DE LA SOLICITUD</p><h1 data-receipt-heading>Revisa la confirmación de tu envío.</h1><p class="lede" data-receipt-message>Esta página por sí sola no acredita un envío. Si no viste una confirmación al completar el formulario, puedes volver a intentarlo o contactarnos por WhatsApp.</p><a class="button" href="/contacto/">Volver a contacto</a></section>'
 if slug=='privacidad':body=body.replace('Esta versión no activa cookies de publicidad ni herramientas de seguimiento de terceros.','Esta versión no activa cookies de publicidad ni herramientas de seguimiento de terceros. Si llegas desde una campaña, conserva sus parámetros UTM y la ruta de entrada durante la sesión para asociarlos a tu solicitud. No se envían a plataformas publicitarias. Puedes borrar estos datos cerrando la pestaña.').replace('Solicitamos nombre, empresa, cargo, correo, teléfono, rubro, servicio de interés y mensaje','Solicitamos nombre, empresa, servicio de interés y al menos un correo electrónico o teléfono. Cargo, rubro y mensaje son opcionales. Los datos se utilizan')
 if slug=='privacidad':body=body.replace('</article>','<h2>Preferencias de medición</h2><p>El consentimiento para atender tu solicitud es independiente de la medición opcional. Puedes guardar o rechazar preferencias desde el pie de página. No se cargan proveedores de analítica o publicidad en esta versión.</p></article>')
 shell(slug,title,description,body,noindex)
shell('404','Página no encontrada','La página solicitada no está disponible.',intro('PÁGINA NO ENCONTRADA','Volvamos a un punto de partida.','Puedes explorar nuestros servicios o comunicarte con el equipo.')+'<div class="wrap section compact"><a class="button" href="/">Ir al inicio</a></div>',True)
(SITE/'404.html').write_text((SITE/'404/index.html').read_text());(SITE/'404/index.html').unlink();(SITE/'404').rmdir()
urls=['',*services,*[p['route'] for p in digital],'capacitacion','formacion','tecnologia','nosotros','recursos','contacto','privacidad',*['tecnologia/'+p['id'] for p in products]]
(SITE/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}{"/" if not k else link(k)}</loc></url>' for k in urls)+'</urlset>')
(SITE/'robots.txt').write_text('User-agent: *\nAllow: /\nDisallow: /gracias/\nSitemap: '+BASE+'/sitemap.xml\n')
print('Generated static pages with centralized service, product, course, media and team content.')

# Generated server allowlist; keep the browser and Edge handler in sync without dependencies.
edge_config=ROOT/'netlify/shared/form-config.js'
edge_config.parent.mkdir(parents=True,exist_ok=True)
edge_config.write_text('export const services = '+json.dumps(list(SERVICE_LABELS))+';\nexport const turnstileEnabled = '+json.dumps(turnstile['enabled'])+';\n')
