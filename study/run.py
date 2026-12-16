"""Chronological conditional regression, fixed estimators and no test tuning."""
from pathlib import Path
import csv,datetime as dt,json,hashlib,time,subprocess
import numpy as np
R=Path(__file__).resolve().parents[1]

def load():
 rows=list(csv.DictReader((R/'sources/day.csv').open()))
 dates=[dt.date.fromisoformat(r['dteday']) for r in rows]
 assert len(rows)==731 and dates==[dt.date(2011,1,1)+dt.timedelta(days=i) for i in range(731)]
 x=np.array([[float(r[k]) for k in ['temp','atemp','hum','windspeed','workingday']]+[i/731,np.sin(2*np.pi*i/365.25),np.cos(2*np.pi*i/365.25)] for i,r in enumerate(rows)])
 y=np.array([int(r['cnt'])/10000 for r in rows]);assert np.isfinite(x).all() and np.isfinite(y).all() and (y>=0).all()
 return dates,x,y

def fit(K,q,y,w):
 D=K-q;yb=w@y;db=w@D;A=D-db
 C=(A.T*w)@A;c=(A.T*w)@(y-yb);lam=.01*np.trace(C)/8+1e-12
 Z=np.column_stack([np.ones(len(K)),D]);root=np.sqrt(w)
 coeff=np.linalg.lstsq(Z*root[:,None],y*root,rcond=1e-12)[0]
 slope=np.linalg.solve(C+lam*np.eye(8),c)
 ridge=yb-slope@db
 # Row0 of the weighted least-squares pseudoinverse maps observed values to intercept.
 ols_influence=np.linalg.pinv(Z*root[:,None],rcond=1e-12)[0]*root
 ridge_influence=w-(db@np.linalg.solve(C+lam*np.eye(8),A.T))*w
 return dict(constant=float(yb*10000),linear=float(coeff[0]*10000),ridge=float(ridge*10000),ess=float(1/(w@w)),condition=float(np.linalg.cond(Z*root[:,None])),eigenvalues=np.linalg.eigvalsh(C).tolist(),ridge_lambda=float(lam),ols_influence=ols_influence.tolist(),ridge_influence=ridge_influence.tolist())

def main():
 out=R/'first-results';assert not out.exists(),'Never overwrite first outcomes'
 freeze=json.loads((R/'STUDY_FREEZE.json').read_text())
 for p,h in freeze['sha256'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h,p
 out.mkdir();start=time.time();dates,x,y=load()
 meta=dict(head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),started_utc=dt.datetime.now(dt.timezone.utc).isoformat(),numpy=np.__version__,expected_days=603)
 (out/'execution-start.json').write_text(json.dumps(meta,indent=2)+'\n')
 with (out/'days.jsonl').open('x') as f:
  for t in range(128,len(y)):
   mu=x[:t].mean(0);sd=np.maximum(x[:t].std(0),1e-8)
   K=(x[:t]-mu)/sd;q=(x[t]-mu)/sd;kn=np.linalg.norm(K,axis=1);qn=np.linalg.norm(q)
   assert (kn>0).all() and qn>0;K/=kn[:,None];q/=qn
   cases={}
   for beta in [.125,2.,6.]:
    z=beta*(K@q);w=np.exp(z-z.max());w/=w.sum();cases[str(beta)]=fit(K,q,y[:t],w)
   controls=dict(persistence=float(y[t-1]*10000),global_ridge=fit(K,q,y[:t],np.full(t,1/t))['ridge'])
   rec=dict(index=t,date=str(dates[t]),prefix_last_date=str(dates[t-1]),observed_count=float(y[t]*10000),query=q.tolist(),betas=cases,controls=controls)
   assert all(np.isfinite(c[k]) for c in cases.values() for k in ['constant','linear','ridge']) and all(np.isfinite(v) for v in controls.values())
   f.write(json.dumps(rec,allow_nan=False)+'\n');f.flush()
   if (t-127)%100==0:print('Completed',t-127,'/603 days',flush=True)
 (out/'execution-complete.json').write_text(json.dumps(dict(completed_days=603,predictions=6633,seconds=time.time()-start,complete=True),indent=2)+'\n')
 print('Terminal:603 days;6633predictions',flush=True)
if __name__=='__main__':main()
