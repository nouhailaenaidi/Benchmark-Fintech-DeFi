from components.ui import *
from src.simulation import simulate
from src.comparative_analysis import analyze
from src.gap_analysis import gaps
title('Simulateur de réformes marocaines','08 / Contrefactuels explicites, sans prévision ni modification du droit applicable')
final_guard();a,r=context();
if 'Maroc' not in st.session_state.countries:st.info('Inclure le Maroc dans les filtres.');st.stop()
m=load('scenario_mapping');m=m[m.Criterion_ID.isin(a.Criterion_ID)];scenario=st.radio('Scénario',['S0 — droit applicable','S1 — projet officiel','S2 — adaptations internationales']);q=m.iloc[:0] if scenario.startswith('S0') else m[m.Type==('Projet officiel' if scenario.startswith('S1') else 'Hypothèse adaptation')];table(q,hide_index=True)
changes={};notes=[];permit=st.checkbox('Autoriser un ND à être documenté uniquement dans le scénario hypothétique (justification obligatoire)')
for cid in q.Criterion_ID.unique():
 if st.checkbox('Modifier '+cid,key='sim'+scenario+cid):
  score=st.selectbox('Cible '+cid,[.5,1.],key='score'+scenario+cid);note=st.text_input('Justification et conditions '+cid,key='note'+scenario+cid)
  if note.strip():changes[cid]=score;notes.append((cid,score,note))
  else:st.warning('Justification manquante : '+cid+' non modifié.')
z=simulate(a,changes,permit);t=analyze(z);st.subheader('Comparaison de couverture');b=analyze(a)['Couverture globale'];table(b.merge(t['Couverture globale'],on='Country',suffixes=('_S0','_scenario')).round(2),hide_index=True);table(gaps(z).round(2),hide_index=True);table(z[z.Country=='Maroc'][['Criterion_ID','Base_Coverage','Coverage']],hide_index=True)
st.subheader('Contrôles des risques — hypothèses indépendantes');rr=r.copy();rr['Base_Coverage']=rr.Coverage
for row in rr[rr.Country=='Maroc'].itertuples():
 if changes and st.checkbox('Hypothèse contrôle '+row.Risk,key='risk'+row.Risk_ID):
  value=st.selectbox('Cible contrôle '+row.Risk,[.5,1.],key='riskval'+row.Risk_ID);why=st.text_input('Preuve et conditions '+row.Risk,key='riskwhy'+row.Risk_ID)
  if why.strip() and row.Coverage!='NA' and (row.Coverage!='ND' or permit):rr.loc[rr.Control_ID==row.Control_ID,'Coverage']=str(max(float(row.Coverage) if row.Coverage not in ('ND','NA') else 0,value)).removesuffix('.0')
heat(rr.pivot(index='Risk',columns='Country',values='Coverage'),'Contrôles spécifiques — hypothèse',0,1);st.caption('Les cibles sont saisies par l’utilisateur, pas déduites des projets. Chaque critère est modifié une seule fois; aucune addition de réformes.')
csv(z,'scenario_juridique');csv(rr,'scenario_risques')

if st.button('Enregistrer ce résultat pour le centre de rapports'):
 st.session_state['simulation_export']=(st.session_state.mode,tuple(st.session_state.countries),tuple(st.session_state.dimensions),version(),revision(),{'Simulation critères':z.drop(columns=['score']),'Simulation contrôles':rr,'Hypothèses simulation':pd.DataFrame(notes,columns=['Critère','Cible','Justification'])});st.success('Résultat disponible dans le centre de rapports.')
