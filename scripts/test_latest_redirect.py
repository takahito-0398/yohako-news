from datetime import date
from pathlib import Path
import hashlib,json,subprocess,sys,tempfile,unittest
from privacy_gate import latest_redirect
GATE=Path(__file__).with_name('privacy_gate.py')
class LatestRedirectTests(unittest.TestCase):
 def check_with_gate(self, top, ok, dated=None):
  pages={'index.html':top,'2026/12/09/index.html':'<p>Previous</p>','2026/12/10/index.html':dated or '<p>Latest</p>'}
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp); site=root/'site'
   for path, data in pages.items():
    f=site/path;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(data.encode())
   (root/'reviews.json').write_text(json.dumps({k:{'sha256':hashlib.sha256(v.encode()).hexdigest(),'context_review':'public-sources-only'} for k,v in pages.items()}))
   result=subprocess.run([sys.executable,str(GATE),str(site),'--reviews',str(root/'reviews.json')],capture_output=True,text=True)
   self.assertEqual(result.returncode==0,ok,result.stdout)
 def test_latest_with_review(self):
  self.check_with_gate(latest_redirect('2026-12-10'),True)
 def test_old_date_and_external_url(self):
  self.check_with_gate(latest_redirect('2026-12-09'),False)
  self.check_with_gate(latest_redirect('2026-12-10').replace('./2026/12/10/','https://example.com/'),False)
 def test_malformed_and_other_pages(self):
  top=latest_redirect('2026-12-10')
  self.check_with_gate(top.replace('最新号を読む','abc@example.com'),False)
  self.check_with_gate(top,False,dated=top)
  with self.assertRaises(ValueError): latest_redirect('2026-02-30')
