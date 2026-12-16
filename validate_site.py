"""Check every browser projection against first results and an independent coefficient oracle."""
from pathlib import Path
import json,csv,hashlib
import numpy as np
R=Path(__file__).resolve().parent;D=R/'site/data'
for p,h in json.loads((R/'SCIENTIFIC_SEAL.json').read_text())['sha256'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h
M=json.loads((D/'manifest.json').read_text());assert len(M)==604
for p,meta in M.items():assert hashlib.sha256((D/p).read_bytes()).hexdigest()==meta['sha256']
records=[json.loads(l) for l in (R/'first-results/days.jsonl').read_text().splitlines()];raw=list(csv.DictReader((R/'sources/day.csv').open()));overview=json.loads((D/'overview.json').read_text());assert overview['analysis']==json.loads((R/'first-results/analysis.json').read_text());assert overview['history']==[dict(date=r['dteday'],count=int(r['cnt'])) for r in raw]
X=np.array([[float(r[k]) for k in ['temp','atemp','hum','windspeed','workingday']]+[i/731,np.sin(2*np.pi*i/365.25),np.cos(2*np.pi*i/365.25)] for i,r in enumerate(raw)])
for r,s in zip(records,overview['days']):
 t=r['index'];v=json.loads((D/(str(t)+'.json')).read_text());assert v['record']==r
 assert s==dict(index=t,date=r['date'],observed_count=r['observed_count'],betas={b:{k:z[k] for k in ['constant','linear','ridge']} for b,z in r['betas'].items()},controls=r['controls'])
 K=(X[:t]-X[:t].mean(0))/np.maximum(X[:t].std(0),1e-8);K/=np.linalg.norm(K,axis=1)[:,None];q=np.array(r['query']);Z=np.column_stack([np.ones(t),K-q]);C=np.cov((K-q).T,bias=True);lam=.01*np.trace(C)/8+1e-12;pen=np.column_stack([np.zeros(8),np.eye(8)])*np.sqrt(lam)
 augmented=np.vstack([Z/np.sqrt(t),pen]);oracle=np.linalg.pinv(augmented,rcond=1e-12)[0,:t]/np.sqrt(t);np.testing.assert_allclose(oracle,v['global_influence'],atol=1e-10,rtol=1e-8)
 for b in [.125,2.,6.]:
  z=b*(K@q);w=np.exp(z-z.max());w/=w.sum();np.testing.assert_allclose(w,v['constant_influence'][str(b)],atol=1e-12)
print('All603case records,1809constantweightvectors,603globalridgevectors,overviewand6seals verified')
