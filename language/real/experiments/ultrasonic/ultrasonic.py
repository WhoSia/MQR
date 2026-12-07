import numpy as np
from scipy.optimize import least_squares, brentq
from pathlib import Path
import json, hashlib
p=Path(__file__).with_name('chwirut2.csv'); y,x=np.loadtxt(p,delimiter=',',skiprows=1).T
models={
 'nist':(lambda x,b:np.exp(-b[0]*x)/(b[1]+b[2]*x),[[.1,.01,.02],[.15,.008,.01],[.5,.002,.02]]),
 'exp_offset':(lambda x,b:b[0]*np.exp(-b[1]*x)+b[2],[[100,1,1],[200,2,5],[80,.3,0.1]]),
 'power':(lambda x,b:b[0]/(x+b[1])**b[2],[[50,.1,1],[200,1,2],[500,2,3]])}
def fit(name,xx,yy):
 f,starts=models[name]; sols=[least_squares(lambda b:f(xx,b)-yy,s,bounds=(1e-10,np.inf),x_scale='jac',max_nfev=5000,ftol=1e-12,xtol=1e-12,gtol=1e-12) for s in starts]
 if not all(s.success for s in sols):raise RuntimeError(name+' convergence')
 return min(sols,key=lambda s:s.cost).x
levels=np.unique(x); pe=sum(np.sum((y[x==v]-y[x==v].mean())**2) for v in levels)
result={'n':len(x),'levels':len(levels),'sha256_transcription':hashlib.sha256(p.read_bytes()).hexdigest(),'pure_error_sse':float(pe),'pure_error_df':int(len(x)-len(levels)),'models':{},'groups':[{'x':float(v),'n':int(sum(x==v)),'mean':float(y[x==v].mean()),'sd':float(y[x==v].std(ddof=1)) if sum(x==v)>1 else None} for v in levels]}
assert len(x)==54
for name,(f,_) in models.items():
 b=fit(name,x,y); sse=float(np.sum((f(x,b)-y)**2)); rows=[]
 for v in levels:
  train=x!=v; bb=fit(name,x[train],y[train]); l,h=x[train].min(),x[train].max()
  for i in np.flatnonzero(~train):
   inv=brentq(lambda t:f(t,bb)-y[i],l,h) if f(h,bb)<=y[i]<=f(l,bb) else None
   rows.append({'i':int(i),'x':float(v),'y':float(y[i]),'prediction':float(f(v,bb)),'inverse':inv,'interior':bool(l<v<h)})
 def stats(rs):
  ii=[r for r in rs if r['inverse'] is not None];return {'n':len(rs),'forward_rmse':float(np.sqrt(np.mean([(r['prediction']-r['y'])**2 for r in rs]))),'inverse_n':len(ii),'inverse_rmse':float(np.sqrt(np.mean([(r['inverse']-r['x'])**2 for r in ii]))) if ii else None}
 result['models'][name]={'params':b.tolist(),'sse':sse,'lack_of_fit_sse':sse-pe,'interior':stats([r for r in rows if r['interior']]),'edge':stats([r for r in rows if not r['interior']]),'rows':rows}
common=set.intersection(*[{r['i'] for r in m['rows'] if r['interior'] and r['inverse'] is not None} for m in result['models'].values()]);result['common_inverse_n']=len(common)
for m in result['models'].values():m['common_inverse_rmse']=float(np.sqrt(np.mean([(r['inverse']-r['x'])**2 for r in m['rows'] if r['i'] in common])))
assert np.allclose(result['models']['nist']['params'],[.16657666537,.0051653291286,.012150007096],rtol=1e-5);assert abs(result['models']['nist']['sse']-513.04802941)<1e-6
Path(__file__).with_name('ultrasonic_results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({**{k:v for k,v in result.items() if k not in ('models','groups')},'models':{k:{a:b for a,b in v.items() if a!='rows'} for k,v in result['models'].items()},'replicates':[g for g in result['groups'] if g['sd'] is not None]},indent=2))
