"""Dependency-free structural checks for the generated static website."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json,re,hashlib,base64,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1];SITE=ROOT/'site';errors=[];links=0
class Page(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.tags=[]
 def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))
pages=list(SITE.rglob('*.html'))
headers=(SITE/'_headers').read_text()
titles=[];descriptions=[]
for page in pages:
 text=page.read_text();parsed=Page();parsed.feed(text)
 h1=[a for t,a in parsed.tags if t=='h1']
 if len(h1)!=1:errors.append(f'{page}: expected exactly one H1')
 for meta in ['description','robots']:
  if not any(t=='meta' and a.get('name')==meta and a.get('content') for t,a in parsed.tags):errors.append(f'{page}: missing {meta}')
 title=re.search(r'<title>(.*?)</title>',text).group(1);titles.append(title)
 descriptions.extend(a['content'] for t,a in parsed.tags if t=='meta' and a.get('name')=='description')
 for tag,attrs in parsed.tags:
  if tag=='img' and 'alt' not in attrs:errors.append(f'{page}: image missing alt')
  if tag in ['input','textarea','select'] and attrs.get('type') not in ['hidden'] and attrs.get('name')!='bot-field':
   if f'<label' not in text:errors.append(f'{page}: unlabeled form')
  if tag=='img' and attrs.get('srcset'):
   for candidate in attrs['srcset'].split(','):
    asset=candidate.strip().split()[0]
    if not (SITE/asset.lstrip('/')).exists():errors.append(f'{page}: missing responsive image {asset}')
  target=attrs.get('href') if tag in ['a','link'] else attrs.get('src') if tag in ['script','img'] else None
  if not target:continue
  url=urlsplit(target)
  if url.scheme or url.netloc:continue
  local=SITE/unquote(url.path.lstrip('/')) if url.path.startswith('/') else page.parent/unquote(url.path)
  if not url.path:local=page
  if local.is_dir():local=local/'index.html'
  if not local.exists():errors.append(f'{page.relative_to(SITE)}: missing {target}')
  elif url.fragment and local.suffix=='.html' and f'id="{url.fragment}"' not in local.read_text():errors.append(f'{page}: missing anchor {target}')
  links+=1
 for script in re.findall(r'<script type="application/ld\+json">(.*?)</script>',text):
  json.loads(script)
  digest=base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
  if digest not in headers:errors.append(f'{page}: schema blocked by CSP')
if len(set(titles))!=len(titles):errors.append('Duplicate titles')
if len(set(descriptions))!=len(descriptions):errors.append('Duplicate descriptions')
ET.fromstring((SITE/'sitemap.xml').read_text())
form=(SITE/'contacto/index.html').read_text()
for field in ['nombre','empresa','cargo','email','telefono','rubro','tipo','servicio','mensaje','consentimiento','bot-field','form-name']:
 if f'name="{field}"' not in form:errors.append('Missing form field '+field)
for marker in ['data-netlify="true"','method="POST"','action="/gracias/"','netlify-honeypot="bot-field"']:
 if marker not in form:errors.append('Missing Netlify marker '+marker)
if "'unsafe-inline'" in headers or "'unsafe-eval'" in headers:errors.append('Unsafe CSP')
result={'pages':len(pages),'internal_links_and_assets':links,'errors':errors,'total_static_bytes':sum(p.stat().st_size for p in SITE.rglob('*') if p.is_file()),'image_bytes':sum(p.stat().st_size for p in (SITE/'images').glob('*.webp'))}
print(json.dumps(result,ensure_ascii=False,indent=2))
raise SystemExit(bool(errors))
