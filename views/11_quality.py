from components.ui import *
from src.quality import audit
from services.store import review,history,version
from src.comparative_analysis import assessments
from src.risk_analysis import risks
title('Qualité & validation humaine','11 / Historique append-only SQLite · CSV préservés')
st.subheader('Paramètres de consultation')
st.caption('La consultation générale affiche les propositions documentaires. Le périmètre validé ne contient que les évaluations humaines actives; les sources restent consultables.')
def change_mode():
 st.session_state.mode=st.session_state['_quality_mode']
if '_quality_mode' not in st.session_state:st.session_state['_quality_mode']=st.session_state.mode
st.radio('Périmètre des résultats',['exploratory','final'],format_func=lambda x:'Consultation générale — propositions documentaires' if x=='exploratory' else 'Évaluations validées humainement',key='_quality_mode',on_change=change_mode,horizontal=True)
st.caption(f'Corpus {version()} · révision {revision()}')
a,r=context();issues=audit(a);table(issues,hide_index=True);csv(issues,'audit');st.subheader('Valider ou révoquer une observation ou un contrôle')
kind=st.radio('Type',['Observation','Contrôle spécifique']);full=assessments('exploratory') if kind=='Observation' else risks('exploratory');key='Assessment_ID' if kind=='Observation' else 'Control_ID';target=st.selectbox('Identifiant',full[key].tolist());row=full[full[key]==target].iloc[0];st.write('Score original :',row.Original_Coverage,' | Score actif :',row.Coverage);st.write(row.get('Legal_Provision',row.get('Evidence','')))
with st.form('review_form'):
 action=st.radio('Action',['validate','revoke']);score=st.selectbox('Nouveau score',['0','0.5','1','ND','NA'],index=['0','0.5','1','ND','NA'].index(row.Coverage));reason=st.text_area('Justification (0 : recherche documentée ; NA : non-applicabilité)');proof=st.text_area('Preuve : texte, article, lien, statut et date d’application');person=st.text_input('Nom du validateur');comment=st.text_area('Commentaire');submitted=st.form_submit_button('Enregistrer')
 if submitted:
  try:review(target,score,reason,proof,person,comment,action);cached.clear();st.success('Événement enregistré. Les résultats seront recalculés.');st.rerun()
  except ValueError as e:st.error(str(e))
st.subheader('Journal d’audit');table(history(),hide_index=True);st.caption('Les validations sont liées à l’empreinte du corpus; elles deviennent inactives si les CSV changent. Révocation sans effacement.')
with st.expander('Accord inter-évaluateurs (facultatif)'):
 st.caption('Importer deux CSV indépendants contenant Assessment_ID et Coverage (0 / 0.5 / 1 / ND / NA). Aucun évaluateur fictif.')
 f1=st.file_uploader('Évaluateur A',type='csv',key='evalA');f2=st.file_uploader('Évaluateur B',type='csv',key='evalB')
 if f1 and f2:
  try:
   from src.agreement import weighted_kappa
   x=pd.read_csv(f1).set_index('Assessment_ID').Coverage;y=pd.read_csv(f2).set_index('Assessment_ID').Coverage
   if not x.index.is_unique or not y.index.is_unique:raise ValueError('Identifiants dupliqués')
   n,k=weighted_kappa(x,y);st.metric('Kappa pondéré quadratique',f'{k:.3f}' if pd.notna(k) else 'ND');st.write('Critères communs évalués :',n)
  except Exception as ex:st.error(str(ex))

from pathlib import Path
with st.expander("Revue complémentaire — gouvernance des DAO"):
 st.markdown((Path(__file__).resolve().parents[1] / "REVUE_DAO.md").read_text(encoding="utf-8"))
