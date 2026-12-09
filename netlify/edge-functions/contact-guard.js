// Runs before Netlify Forms on POST requests. No dependencies or secret logging.
import '../../site/marketing-core.js';
import {services,turnstileEnabled} from '../shared/form-config.js';
const core=globalThis.KalosCore;
const MAX_BODY=32768;
const errorHeaders={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Referrer-Policy':'strict-origin-when-cross-origin','Permissions-Policy':'camera=(), microphone=(), geolocation=()', 'Content-Security-Policy':"default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'", 'Strict-Transport-Security':'max-age=31536000; includeSubDomains'};
function fail(request,status,message) {
  if(request.headers.get('accept')?.includes('application/json')) return Response.json({ok:false,message},{status,headers:errorHeaders});
  // Fixed messages only. Never interpolate a submitted field, URL or provider response.
  return new Response('<!doctype html><html lang="es-CL"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Solicitud no enviada | KALOS</title><h1>Solicitud no enviada</h1><p>'+message+'</p><p><a href="/contacto/#solicitud">Volver al formulario</a></p></html>',{status,headers:{...errorHeaders,'Content-Type':'text/html; charset=utf-8'}});
}
async function boundedBody(request) {
  const reader=request.body?.getReader();if(!reader)return '';
  const chunks=[];let length=0;
  try {
    for(;;){const {done,value}=await reader.read();if(done)break;length+=value.byteLength;if(length>MAX_BODY){await reader.cancel();throw new RangeError('Payload limit');}chunks.push(value);}
  } finally {reader.releaseLock();}
  const bytes=new Uint8Array(length);let offset=0;for(const value of chunks){bytes.set(value,offset);offset+=value.byteLength;}
  return new TextDecoder('utf-8',{fatal:true}).decode(bytes);
}
export function createGuard({env=key=>globalThis.Netlify.env.get(key),fetcher=globalThis.fetch,enabled=turnstileEnabled}={}) {
  return async function guard(request,context) {
    if(request.method!=='POST')return;
    if((request.headers.get('content-type')||'').split(';')[0].trim()!=='application/x-www-form-urlencoded')return fail(request,415,'Usa el formulario de contacto para enviar tu solicitud.');
    const declared=Number(request.headers.get('content-length')||0);
    if(declared>MAX_BODY)return fail(request,413,'La solicitud supera el tamaño permitido.');
    const origin=request.headers.get('origin');
    if(origin && origin!==new URL(request.url).origin)return fail(request,403,'No pudimos validar el origen de la solicitud.');
    let body;
    try{body=await boundedBody(request);}catch(error){return fail(request,error instanceof RangeError?413:400,'No pudimos leer la solicitud. Revisa el formulario.');}
    const params=new URLSearchParams(body);
    if([...params].length>45)return fail(request,400,'La solicitud contiene campos no permitidos.');
    for(const name of params.keys())if(params.getAll(name).length!==1)return fail(request,400,'La solicitud contiene campos repetidos.');
    if(params.get('form-name')!=='solicitud-comercial')return fail(request,400,'Usa el formulario de contacto para enviar tu solicitud.');
    if(params.get('bot-field'))return fail(request,422,'No pudimos procesar la solicitud. Puedes contactar por WhatsApp.');
    const data=Object.fromEntries(params);
    if(data.contacto_sin_js && (!String(data.email||'').trim() && !String(data.telefono||'').trim())) {
      if(data.contacto_sin_js.length>254)return fail(request,422,'Revisa el dato de contacto.');
      if(data.contacto_sin_js.includes('@'))data.email=data.contacto_sin_js;else data.telefono=data.contacto_sin_js;
      // Normalize native fallback into the provider's standard contact fields too.
      params.set('email',data.email||'');params.set('telefono',data.telefono||'');body=params.toString();
    }
    const errors=core.validateLead({...data,consentimiento:data.consentimiento==='aceptado'},services);
    if(Object.keys(errors).length || !core.requestTypes.includes(data.tipo))return fail(request,422,'Revisa los campos obligatorios, sus formatos y el consentimiento antes de reintentar.');
    const flag=env('TURNSTILE_ENABLED')||'false';
    if(!['true','false'].includes(flag))return fail(request,503,'La recepción está temporalmente no disponible. Puedes contactar por WhatsApp.');
    // A compiled active policy cannot be weakened by a missing/wrong runtime scope.
    if(enabled || flag==='true') {
      const secret=env('TURNSTILE_SECRET_KEY');const token=data['cf-turnstile-response'];
      if(!secret || secret==='SECRET_KEY_AQUI')return fail(request,503,'La verificación antispam no está configurada. Puedes contactar por WhatsApp.');
      if(!token || token.length>2048)return fail(request,422,'Completa la verificación antispam antes de enviar.');
      try {
        const response=await fetcher('https://challenges.cloudflare.com/turnstile/v0/siteverify',{method:'POST',body:new URLSearchParams({secret,response:token}),signal:AbortSignal.timeout(8000)});
        const result=response.ok?await response.json():null;
        if(!result || result.success!==true || result.hostname!==new URL(request.url).hostname || result.action!=='contact')return fail(request,422,'La verificación antispam expiró o no es válida. Reintenta desde el formulario.');
      }catch{return fail(request,503,'No pudimos verificar la protección antispam. Reintenta o contacta por WhatsApp.');}
    }
    // Pass the validated body exactly once to Netlify Forms. Do not return a fabricated success.
    const response=await context.next(new Request(request,{body}));
    // This header is diagnostic only, never proof that Netlify stored a submission.
    const forwarded=new Response(response.body,response);
    forwarded.headers.set('X-Kalos-Form-Guard','validated');
    return forwarded;
  };
}
export default createGuard();
export const config={path:'/*',method:'POST'};
