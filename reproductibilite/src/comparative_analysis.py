import pandas as pd
from pathlib import Path
from services.store import overlay,DB
ROOT=Path(__file__).resolve().parents[1]
COUNTRIES=['Maroc','France','Nigéria','Égypte']
def load(name):return pd.read_csv(ROOT/'data'/f'{name}.csv',keep_default_na=False)
def assessments(mode='exploratory',path=DB):
 a=load('regulatory_assessment').merge(load('criteria')[['Criterion_ID','Dimension','Criterion','Weight']],on='Criterion_ID',validate='many_to_one');a=overlay(a,'Assessment_ID',mode,path);a['score']=pd.to_numeric(a.Coverage,errors='coerce');return a
def metrics(g):
 n=int(g.score.count());nd=int((g.Coverage=='ND').sum());na=int((g.Coverage=='NA').sum());den=n+nd;s=g.score.sum()
 return pd.Series({'coverage':100*s/n if n else float('nan'),'evaluated':n,'ND':nd,'NA':na,'completeness':100*n/den if den else float('nan'),'lower':100*s/den if den else float('nan'),'upper':100*(s+nd)/den if den else float('nan'),'low_completeness':bool(den and n/den<.8)})
def grouped(a,keys):
 rows=[]
 for k,g in a.groupby(keys[0] if len(keys)==1 else keys,sort=False):rows.append({**dict(zip(keys,k if isinstance(k,tuple) else (k,))),**metrics(g).to_dict()})
 return pd.DataFrame(rows,columns=keys+list(metrics(a.iloc[:0]).index))
def analyze(a):
 countries=[x for x in COUNTRIES if x in set(a.Country)]
 return {'Matrice qualitative':a.pivot(index='Criterion_ID',columns='Country',values='Legal_Provision').reindex(columns=countries),'Matrice quantitative':a.pivot(index='Criterion_ID',columns='Country',values='Coverage').reindex(columns=countries),'Couverture par dimension':grouped(a,['Dimension_ID','Country']),'Couverture globale':grouped(a,['Country']),'Approches réglementaires':pd.crosstab(a.Legal_Approach,a.Country)}
def filtered(a,countries,dimensions):return a[a.Country.isin(countries)&a.Dimension_ID.isin(dimensions)].copy()
def weighted(a,weights,partial=.5):
 a=a.copy();a['v']=a.score.replace(.5,partial);a['w']=a.Dimension_ID.map(weights).astype(float)
 out=[]
 for c,g in a.groupby('Country'):
  z=g[g.Coverage!='NA'];k=z[z.v.notna()];den=z.w.sum(); obs=k.w.sum();s=(k.v*k.w).sum();out.append({'Country':c,'Score':100*s/obs if obs else float('nan'),'Lower':100*s/den if den else float('nan'),'Upper':100*(s+den-obs)/den if den else float('nan'),'Completeness':100*obs/den if den else float('nan')})
 return pd.DataFrame(out)
