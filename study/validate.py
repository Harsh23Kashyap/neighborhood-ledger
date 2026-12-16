"""Separate augmented-system oracle; no imports from runner or analyzer."""
from pathlib import Path
import csv,json,datetime as dt
import numpy as np
R=Path(__file__).resolve().parents[1]
def main():
 raw=list(csv.DictReader((R/'sources/day.csv').open()));saved=[json.loads(s) for s in (R/'first-results/days.jsonl').read_text().splitlines()]
 assert len(raw)==731 and len(saved)==603
 X=np.array([[float(r[k]) for k in ['temp','atemp','hum','windspeed','workingday']]+[i/731,np.sin(2*np.pi*i/365.25),np.cos(2*np.pi*i/365.25)] for i,r in enumerate(raw)])
 Y=np.array([int(r['cnt']) for r in raw])/10000;checks=0
 for r,t in zip(saved,range(128,731)):
  assert r['index']==t and r['date']==raw[t]['dteday'] and r['prefix_last_date']==raw[t-1]['dteday'] and np.isclose(r['observed_count'],Y[t]*10000)
  scaled=(X[:t+1]-X[:t].mean(0))/np.maximum(np.std(X[:t],axis=0),1e-8);scaled/=np.sqrt((scaled*scaled).sum(1))[:,None];K,q=scaled[:-1],scaled[-1]
  np.testing.assert_allclose(q,r['query'],rtol=1e-12,atol=1e-12)
  Z=np.column_stack([np.ones(t),K-q])
  for beta in [.125,2.,6.,None]:
   w=np.full(t,1/t) if beta is None else np.exp(beta*K@q-np.max(beta*K@q));w=w/w.sum();A=Z*np.sqrt(w[:,None]);b=Y[:t]*np.sqrt(w)
   centered=(K-q)-w@(K-q);lam=.01*np.sum(w[:,None]*centered**2)/8+1e-12
   penalty=np.column_stack([np.zeros(8),np.eye(8)])*np.sqrt(lam)
   ridge=np.linalg.lstsq(np.vstack([A,penalty]),np.r_[b,np.zeros(8)],rcond=1e-12)[0][0]*10000
   if beta is None:np.testing.assert_allclose(ridge,r['controls']['global_ridge'],rtol=1e-8,atol=1e-5);checks+=1;continue
   s=r['betas'][str(beta)];linear=np.linalg.lstsq(A,b,rcond=1e-12)[0][0]*10000
   np.testing.assert_allclose([w@Y[:t]*10000,linear,ridge],[s['constant'],s['linear'],s['ridge']],rtol=1e-8,atol=1e-5)
   np.testing.assert_allclose([np.array(s['ols_influence'])@Y[:t]*10000,np.array(s['ridge_influence'])@Y[:t]*10000],[linear,ridge],rtol=1e-8,atol=1e-5)
   np.testing.assert_allclose([sum(s['ols_influence']),sum(s['ridge_influence'])],[1,1],atol=1e-8);checks+=3
  assert np.isclose(r['controls']['persistence'],Y[t-1]*10000);checks+=1
  if (t-127)%200==0:print('Checked',t-127,'days',flush=True)
 result=dict(passed=True,days=len(saved),predictions_checked=checks,method='Independent augmented ridge least-squares oracle; every saved prediction, chronology, query and signed influence reconstruction',not_checked='No exact source language-model reproduction; no operational future-weather forecast')
 p=R/'first-results/independent-validation.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':main()
