import json,re,unittest
from pathlib import Path
from normalize_lead import normalize
ROOT=Path(__file__).resolve().parents[1]
class ConversionTests(unittest.TestCase):
 def event(self):return {'id':'trusted-submission-test','created_at':'2026-12-04T20:00:00Z','deployment_context':'production','data':{'nombre':'QA','empresa':'Test','telefono':'+56912345678','servicio':'consultoria','tipo':'cotizacion','consentimiento':'aceptado','submission_kind':'real','consent_version':'test'}}
 def test_phone_only_and_native_submission_get_deterministic_id(self):
  event=self.event();a=normalize(event);b=normalize(event);self.assertEqual(a['lead_id'],b['lead_id']);self.assertIsNone(a['contact']['email']);self.assertEqual(a['commercial_status'],'nuevo')
 def test_untrusted_or_preview_context_is_never_a_real_lead(self):
  e=self.event();del e['deployment_context'];self.assertTrue(normalize(e)['is_test']);e['deployment_context']='deploy-preview';self.assertEqual(normalize(e)['commercial_status'],'prueba')
 def test_missing_contact_or_consent_or_honeypot_is_rejected(self):
  for change in [{'telefono':''},{'consentimiento':''},{'bot-field':'spam'}]:
   e=self.event();e['data'].update(change)
   with self.assertRaises(ValueError):normalize(e)
 def test_shared_header_footer_and_assets_on_every_page(self):
  reference=None;footer_reference=None
  for page in (ROOT/'site').rglob('*.html'):
   text=page.read_text();header=re.search('<header>(.*?)</header>',text).group(1);header=header.replace(' aria-current="page"','').replace('nav-dropdown active','nav-dropdown')
   if reference is None:reference=header
   footer=re.search('<footer>(.*?)</footer>',text).group(1);footer=re.sub(r'href="https://wa.me/[^"]+"','href="WHATSAPP"',footer);footer=re.sub(r'data-service="[^"]*"','data-service="SERVICE"',footer)
   if footer_reference is None:footer_reference=footer
   self.assertEqual(footer,footer_reference,str(page))
   self.assertEqual(header,reference,str(page));self.assertIn('data-open-consent',text);self.assertIn('/images/kalos-simbolo.webp',text)
 def test_every_campaign_has_the_shared_form_and_commercial_sections(self):
  for c in json.loads((ROOT/'content/campaigns.json').read_text()):
   text=(ROOT/'site/soluciones'/c['slug']/'index.html').read_text()
   for marker in ['data-lead-form','BENEFICIOS ESPERADOS','ENTREGABLES','Preguntas frecuentes','Fernanda Sepúlveda','netlify-honeypot','data-indexable="false"']:self.assertIn(marker,text,c['slug'])
 def test_booking_fallback_and_tracking_are_not_invented(self):
  text=(ROOT/'site/contacto/index.html').read_text();self.assertIn('Agendar reunión exploratoria',text);self.assertIn('20 minutos',text)
  config=json.loads((ROOT/'content/settings.json').read_text());self.assertIsNone(config['booking']['appointment_url']);self.assertFalse(config['marketing']['enabled'])
if __name__=='__main__':unittest.main(verbosity=2)
