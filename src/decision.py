"""Exact binary portfolio optimization, with user-entered scenario inputs only."""
from itertools import combinations
import math
WEIGHTS={'Référence':[35,25,25,15],'Égales':[25]*4,'Risques':[25,20,40,15],'Faisabilité':[25,20,20,35],'Institutionnel':[25,40,20,15]}
def priority(scores,weights):
    if len(scores)!=4 or len(weights)!=4 or any(not math.isfinite(float(w)) for w in weights) or abs(sum(weights)-100)>1e-8 or any(not math.isfinite(float(s)) or not 0<=float(s)<=5 for s in scores) or any(w<0 for w in weights): raise ValueError('Notes 0–5; poids positifs total 100')
    return sum(float(s)*w for s,w in zip(scores,weights))/5

def optimize(items,budget):
    """items: list of (id, cost, value), nonnegative; exact exhaustive enumeration for <=20 candidates."""
    if len(items)>20 or len({x[0] for x in items})!=len(items) or not math.isfinite(budget) or budget<0 or any(not math.isfinite(c) or not math.isfinite(v) or c<0 or v<0 for _,c,v in items): raise ValueError('Entrées non valides')
    best=([],0,0)
    for k in range(len(items)+1):
        for group in combinations(items,k):
            c=sum(x[1] for x in group); v=sum(x[2] for x in group)
            if c<=budget and (v>best[2] or (v==best[2] and c<best[1])):best=([x[0] for x in group],c,v)
    return best

def constrained(items,budget,max_count=None,required=(),dependencies=(),incompatible=()):
    """Exact binary enumeration; no empirical costs assumed. For up to 20 reforms."""
    ids={x[0] for x in items};required=set(required)
    if not required<=ids or any(a not in ids or b not in ids for a,b in [*dependencies,*incompatible]):raise ValueError('Contraintes sur identifiants non sélectionnés.')
    optimize(items,budget) if len(items)==0 else None
    if len(items)>20 or len(ids)!=len(items) or not math.isfinite(budget) or budget<0 or any(not math.isfinite(c) or not math.isfinite(v) or c<0 or v<0 for _,c,v in items):raise ValueError('Hypothèses invalides')
    max_count=len(items) if max_count is None else int(max_count);best=None
    for k in range(min(max_count,len(items))+1):
        for group in combinations(items,k):
            chosen={i for i,_,_ in group};c=sum(c for _,c,_ in group);v=sum(v for _,_,v in group)
            if c>budget or not required<=chosen or any(a in chosen and b not in chosen for a,b in dependencies) or any(a in chosen and b in chosen for a,b in incompatible):continue
            if best is None or (v,-c)>(best[2],-best[1]):best=([i for i,_,_ in group],c,v)
    if best is None:raise ValueError('Aucun portefeuille réalisable avec les contraintes.')
    return best

def topsis(scores,weights):
    import numpy as np
    x=np.asarray(scores,dtype=float);w=np.asarray(weights,dtype=float)
    if x.ndim!=2 or x.shape[1]!=4 or len(x)<2 or not np.isfinite(x).all() or not np.isfinite(w).all() or (w<0).any() or abs(w.sum()-100)>1e-8 or (x<0).any() or (x>5).any():raise ValueError('Matrice TOPSIS incomplète ou invalide')
    norm=np.linalg.norm(x,axis=0);z=np.divide(x,norm,out=np.zeros_like(x),where=norm!=0)*w/100;dp=np.linalg.norm(z-z.max(axis=0),axis=1);dm=np.linalg.norm(z-z.min(axis=0),axis=1)
    return np.divide(dm,dm+dp,out=np.full(len(x),.5),where=(dm+dp)>0)
