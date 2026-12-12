from src.comparative_analysis import load,COUNTRIES
import pandas as pd
def validate():
 a=load('regulatory_assessment'); c=load('criteria'); e=load('evidence'); i=load('regulatory_inventory'); l=load('research_log')
 assert len(c)==40 and c.Criterion_ID.is_unique
 assert len(a)==160 and not a.duplicated(['Country','Criterion_ID']).any() and a.Assessment_ID.is_unique
 assert set(a.Country)==set(COUNTRIES) and (a.groupby('Country').size()==40).all()
 assert set(a.Criterion_ID)==set(c.Criterion_ID)
 assert set(a.Coverage)<= {'0','0.5','1','ND','NA'}
 assert set(e.Assessment_ID)<=set(a.Assessment_ID) and set(e.Text_ID)<=set(i.Text_ID)
 valid=e.merge(i,on='Text_ID'); valid=valid[valid.Legal_Status.str.startswith('En vigueur')]
 assert set(a.loc[a.Coverage.isin(['0.5','1']),'Assessment_ID'])<=set(valid.Assessment_ID)
 assert not set(valid.Text_ID)&set(i.loc[i.Legal_Status.str.startswith('Projet'),'Text_ID'])
 for col in ['Publication_Date','Effective_Date','End_Date']:
  dates=pd.to_datetime(i[col].replace('',None),errors='coerce'); assert not ((i[col]!='') & dates.isna()).any()
  if col!='End_Date': assert not (dates>pd.Timestamp('2026-12-11')).any()
 assert (a.loc[a.Coverage=='NA','Limitation'].str.len()>0).all()
 for _,r in a[a.Coverage=='0'].iterrows(): assert ((l.Country==r.Country)&(l.Criterion_ID==r.Criterion_ID)&(l.Verification_Status=='Absence documentée')).any()
 return a.groupby(['Country','Coverage']).size().unstack(fill_value=0)
