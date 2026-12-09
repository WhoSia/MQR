import numpy as np
from scipy.special import logsumexp
from scipy.optimize import brentq
import json

def experiment(n=41, xmax=4., ymax=3.2, panels=30, power=6):
 x=np.linspace(0,xmax,n); h=2*ymax/panels; y=(-ymax+h*(np.arange(panels)+.5))[:,None]+h*np.array([-1,1])/2/np.sqrt(3); y=y.ravel(); z=x[:,None]/np.sqrt(2); args=[np.abs(z+y),np.abs(z-y)]
 def step(q):
  vals=[np.where(a<=xmax,np.interp(a,x,q),q[-1]*(a/xmax)**power) for a in args]; l=logsumexp(-y*y-.5*(vals[0]+vals[1]),axis=1); return -8*(l-l[0])
 def trajectory(r,k):
  q=r*x*x+.5*x**4; out=[q]
  for _ in range(k): q=step(q);out.append(q)
  return out
 def f(r,k):return np.interp(1.5,x,trajectory(r,k)[-1])
 roots=[]
 for k in range(2,13):
  # bracket around previous root; negative side may be numerically unstable at deep iterations, bracket progressively
  lo=-1.9 if not roots else roots[-1]-.1*3**(-(k-3)); hi=-1.4 if not roots else roots[-1]+.1*3**(-(k-3))
  roots.append(brentq(lambda r:f(r,k),lo,hi,xtol=1e-14))
 dif=np.diff(roots); ratios=dif[:-1]/dif[1:]; rate=np.median(ratios[-4:]); rc=roots[-1]+dif[-1]/(rate-1); tr=trajectory(rc,12); vals=[float(np.interp(1.5,x,q)) for q in tr]; resid=[float(np.max(np.abs(tr[i+1]-tr[i]))) for i in range(12)]; core=[float(np.max(np.abs(tr[i+1][x<=2]-tr[i][x<=2]))) for i in range(12)]
 return dict(n=n,xmax=xmax,ymax=ymax,panels=panels,power=power,roots=roots,ratios=ratios.tolist(),rate=float(rate),rc=float(rc),nu=float(1/np.log2(rate)),gamma=float(2/np.log2(rate)),q15=vals,fullResidual=resid,coreResidual=core)
if __name__=='__main__':
 rows=[experiment(*a) for a in [(41,4,3.2,30,6),(81,4,3.2,30,6),(161,4,3.2,30,6),(41,4,3.2,60,6),(81,4,4.8,90,6),(161,4,4.8,90,6),(81,4,3.2,30,4)]]
 print(json.dumps(rows,indent=2))
