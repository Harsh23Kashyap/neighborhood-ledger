"""Analyze saved complete outputs; never invoke the experiment."""
from pathlib import Path
import json,collections
import numpy as np
R=Path(__file__).resolve().parents[1]
def main():
 p=R/'first-results';assert json.loads((p/'execution-complete.json').read_text())['complete']
 rows=[json.loads(s) for s in (p/'days.jsonl').read_text().splitlines()];assert len(rows)==603
 methods={}
 for beta in ['0.125','2.0','6.0']:
  for key in ['constant','linear','ridge']:methods[beta+':'+key]=np.array([r['betas'][beta][key] for r in rows])
 for key in ['persistence','global_ridge']:methods[key]=np.array([r['controls'][key] for r in rows])
 y=np.array([r['observed_count'] for r in rows]);errors={k:(v-y)**2 for k,v in methods.items()}
 delta=errors['2.0:ridge']-errors['2.0:linear'];groups=collections.defaultdict(list)
 for i,r in enumerate(rows):groups[r['date'][:7]].append(i)
 ids=list(groups);rng=np.random.default_rng(2026121602);boot=[]
 for _ in range(10000):
  indices=np.concatenate([groups[ids[i]] for i in rng.integers(0,len(ids),len(ids))]);boot.append(float(delta[indices].mean()))
 result=dict(complete=True,days=603,predictions=6633,months=len(ids),primary_ridge_minus_linear_MSE=float(delta.mean()),paired_month_bootstrap_95=np.quantile(boot,[.025,.975]).tolist(),ridge_better_days=int((delta < -1e-8).sum()),ridge_worse_days=int((delta>1e-8).sum()),ties=int((np.abs(delta)<=1e-8).sum()),methods={k:dict(RMSE=float(np.sqrt(e.mean())),MAE=float(np.abs(methods[k]-y).mean())) for k,e in errors.items()},scope='Retrospective conditional demand regression on one historical city; realized current weather; no language model or future forecasting claim')
 assert not (p/'analysis.json').exists();(p/'analysis.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
