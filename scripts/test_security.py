"""Security regressions, isolated builds; no network and no submissions."""
import json,os,re,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
from html.parser import HTMLParser
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
class Tags(HTMLParser):
 def __init__(self,text):super().__init__();self.tags=[];self.feed(text)
 def handle_starttag(self,t,a):self.tags.append((t,dict(a)))
class SecurityTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
  for name in ['scripts','content','site']:shutil.copytree(ROOT/name,self.root/name,ignore=shutil.ignore_patterns('__pycache__'))
  for name in ['netlify.toml','firebase.json']:shutil.copy(ROOT/name,self.root/name)
 def tearDown(self):self.tmp.cleanup()
 def run_script(self,name,context='production',*args,ok=True):
  r=subprocess.run([sys.executable,str(self.root/'scripts'/name),*args],env={**os.environ,'CONTEXT':context},capture_output=True,text=True)
  self.assertEqual(r.returncode==0,ok,r.stderr);return r
 def build(self,context='production'):self.run_script('build.py',context);self.run_script('security.py',context)
 def test_context_is_reversible_and_production_refuses_preview_flag(self):
  for context in ['deploy-preview','branch-deploy','production']:
   self.build(context);text=(self.root/'site/index.html').read_text();headers=(self.root/'site/_headers').read_text()
   self.assertEqual('noindex,nofollow' in text,context!='production');self.assertEqual('X-Robots-Tag:' in headers,context!='production')
  self.run_script('security.py','production','--preview',ok=False)
 def test_headers_and_csp_protect_all_generated_pages(self):
  self.build();headers=(self.root/'site/_headers').read_text()
  for value in ['X-Content-Type-Options: nosniff','X-Frame-Options: DENY','Referrer-Policy: strict-origin-when-cross-origin','camera=(), microphone=(), geolocation=()','max-age=31536000; includeSubDomains',"default-src 'self'","frame-ancestors 'none'","base-uri 'self'","form-action 'self'","object-src 'none'"]:self.assertIn(value,headers)
  for value in ['unsafe-inline','unsafe-eval']:self.assertNotIn(value,headers)
  for page in (self.root/'site').rglob('*.html'):
   for tag,a in Tags(page.read_text()).tags:
    self.assertFalse('style' in a or any(k.startswith('on') for k in a),page)
    if tag=='script':self.assertTrue(a.get('src','').startswith('/') or a.get('type')=='application/ld+json',page)
    self.assertNotEqual(tag,'iframe')
    if tag=='a' and a.get('target')=='_blank':self.assertTrue({'noopener','noreferrer'}<=set(a.get('rel','').split()))
 def test_forms_have_limits_honeypot_and_privacy_consent(self):
  self.build()
  for page in (self.root/'site').rglob('*.html'):
   text=page.read_text()
   if 'data-lead-form' not in text:continue
   tags=Tags(text).tags;inputs={a['name']:a for t,a in tags if t in ['input','textarea'] and a.get('name')}
   for field,limit in {'nombre':100,'empresa':100,'email':254,'telefono':20,'mensaje':2000,'cargo':100,'rubro':100}.items():self.assertEqual(inputs[field]['maxlength'],str(limit))
   for field in ['nombre','email','telefono']:self.assertIn('pattern',inputs[field])
   self.assertIn('required',inputs['consentimiento']);self.assertIn('href="/privacidad/"',text);self.assertIn('data-netlify-honeypot="bot-field"',text)
 def test_personal_email_absent_and_corporate_email_configurable(self):
  self.build()
  for p in (self.root/'site').rglob('*'):
   if p.suffix in ['.html','.js']:self.assertNotIn('.'.join(['sepulveda','fernanda'])+'@gmail.com',p.read_text())
  p=self.root/'content/settings.json';d=json.loads(p.read_text());d['contact']['public_email']='contacto@example.com';p.write_text(json.dumps(d));self.build()
  self.assertIn('mailto:contacto@example.com',(self.root/'site/index.html').read_text())
  d['contact']['public_email']='x@example.com\r\nBcc:other@example.com';p.write_text(json.dumps(d));self.run_script('build.py',ok=False)
 def test_turnstile_is_off_by_default_and_requires_explicit_keys(self):
  self.build();text=(self.root/'site/contacto/index.html').read_text();self.assertNotIn('challenges.cloudflare.com',text)
  with patch.dict(os.environ,{'TURNSTILE_ENABLED':'true'}):
   self.run_script('build.py',ok=False)
   p=self.root/'content/settings.json';d=json.loads(p.read_text());d['security']['turnstile']['site_key']='isolated-test-site-key';p.write_text(json.dumps(d));self.build()
   text=(self.root/'site/contacto/index.html').read_text();headers=(self.root/'site/_headers').read_text()
   self.assertIn('src="https://challenges.cloudflare.com/turnstile/v0/api.js"',text);self.assertIn('data-action="contact"',text)
   self.assertIn('frame-src https://challenges.cloudflare.com;',headers);self.assertIn("script-src 'self' https://challenges.cloudflare.com",headers);self.assertIn("connect-src 'self'",headers);self.assertNotIn('unsafe-inline',headers)
   self.assertNotIn('TURNSTILE_SECRET_KEY',(self.root/'site/config.js').read_text())
 def test_fallback_is_only_noscript_and_honeypot_stays_accessible_to_bots_only(self):
  self.build();text=(self.root/'site/contacto/index.html').read_text()
  visible=re.sub(r'<noscript>.*?</noscript>','',text,flags=re.S)
  self.assertNotIn('contacto_sin_js',visible);self.assertIn('contacto_sin_js',text)
  self.assertIn('class="honeypot" aria-hidden="true"',text);self.assertIn('tabindex="-1" autocomplete="off"',text)
  css=(self.root/'site/styles.css').read_text();self.assertIn('left:-10000px',css);self.assertNotIn('.honeypot{display:none}',css)
 def test_canonical_social_and_sitemap_use_only_production_origin(self):
  self.build('deploy-preview')
  for page in (self.root/'site').rglob('*.html'):
   tags=Tags(page.read_text()).tags
   for tag,a in tags:
    if tag=='link' and a.get('rel')=='canonical':self.assertTrue(a['href'].startswith('https://kalos-consultora.netlify.app/'))
    if tag=='meta' and a.get('property')=='og:image':self.assertTrue(a['content'].startswith('https://kalos-consultora.netlify.app/'))
  self.assertNotIn('/gracias/',(self.root/'site/sitemap.xml').read_text());self.assertNotIn('/.netlify/',(self.root/'site/sitemap.xml').read_text())
if __name__=='__main__':unittest.main(verbosity=2)
