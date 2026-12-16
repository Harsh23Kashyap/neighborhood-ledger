"""Project sealed outcomes for the browser without running the study."""
from pathlib import Path
import json,hashlib,csv
import numpy as np
R=Path(__file__).resolve().parent;D=R/'site/data';D.mkdir(parents=True,exist_ok=True)
for p,h in json.loads((R/'SCIENTIFIC_SEAL.json').read_text())['sha256'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
rows=list(csv.DictReader((R/'sources/day.csv').open()));records=[json.loads(s) for s in (R/'first-results/days.jsonl').read_text().splitlines()];manifest={}
def write(name,data):
 b=(json.dumps(data,separators=(',',':'),allow_nan=False)+'\n').encode();(D/name).write_bytes(b);manifest[name]=dict(sha256=hashlib.sha256(b).hexdigest(),bytes=len(b))
X=np.array([[float(r[k]) for k in ['temp','atemp','hum','windspeed','workingday']]+[i/731,np.sin(2*np.pi*i/365.25),np.cos(2*np.pi*i/365.25)] for i,r in enumerate(rows)])
for r in records:
 t=r['index'];S=(X[:t+1]-X[:t].mean(0))/np.maximum(X[:t].std(0),1e-8);S/=np.linalg.norm(S,axis=1)[:,None];K,q=S[:-1],S[-1];delta=K-q;mean=delta.mean(0);C=(delta-mean).T@(delta-mean)/t;lam=.01*np.trace(C)/8+1e-12
 global_weights=(1-mean@np.linalg.solve(C+lam*np.eye(8),(delta-mean).T))/t
 extra={'global_influence':global_weights.tolist(),'constant_influence':{str(b):(lambda z: (np.exp(z-z.max())/np.exp(z-z.max()).sum()).tolist())(b*K@q) for b in [.125,2.,6.]}}
 write(str(t)+'.json',dict(record=r,**extra))
summary=[]
for r in records:
 summary.append(dict(index=r['index'],date=r['date'],observed_count=r['observed_count'],betas={b:{k:v[k] for k in ['constant','linear','ridge']} for b,v in r['betas'].items()},controls=r['controls']))
write('overview.json',dict(analysis=json.loads((R/'first-results/analysis.json').read_text()),days=summary,history=[dict(date=r['dteday'],count=int(r['cnt'])) for r in rows]))
b=(json.dumps(manifest,sort_keys=True,separators=(',',':'))+'\n').encode();(D/'manifest.json').write_bytes(b);(R/'site/integrity.js').write_text("export const manifestHash='"+hashlib.sha256(b).hexdigest()+"';\n")
print('Projected',len(records),'days; manifest',len(manifest),'files')
