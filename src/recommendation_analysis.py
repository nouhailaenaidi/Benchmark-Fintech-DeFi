from src.comparative_analysis import load
import pandas as pd
import numpy as np
WEIGHTS={'Référence':[35,25,25,15],'Égales':[25]*4,'Risques':[25,20,40,15],'Faisabilité':[25,20,20,35],'Institutionnel':[25,40,20,15]}
def recommendations():
 r=load('regulatory_recommendations'); cols=['Gap_Relevance_Score','Compatibility_Score','Risk_Reduction_Score','Feasibility_Score']; x=r[cols].apply(pd.to_numeric,errors='coerce'); result=[]
 for name,w in WEIGHTS.items():
  assert sum(w)==100
  s=x.mul(w).sum(axis=1,min_count=4)/5
  for i,v in s.items(): result.append({'Recommendation_ID':r.loc[i,'Recommendation_ID'],'Scenario':name,'Score':v})
 z=pd.DataFrame(result); z['Rank']=z.groupby('Scenario').Score.rank(ascending=False,method='min'); return z
