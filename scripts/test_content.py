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

if __name__=='__main__':unittest.main(verbosity=2)
