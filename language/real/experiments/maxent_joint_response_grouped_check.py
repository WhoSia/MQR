# Independent grouped-state check; executed in local Python/SciPy session.
import math
import numpy as np
from scipy.optimize import brentq
from scipy.special import logsumexp
from itertools import product
x=np.array(list(product([-1,1],repeat=4)),dtype=float)
S=(x.sum(1)**2-4)/2
Q=x.prod(1)
print('K,J,deltaFourth,KL,joint')
for K in [0,.1,.25,.5,.75,1,1.5,2,3]:
    c=math.tanh(K)**2
    def mean(z):
        return (12*z**4-12)/(2*z**4+8*z+6)
    z=brentq(lambda z:mean(z)-6*c,1,1e4,xtol=1e-13) if K else 1
    J=math.log(z)/2
    p=(1+c*S+c*c*Q)/16
    logq=J*S-logsumexp(J*S)
    q=np.exp(logq)
    d=float(p@Q-q@Q)
    kl=float(p@(np.log(p)-logq))
    joint=math.tanh(1)**2*d/(1+c*math.tanh(1)**2)
    assert abs(q@S-6*c)<1e-11
    assert K==0 or d<0
    print(f'{K:g},{J:.15g},{d:.15g},{kl:.15g},{joint:.15g}')
