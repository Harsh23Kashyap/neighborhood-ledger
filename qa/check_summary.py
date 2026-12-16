from pathlib import Path
import json,math,collections
import numpy as np
R=Path(__file__).resolve().parents[1];p=R/'first-results'
rows=[json.loads(x) for x in (p/'days.jsonl').read_text().splitlines()];a=json.loads((p/'analysis.json').read_text());D=[];months=collections.defaultdict(list)
for r in rows:
 y=r['observed_count'];v=r['betas']['2.0'];d=(v['ridge']-y)**2-(v['linear']-y)**2;D.append(d);months[r['date'][:7]].append(d)
assert math.isclose(math.fsum(D)/603,a['primary_ridge_minus_linear_MSE'],rel_tol=1e-12)
assert sum(x < -1e-8 for x in D)==a['ridge_better_days'] and sum(x>1e-8 for x in D)==a['ridge_worse_days']
for key,m in a['methods'].items():
 pred=[r['controls'][key] if ':' not in key else r['betas'][key.split(':')[0]][key.split(':')[1]] for r in rows]
 sq=math.fsum((v-r['observed_count'])**2 for v,r in zip(pred,rows))/603
 ab=math.fsum(abs(v-r['observed_count']) for v,r in zip(pred,rows))/603
 assert math.isclose(math.sqrt(sq),m['RMSE'],rel_tol=1e-12) and math.isclose(ab,m['MAE'],rel_tol=1e-12)
G=list(months.values());rng=np.random.default_rng(2026121602);B=[]
for _ in range(10000):
 picked=[G[i] for i in rng.integers(0,len(G),len(G))];B.append(math.fsum(math.fsum(x) for x in picked)/sum(map(len,picked)))
np.testing.assert_allclose(np.quantile(B,[.025,.975]),a['paired_month_bootstrap_95'],rtol=1e-10,atol=1e-6)
(p/'independent-summary-check.json').write_text(json.dumps(dict(passed=True,days=603,methods=11,bootstrap_replicates=10000,scope='Separate arithmetic/aggregation and month-resampling implementation from saved outcomes; no experiment rerun'),indent=2)+'\n');print('All metrics and10000bootstrapreplicates independently checked')
