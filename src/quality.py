import pandas as pd
from src.comparative_analysis import load
from services.store import history

def audit(a):
 i=load('regulatory_inventory');e=load('evidence');issues=[]
 def add(level,id,msg):issues.append({'Level':level,'ID':id,'Issue':msg})
 for r in a.itertuples():
  ev=e[e.Assessment_ID==r.Assessment_ID]
  if r.Coverage=='ND':add('À approfondir',r.Assessment_ID,'ND : pas de conclusion négative.')
  if r.Review_Status!='Validé humain':add('Validation',r.Assessment_ID,'Évaluation non validée humainement.')
  if r.Coverage in ('1','0.5') and ev.empty and not r.Human_Evidence:add('Erreur',r.Assessment_ID,'Score sans preuve.')
  if r.Coverage in ('1','0.5') and not ev.empty and not ev.Verification_Status.str.contains('primaire consulté|texte primaire officiel|extrait primaire',case=False,regex=True).any() and not r.Human_Evidence:add('Preuve à approfondir',r.Assessment_ID,'Référence repérée / source institutionnelle; vérifier article primaire et consolidation.')
  if r.Coverage=='NA' and not (r.Human_Reason or r.Limitation):add('Erreur',r.Assessment_ID,'NA non justifié.')
 for r in i.itertuples():
  if 'présumé' in r.Legal_Status or 'vérifier' in r.Legal_Status:add('Consolidation',r.Text_ID,'Statut à confirmer à la date d’arrêté.')
  if not r.Effective_Date:add('Date',r.Text_ID,'Date d’application non renseignée.')
  if not r.Official_URL or 'andersen' in r.Official_URL:add('Source',r.Text_ID,'Original officiel à retrouver.')
 for n,df,key in [('évaluation',a,'Assessment_ID'),('texte',i,'Text_ID'),('preuve',e,'Evidence_ID')]:
  for x in df.loc[df[key].duplicated(),key]:add('Erreur',x,'Doublon '+n)
 valid_text=set(i.Text_ID);valid_assessment=set(load('regulatory_assessment').Assessment_ID)
 for r in e.itertuples():
  if r.Text_ID not in valid_text or r.Assessment_ID not in valid_assessment:add('Erreur',r.Evidence_ID,'Lien orphelin')
 return pd.concat([pd.DataFrame(issues,columns=['Level','ID','Issue']),date_checks()],ignore_index=True)

def date_checks():
 i=load('regulatory_inventory');out=[]
 for r in i.itertuples():
  values={c:pd.to_datetime(getattr(r,c),errors='coerce') for c in ['Publication_Date','Effective_Date','End_Date']}
  for c,v in values.items():
   if getattr(r,c) and pd.isna(v):out.append({'Level':'Erreur','ID':r.Text_ID,'Issue':'Date illisible : '+c})
  if pd.notna(values['Effective_Date']) and values['Effective_Date']>pd.Timestamp('2026-12-11') and r.Legal_Status.startswith('En vigueur'):out.append({'Level':'Erreur','ID':r.Text_ID,'Issue':'Application après arrêté'})
  if pd.notna(values['End_Date']) and pd.notna(values['Effective_Date']) and values['End_Date']<values['Effective_Date']:out.append({'Level':'Erreur','ID':r.Text_ID,'Issue':'Fin antérieure à application'})
 return pd.DataFrame(out,columns=['Level','ID','Issue'])
