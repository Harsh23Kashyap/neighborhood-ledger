"""Package only the explicit public runtime inventory."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parents[1];S=R/'site';D=R/'_site'
base=['index.html','app.js','style.css','presentation.js','integrity.js','THIRD_PARTY_NOTICES.md']
fonts=['fonts/'+n for n in ['fraunces-normal-100-900-latin.woff2','fraunces-OFL.txt','public-sans-normal-100-900-latin.woff2','public-sans-OFL.txt']]
manifest=json.loads((S/'data/manifest.json').read_text());names=base+fonts+['data/manifest.json']+['data/'+n for n in manifest]
assert len(names)==len(set(names));assert set(names)=={str(p.relative_to(S)) for p in S.rglob('*') if p.is_file()}
if D.exists():shutil.rmtree(D)
D.mkdir()
for name in names:
 p=D/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(S/name,p)
(R/'SITE_MANIFEST.json').write_text(json.dumps(dict(files={n:hashlib.sha256((S/n).read_bytes()).hexdigest() for n in sorted(names)}),indent=2)+'\n')
print('Packaged',len(names),'runtime files;',sum((S/n).stat().st_size for n in names),'bytes')
