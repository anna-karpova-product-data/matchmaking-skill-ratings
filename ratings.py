"""Educational 1v1 rating models; independent of any platform API."""
from dataclasses import dataclass
from math import sqrt,exp,pi
from scipy.special import ndtr

@dataclass
class Rating:
    mu: float = 0.0
    sigma: float = 1.0

class Elo:
    def __init__(self,k=24.0): self.k=k; self.ratings={}
    def get(self,p): return self.ratings.get(p,1500.)
    def probability(self,a,b): return 1/(1+10**((self.get(b)-self.get(a))/400))
    def update(self,a,b,result,features=None):
        expected=self.probability(a,b); delta=self.k*(result-expected)
        self.ratings[a]=self.get(a)+delta; self.ratings[b]=self.get(b)-delta

class GaussianSkill:
    """Gaussian 1v1 paired-comparison update, no draws.

    Additional noisy performance observations are an illustrative extension
    inspired by TS2, not a reproduction of the full TrueSkill 2 model.
    """
    def __init__(self,beta=1.0,tau=.02,feature_sd=None):
        if beta<=0 or tau<0 or (feature_sd is not None and feature_sd<=0): raise ValueError('invalid parameters')
        self.beta=beta; self.tau=tau; self.feature_sd=feature_sd; self.ratings={}
    def get(self,p): return self.ratings.get(p,Rating())
    def probability(self,a,b):
        x,y=self.get(a),self.get(b)
        return float(ndtr((x.mu-y.mu)/sqrt(2*self.beta**2+x.sigma**2+y.sigma**2+2*self.tau**2)))
    def update(self,a,b,result,features=None):
        if result not in (0,1) or a==b: raise ValueError('only binary 1v1 outcomes for distinct players')
        ra,rb=self.get(a),self.get(b); va=ra.sigma**2+self.tau**2; vb=rb.sigma**2+self.tau**2
        c=sqrt(va+vb+2*self.beta**2); sign=1 if result else -1; t=sign*(ra.mu-rb.mu)/c
        v=exp(-t*t/2)/sqrt(2*pi)/max(float(ndtr(t)),1e-300); w=v*(v+t)
        ma=ra.mu+sign*va/c*v; mb=rb.mu-sign*vb/c*v
        va=max(1e-10,va*(1-va/(c*c)*w)); vb=max(1e-10,vb*(1-vb/(c*c)*w))
        if self.feature_sd is not None and features is not None:
            fa,fb=features; obsvar=self.feature_sd**2
            ma=(ma/va+fa/obsvar)/(1/va+1/obsvar); va=1/(1/va+1/obsvar)
            mb=(mb/vb+fb/obsvar)/(1/vb+1/obsvar); vb=1/(1/vb+1/obsvar)
        self.ratings[a]=Rating(ma,sqrt(va)); self.ratings[b]=Rating(mb,sqrt(vb))
