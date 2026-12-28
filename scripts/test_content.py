"""Regression checks for publishing approvals and environment-specific indexing."""
import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

class PublicationTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(prefix='kalos-tests-');self.root=Path(self.tmp.name)
  for name in ['scripts','content','site']:shutil.copytree(ROOT/name,self.root/name,ignore=shutil.ignore_patterns('__pycache__'))
  for name in ['netlify.toml','firebase.json']:shutil.copy(ROOT/name,self.root/name)
 def tearDown(self):self.tmp.cleanup()
 def save(self,name,value):(self.root/'content'/f'{name}.json').write_text(json.dumps(value))
 def run_script(self,name,*args):subprocess.run([sys.executable,str(self.root/'scripts'/name),*args],check=True,capture_output=True)
 def page(self,path):return (self.root/'site'/path/'index.html').read_text()
 def test_preview_protection_is_reversible_without_leaking_into_production(self):
  self.run_script('build.py');self.run_script('security.py','--preview')
  for p in (self.root/'site').rglob('*.html'):self.assertIn('content="noindex,nofollow"',p.read_text())
  self.assertIn('X-Robots-Tag: noindex, nofollow',(self.root/'site/_headers').read_text())
  self.run_script('security.py')
  self.assertIn('content="index,follow,max-image-preview:large"',self.page('consultoria'))
  self.assertIn('content="noindex,follow"',self.page('gracias'))
  self.assertNotIn('X-Robots-Tag:',(self.root/'site/_headers').read_text())
 def test_courses_require_approval_and_confirmed_sence(self):
  data=json.loads((self.root/'content/courses.json').read_text())
  base={'id':'test','category':'Calidad','name':'Curso de prueba aislada','description':'Solo en directorio temporal','audience':'Equipo de prueba','contents':['Contenido de prueba'],'available':True,'source':'Evidencia de prueba','duration':None,'modality':None,'sence_code':'SENCE-NO-PUBLICAR','sence_confirmed':False}
  data['courses']=[dict(base,approved=False)];self.save('courses',data);self.run_script('build.py')
  self.assertNotIn(base['name'],self.page('formacion'))
  data['courses']=[dict(base,approved=True)];self.save('courses',data);self.run_script('build.py')
  text=self.page('formacion');self.assertIn(base['name'],text);self.assertNotIn('SENCE-NO-PUBLICAR',text)
  self.assertIn('A definir en la propuesta',text)
 def test_team_degrees_require_approval_and_display_status(self):
  data=json.loads((self.root/'content/team.json').read_text())
  data['members'][0]['education']=[{'name':'Grado de prueba finalizado','status':'finalizado','approved':True,'source':'Prueba'}, {'name':'Grado de prueba en curso','status':'en_curso','approved':True,'source':'Prueba'}, {'name':'Grado oculto','status':'por_confirmar','approved':False}]
  self.save('team',data);self.run_script('build.py');text=self.page('nosotros')
  self.assertIn('Grado de prueba finalizado',text);self.assertIn('Finalizado',text);self.assertIn('En curso',text);self.assertNotIn('Grado oculto',text)
 def test_cases_and_indicators_require_evidence(self):
  case={'title':'Caso de prueba aislado','industry':'Prueba','initial_situation':'Inicio','challenge':'Desafío','intervention':'Acción','results':'Resultado','approved':False,'source':'Prueba','metrics':[{'label':'Indicador no verificado','value':'999','verified':False,'source':'Prueba'}]}
  self.save('cases',[case]);self.run_script('build.py');self.assertNotIn(case['title'],self.page(''))
  case['approved']=True;self.save('cases',[case]);self.run_script('build.py');text=self.page('');self.assertIn(case['title'],text);self.assertNotIn('Indicador no verificado',text)

 def test_google_calendar_url_is_configurable_and_rejects_untrusted_hosts(self):
  data=json.loads((self.root/'content/settings.json').read_text());data['booking']['appointment_url']='https://calendar.google.com/calendar/appointments/schedules/test-only'
  self.save('settings',data);self.run_script('build.py');self.assertIn('data-channel="google_calendar"',self.page('contacto'))
  data['booking']['appointment_url']='https://calendar.google.com.untrusted.invalid/';self.save('settings',data)
  with self.assertRaises(subprocess.CalledProcessError):self.run_script('build.py')
 def test_product_availability_requires_confirmation_and_development_is_separate(self):
  data=json.loads((self.root/'content/products.json').read_text());data[0]['features'].append({'name':'Hidden availability test','status':'disponible','approved':True,'source':'Test','availability_confirmed':False});data[0]['development_features']=[{'name':'Roadmap test only','status':'en_desarrollo','approved':True,'source':'Test'}]
  self.save('products',data);self.run_script('build.py');text=self.page('tecnologia/seremiok');self.assertNotIn('Hidden availability test',text);self.assertIn('Roadmap test only',text);self.assertIn('En desarrollo',text)

 def test_technology_and_training_routes_are_in_sitemap_and_contact_config(self):
  self.run_script('build.py')
  digital=json.loads((self.root/'content/digital-services.json').read_text())
  sitemap=(self.root/'site/sitemap.xml').read_text()
  contact=self.page('contacto')
  for p in digital:
   self.assertIn('https://kalos.cl/'+p['route']+'/',sitemap)
   self.assertIn('value="'+p['id']+'"',contact)
   self.assertIn('servicio='+p['id'],self.page(p['route']))
   self.assertIn('/'+p['route']+'/',self.page(p['route'].split('/')[0]))
  self.assertIn('IA Generativa y Microsoft 365 Copilot',self.page('formacion'))
  self.assertIn('Ciberseguridad y Riesgo Digital',self.page('formacion'))

 def test_brand_assets_and_home_divisions(self):
  self.run_script('build.py')
  css=(self.root/'site/styles.css').read_text()
  home=self.page('')
  self.assertIn('--kalos:#0B1F3A',css)
  self.assertIn('--steel:#1C3D63',css)
  self.assertNotIn('#b79a65',css.lower())
  self.assertNotIn('#b39968',css.lower())
  self.assertIn('class="brand-wordmark"',home)
  self.assertIn('href="/styles.css?v=',home)
  self.assertIn('Área Sanitaria',home)
  self.assertIn('Área Tecnológica',home)
  self.assertIn('class="course-actions"',self.page('formacion'))

 def test_home_uses_professional_kitchen_photo_in_sanitary_area(self):
  self.run_script('build.py')
  home=self.page('')
  self.assertIn('/images/cocina-profesional-1200.jpg',home)
  self.assertIn('Área Sanitaria',home)
  self.assertIn('/images/formacion.webp',home)
  self.assertIn('/images/fabrica-pasteles-1100.jpg',self.page('consultoria'))

 def test_regulatory_page_uses_both_contextual_images(self):
  self.run_script('build.py')
  page=self.page('asuntos-regulatorios')
  self.assertIn('class="service-photo-stack"',page)
  self.assertIn('/images/microbiologia-alimentaria-1200.jpg',page)
  self.assertIn('/images/gestion-sanitaria-seremi-sin-bandera-1200.jpg',page)
  self.assertIn('SEREMI de Salud',page)
  self.assertNotIn('class="service-photo-stack"',self.page('consultoria'))

if __name__=='__main__':unittest.main(verbosity=2)
