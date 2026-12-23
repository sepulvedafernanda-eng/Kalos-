"""Generate consistent CSP hashes and preview indexing protection after each build."""
from pathlib import Path
import base64, hashlib, json, re, sys, os
ROOT=Path(__file__).resolve().parents[1]
context=os.environ.get('CONTEXT','local')
if context=='production' and '--preview' in sys.argv:raise SystemExit('Refusing preview noindex in production context')
preview=context in {'deploy-preview','branch-deploy'} or '--preview' in sys.argv
# Si se agrega analítica/publicidad, revisar CSP, banner de consentimiento y privacidad antes de activarla.
hashes=set()
turnstile_active=False
for p in (ROOT/'site').rglob('*.html'):
 text=p.read_text()
 turnstile_active=turnstile_active or 'src="https://challenges.cloudflare.com/turnstile/v0/api.js"' in text
 def robots(match):
  indexable=match.group(1)=='true'
  value='noindex,nofollow' if preview else 'index,follow,max-image-preview:large' if indexable else 'noindex,follow'
  return '<meta name="robots" data-indexable="'+match.group(1)+'" content="'+value+'">'
 text=re.sub(r'<meta name="robots" data-indexable="(true|false)" content="[^"]+">',robots,text)
 p.write_text(text)
 for script in re.findall(r'<script type="application/ld\+json">(.*?)</script>',text):
  hashes.add("'sha256-"+base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()+"'")
csp="default-src 'self'; frame-src 'none'; worker-src 'none'; style-src 'self'; font-src 'self'; img-src 'self' data:; media-src 'self'; script-src 'self' "+' '.join(sorted(hashes))+"; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests"
if turnstile_active:csp=csp.replace("frame-src 'none'","frame-src https://challenges.cloudflare.com").replace("script-src 'self'","script-src 'self' https://challenges.cloudflare.com")
p=ROOT/'netlify.toml';p.write_text(re.sub(r'Content-Security-Policy = ".*?"','Content-Security-Policy = "'+csp+'"',p.read_text()))
p=ROOT/'site/_headers';text=re.sub(r'Content-Security-Policy: .*','Content-Security-Policy: '+csp,p.read_text());text=re.sub(r'\n  X-Robots-Tag: .*','',text)
if preview:text+='  X-Robots-Tag: noindex, nofollow\n'
p.write_text(text)
p=ROOT/'firebase.json';data=json.loads(p.read_text())
for header in data['hosting']['headers'][0]['headers']:
 if header['key']=='Content-Security-Policy':header['value']=csp
p.write_text(json.dumps(data,indent=2)+'\n')
print('Security headers generated; preview protection:',preview)
