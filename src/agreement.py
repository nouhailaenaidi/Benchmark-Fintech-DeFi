import numpy as np
import pandas as pd

def weighted_kappa(left,right):
    """Quadratic Cohen kappa on common independently scored IDs. ND/NA excluded."""
    z=pd.concat([pd.to_numeric(left,errors='coerce'),pd.to_numeric(right,errors='coerce')],axis=1).dropna();n=len(z)
    if n<2:return n,float('nan')
    levels=[0,.5,1];obs=np.zeros((3,3))
    for x,y in z.itertuples(index=False,name=None):obs[levels.index(x),levels.index(y)]+=1
    obs/=n;exp=np.outer(obs.sum(axis=1),obs.sum(axis=0));w=(np.arange(3)[:,None]-np.arange(3)[None,:])**2/4;den=(w*exp).sum();return n,1-(w*obs).sum()/den if den else float('nan')
