from itertools import combinations
import pandas as pd
from src.comparative_analysis import COUNTRIES
def pair(a,x,y):
 result=[]
 for dim,g in list(a.groupby('Dimension_ID'))+[('Global',a)]:
  p=g.pivot(index='Criterion_ID',columns='Country',values='Coverage').reindex(columns=[x,y]); applicable=p.dropna(); applicable=applicable[(applicable!='NA').all(axis=1)]; numeric=applicable.apply(pd.to_numeric,errors='coerce');z=numeric.dropna(); n=len(z); N=len(numeric)
  # worst-case gap over identical applicable perimeter, independently missing values
  lo=(numeric[y].fillna(0)-numeric[x].fillna(1));hi=(numeric[y].fillna(1)-numeric[x].fillna(0));
  result.append({'Dimension':dim,'Base':x,'Comparateur':y,'n':n,'N_applicable':N,'Gap_pp':100*(z[y]-z[x]).mean(),'Lower_pp':100*lo.mean(),'Upper_pp':100*hi.mean(),'Exclus':'; '.join(p.index.difference(z.index)),'ND_exclus':'; '.join(numeric.index.difference(z.index)),'NA_ou_filtre':'; '.join(p.index.difference(numeric.index)),'Commun':'; '.join(z.index)})
 return pd.DataFrame(result)
def gaps(a):
 cs=[c for c in COUNTRIES if c in set(a.Country)]; frames=[pair(a,x,y) for x,y in combinations(cs,2)];return pd.concat(frames,ignore_index=True) if frames else pd.DataFrame(columns=['Dimension','Base','Comparateur','n','Gap_pp','Exclus','Commun','N_applicable','Lower_pp','Upper_pp'])
def common(a):
 cs=[c for c in COUNTRIES if c in set(a.Country)];p=a.pivot(index='Criterion_ID',columns='Country',values='score').reindex(columns=cs).dropna();return pd.DataFrame({'coverage':p.mean()*100,'n':len(p),'criteria':'; '.join(p.index)})
