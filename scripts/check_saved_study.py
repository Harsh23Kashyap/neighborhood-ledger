"""Recheck saved outputs in an isolated temporary directory; no experiment run."""
from pathlib import Path
import tempfile,shutil,subprocess,sys,json,hashlib
R=Path(__file__).resolve().parents[1]
for f,h in json.loads((R/'SCIENTIFIC_SEAL.json').read_text())['sha256'].items():assert hashlib.sha256((R/f).read_bytes()).hexdigest()==h
with tempfile.TemporaryDirectory() as d:
 t=Path(d)
 for n in ['study','sources','qa']:shutil.copytree(R/n,t/n,ignore=shutil.ignore_patterns('__pycache__'))
 shutil.copytree(R/'first-results',t/'first-results',ignore=shutil.ignore_patterns('analysis.json','independent-validation.json','independent-summary-check.json'))
 for cmd in [['study/validate.py'],['study/analyze.py'],['qa/check_summary.py']]:subprocess.run([sys.executable,*cmd],cwd=t,check=True,stdout=subprocess.DEVNULL)
 assert json.loads((t/'first-results/analysis.json').read_text())==json.loads((R/'first-results/analysis.json').read_text())
print('Saved predictions, independent oracle, metrics and bootstrap rechecked; first outcomes unchanged')
