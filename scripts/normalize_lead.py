"""Offline normalization contract for a FUTURE trusted Netlify webhook → n8n/CRM adapter.
No network calls, credentials, webhooks, or active automation. Reads an event from stdin.
"""
import json,re,sys,uuid
from datetime import datetime,timezone
from pathlib import Path

def normalize(event):
 data=event.get('data',{})
 if data.get('bot-field'):raise ValueError('Honeypot submission')
 if data.get('consentimiento')!='aceptado':raise ValueError('Missing data-processing consent')
 name=str(data.get('nombre','')).strip();company=str(data.get('empresa','')).strip()
 email=str(data.get('email','')).strip();phone=str(data.get('telefono','')).strip()
 fallback=str(data.get('contacto_sin_js','')).strip()
 if not email and not phone:
  if '@' in fallback:email=fallback
  else:phone=fallback
 valid_email=bool(re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email))
 valid_phone=bool(re.fullmatch(r'\+[1-9][0-9 ().-]*[0-9]',phone)) and 8<=len(re.sub(r'\D','',phone))<=15
 if len(name)<2 or len(company)<2 or not(valid_email or valid_phone):raise ValueError('Missing required lead data')
 for field,limit in {'nombre':100,'empresa':100,'email':254,'telefono':20,'mensaje':2000,'cargo':100,'rubro':100}.items():
  if len(str(data.get(field,'')))>limit:raise ValueError('Field length exceeds contract: '+field)
 if email and not valid_email or phone and not valid_phone:raise ValueError('Invalid contact channel')
 service=data.get('servicio')
 if service not in ['consultoria','auditorias','asuntos-regulatorios','formacion','capacitacion','seremiok','kalostasks','tecnologia','otro']+[p['id'] for p in json.loads((Path(__file__).resolve().parents[1]/'content/digital-services.json').read_text())]:raise ValueError('Unknown service')
 submission_id=str(event.get('id',''))
 try:lead_id=str(uuid.UUID(str(data.get('lead_id',''))))
 except ValueError:
  if not submission_id:raise ValueError('Need a trusted submission identifier')
  lead_id=str(uuid.uuid5(uuid.NAMESPACE_URL,'netlify:'+submission_id))
 # Production status comes from trusted deployment metadata, never from a browser claim alone.
 is_test=event.get('deployment_context')!='production' or data.get('submission_kind')!='real'
 request_type=data.get('tipo','cotizacion')
 if request_type not in ['cotizacion','diagnostico','reunion','capacitacion','demostracion']:raise ValueError('Unknown request type')
 timestamp=event.get('created_at') or datetime.now(timezone.utc).isoformat()
 if datetime.fromisoformat(timestamp.replace('Z','+00:00')).tzinfo is None:raise ValueError('Timestamp requires timezone')
 return {'schema_version':'1.0','lead_id':lead_id,'received_at':timestamp,'person_name':name[:100],'company':company[:100],
 'contact':{'email':email[:254] or None,'phone':phone[:20] or None},'requested_service':service,'request_type':request_type,
 'source':{'channel':'web_form','submission_id':submission_id or None,'landing_path':str(data.get('landing_path',''))[:160]},
 'campaign':{**{k:str(data.get(k,''))[:120] or None for k in ['utm_source','utm_medium','utm_campaign','utm_content','utm_term']},'page':str(data.get('campana_pagina',''))[:120] or None,'configured_id':str(data.get('campaign_id',''))[:120] or None},
 'commercial_status':'prueba' if is_test else 'nuevo','next_follow_up_at':None,'is_test':is_test,
 'consent':{'data_processing':True,'version':str(data.get('consent_version',''))[:40]},
 'notes':{'role':str(data.get('cargo',''))[:100],'industry':str(data.get('rubro',''))[:100],'message':str(data.get('mensaje',''))[:2000]}}

if __name__=='__main__':
 try:print(json.dumps(normalize(json.load(sys.stdin)),ensure_ascii=False,indent=2))
 except (ValueError,TypeError,KeyError) as e:print(str(e),file=sys.stderr);sys.exit(1)
