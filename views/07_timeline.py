from components.ui import *
title('Chronologie réglementaire comparée','07 / Événements documentés · aucune série de scores historiques reconstruite')
i=load('regulatory_inventory');i=i[i.Country.isin(st.session_state.countries)];a,_=context();ev=load('evidence');eligible=set(ev[ev.Assessment_ID.isin(a.Assessment_ID)].Text_ID);i=i[i.Text_ID.isin(eligible) | (i.Legal_Status.str.startswith('Projet'))];rows=[]
for r in i.itertuples():
 for col,label in [('Publication_Date','Publication / annonce'),('Effective_Date','Application'),('End_Date','Fin / abrogation')]:
  if getattr(r,col):rows.append({'Country':r.Country,'Date':getattr(r,col),'Event':label,'Text_ID':r.Text_ID,'Reference':r.Legal_Reference,'Status':r.Legal_Status})
q=pd.DataFrame(rows,columns=['Country','Date','Event','Text_ID','Reference','Status']);q['Date']=pd.to_datetime(q.Date,errors='coerce');q=q.dropna(subset=['Date']);q=q[q.Date<=pd.Timestamp('2026-12-11')]
if q.empty:st.info('Aucune date renseignée.');st.stop()
y=st.slider('Période (années)',int(q.Date.dt.year.min()),2026,(int(q.Date.dt.year.min()),2026));events=st.multiselect('Événements',q.Event.unique(),default=q.Event.unique().tolist());q=q[q.Date.dt.year.between(*y)&q.Event.isin(events)];chart(px.scatter(q,x='Date',y='Country',color='Country',symbol='Event',hover_data=['Reference','Status'],color_discrete_map=COLORS,category_orders={'Country':st.session_state.countries},labels={'Date':'Date','Country':'Pays','Event':'Événement'}),width='stretch');table(q.sort_values('Date'),hide_index=True);csv(q,'chronologie');st.caption('Les dates absentes ne sont pas estimées; une annonce ou un projet n’est pas une entrée en vigueur.')
