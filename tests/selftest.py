import json,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; SCRIPT=ROOT/'scripts'/'resume_tool.py'; EX=ROOT/'examples'

def run(*args): return subprocess.run([sys.executable,str(SCRIPT),*map(str,args)],capture_output=True,text=True,encoding='utf-8')
class Tests(unittest.TestCase):
 def test_gate(self):
  self.assertEqual(run('gate',EX/'resume.json','--ledger',EX/'ledger.csv','--claims',EX/'claims.csv').returncode,0)
 def test_missing_claim(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'resume.json'; d=json.loads((EX/'resume.json').read_text()); d['sections'][0]['items'][0]['bullets'].append('未核验数字 100%'); p.write_text(json.dumps(d),encoding='utf-8')
   self.assertEqual(run('export',p,'--ledger',EX/'ledger.csv','--claims',EX/'claims.csv','--out',Path(td)/'out').returncode,2); self.assertFalse((Path(td)/'out').exists())
 def test_empty_claims(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'claims.csv'; p.write_text((EX/'claims.csv').read_text().splitlines()[0]+'\n',encoding='utf-8'); self.assertEqual(run('gate',EX/'resume.json','--ledger',EX/'ledger.csv','--claims',p).returncode,2)
 def test_no_ledger(self): self.assertNotEqual(run('export',EX/'resume.json','--out','unused').returncode,0)
 def test_draft_and_no_overwrite(self):
  with tempfile.TemporaryDirectory() as td:
   args=('export',EX/'resume.json','--draft','--out',td,'--formats','txt,html,md'); self.assertEqual(run(*args).returncode,0); p=Path(td)/'resume-draft.txt'; self.assertIn('草稿',p.read_text()); self.assertNotEqual(run(*args).returncode,0)
 def test_audit(self):
  r=run('audit',EX/'resume.json','--jd',EX/'jd.json'); self.assertEqual(r.returncode,0); self.assertEqual(json.loads(r.stdout)['jd']['weighted_keyword_coverage_pct'],83.3)
 def test_export(self):
  with tempfile.TemporaryDirectory() as td:
   r=run('export',EX/'resume.json','--ledger',EX/'ledger.csv','--claims',EX/'claims.csv','--out',td); self.assertEqual(r.returncode,0,r.stderr); self.assertEqual(len(list(Path(td).glob('resume-final.*'))),5)
 def test_invalid_schema(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'bad.json'; p.write_text('{}'); self.assertNotEqual(run('validate',p).returncode,0)
if __name__=='__main__': unittest.main(verbosity=2)