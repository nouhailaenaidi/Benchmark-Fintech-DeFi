from components.ui import *
from services.reports import snapshot,bundle
from services.store import version,revision
from src.comparative_analysis import filtered
import hashlib

title('Centre de rapports','12 / Exports dynamiques · périmètre, mode, version et preuves')
a,r=context();rs=st.multiselect('Risques exportés',r.Risk.unique(),default=r.Risk.unique().tolist());r=r[r.Risk.isin(rs)];t=snapshot(a,r,st.session_state.mode)
for key in ['simulation_export','decision_export']:
 prev=st.session_state.get(key)
 if prev and prev[:5]==(st.session_state.mode,tuple(st.session_state.countries),tuple(st.session_state.dimensions),version(),revision()):t.update(prev[5])
selected=st.multiselect('Tableaux à inclure',[k for k in t if k!='Paramètres'],default=['Couverture globale','Matrice qualitative','Matrice quantitative','Écarts bilatéraux','Contrôles risques','Preuves corpus']);selected=list(dict.fromkeys(['Paramètres']+selected));out={k:t[k] for k in selected};formats=st.multiselect('Formats',['Excel','HTML','Word','PDF','CSV','Figures'],default=['Excel','HTML','CSV','Figures']);st.caption('Les figures sont produites uniquement si leurs tableaux sources sont sélectionnés. Les hypothèses interactives non enregistrées ne sont pas incluses automatiquement.')
sig=hashlib.sha256(str((version(),revision(),st.session_state.mode,st.session_state.countries,st.session_state.dimensions,rs,selected,formats,[(k,hashlib.sha256(out[k].to_csv().encode()).hexdigest()) for k in selected if k!='Paramètres'])).encode()).hexdigest()
if st.button('Générer les fichiers',type='primary'):
 if not formats:st.warning('Choisir au moins un format.')
 else:
  try:
   with st.spinner('Génération locale…'):st.session_state.report=(sig,bundle(out,formats))
  except Exception as exc:st.error('Export impossible : '+str(exc))
if 'report' in st.session_state and st.session_state.report[0]==sig:st.download_button('Télécharger les exports',st.session_state.report[1],'Regulatory_Benchmark_V3.zip','application/zip')
table(t['Paramètres'],hide_index=True)
