from components.ui import *
from services.library import search,rebuild
from services.store import ROOT
title('Bibliothèque juridique','10 / Notices, preuves et recherche locale FTS5')
i=load('regulatory_inventory');i=i[i.Country.isin(st.session_state.countries)];auth=st.multiselect('Autorité',i.Authority.unique());stat=st.multiselect('Statut',i.Legal_Status.unique());q=st.text_input('Référence, texte, année ou mot-clé')
if auth:i=i[i.Authority.isin(auth)]
if stat:i=i[i.Legal_Status.isin(stat)]
if q:i=i[i.astype(str).agg(' '.join,axis=1).str.contains(q,case=False,regex=False)]
table(i,hide_index=True,column_config={'Official_URL':st.column_config.LinkColumn('Source')});csv(i,'inventaire')
if not i.empty:
 tid=st.selectbox('Texte',i.Text_ID.tolist(),format_func=lambda x:x+' — '+i.loc[i.Text_ID==x,'Legal_Reference'].iloc[0]);ev=load('evidence');table(ev[ev.Text_ID==tid],hide_index=True);paths=list((ROOT/'references').rglob(tid+'.pdf'))
 if paths:st.download_button('PDF local',paths[0].read_bytes(),paths[0].name,'application/pdf')
 else:st.caption('PDF local non disponible. Consulter le lien source ou télécharger avec le script dédié.')
if st.button('Reconstruire index local'):st.write(rebuild());st.success('Index reconstruit.')
query=st.text_input('Recherche plein texte (FR / EN / AR)')
if query:
 results=search(query);table(results[results.text_id.isin(i.Text_ID)],hide_index=True);st.caption('Recherche par termes, sans OCR automatique, sans interprétation juridique automatique.')
st.subheader('Référentiels internationaux (non contraignants en eux-mêmes)');table(load('international_references'),hide_index=True,column_config={'URL':st.column_config.LinkColumn('Référentiel')})
