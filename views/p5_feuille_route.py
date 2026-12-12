import io
import pandas as pd
import streamlit as st
from components.benchmark_ui import data, chart, header, section, pill, before_after, calendar
from src.benchmark_engine import projection, maturity_index, sensitivity, HORIZONS, FOREIGN, rescore, DIM_WEIGHTS, DEPENDENCIES, SCENARIO_PORTFOLIOS, selected_with_prerequisites, KPI, contribution, uncertainty
from components.benchmark_ui import current_weights, heat
import plotly.graph_objects as go

D = data()
a, d, names, sc, cg, dg, imr = D['a'], D['d'], D['names'], D['scored'], D['cg'], D['dg'], D['imr']
sc=rescore(sc,current_weights())
header('Feuille de route et rapport', 'Calendrier des réformes, trajectoire de maturité attendue et export du benchmarking.')

section('01','Dépendances et calendrier de mise en œuvre','Séquençage proposé, à valider par les autorités. Les horizons sont indicatifs.')
dep=pd.DataFrame(0,index=sc.index,columns=sc.index)
for rid,prereqs in DEPENDENCIES.items():
    for p in prereqs: dep.loc[rid,p]=1
with st.container(border=True):
    st.markdown('**Matrice des prérequis**')
    chart(heat(dep,lo=0,hi=1,fmt='{:.0f}',margin_l=75,height=430))
    st.caption('1 : la réforme en ligne dépend de la réforme en colonne. 0 : aucun prérequis proposé dans ce modèle.')
# Move dependent reforms to a later horizon where needed, without claiming exact dates.
sc=sc.copy()
for rid in sc.index:
    prereqs=selected_with_prerequisites([rid])-{rid}
    if prereqs:
        latest=max(HORIZONS.index(sc.loc[p,'Horizon']) for p in prereqs)
        sc.loc[rid,'Horizon']=HORIZONS[max(HORIZONS.index(sc.loc[rid,'Horizon']),min(2,latest+1))]

with st.container(border=True):
    chart(calendar(sc))
cols = st.columns(3, gap='medium')
for col, h in zip(cols, HORIZONS):
    with col, st.container(border=True, height=430):
        st.markdown(f'##### {h}')
        part = sc[sc.Horizon == h].sort_values('Rang')
        if part.empty:
            st.caption('Aucune réforme sur cet horizon.')
        for rid, r in part.iterrows():
            st.markdown(f'**{r.Title}**  \n<span style="font-size:.82rem;color:#4b6a5c">{r.Authority} · priorité {r.Score:.0f}</span>', unsafe_allow_html=True)

section('02','Scénarios stratégiques et trajectoire de maturité')
realization=st.slider('Part des écarts ciblés supposée comblée (%)',0,100,50,5,key='realization')/100
best=d[FOREIGN].max(axis=1)
weights=pd.Series(DIM_WEIGHTS,dtype=float)
def gap_index(s):
    v=(best-s).clip(lower=0).dropna();return float((v*weights[v.index]).sum()/weights[v.index].sum())
rows=[]
for label,ids in SCENARIO_PORTFOLIOS.items():
    ids=selected_with_prerequisites(ids)
    b,af,_=projection(a,sc,selected=ids,realization=realization)
    base=maturity_index(pd.DataFrame({'Maroc':b}))['Maroc']; end=maturity_index(pd.DataFrame({'Maroc':af}))['Maroc']
    gb,ga=gap_index(b),gap_index(af)
    rows.append({'Scénario':label,'Réformes':len(ids),'Couverture simulée':end,'Gain (pts)':end-base,'Écart résiduel':ga,'Réduction (%)':100*(gb-ga)/gb if gb else 0})
scenarios=pd.DataFrame(rows).set_index('Scénario')
with st.container(border=True):
    st.markdown('**Comparaison des trois portefeuilles**')
    fig=go.Figure(go.Bar(x=scenarios.index,y=scenarios['Couverture simulée'],marker_color=['#9CC3A8','#59866B','#235347'],text=scenarios['Couverture simulée'].round(1),textposition='outside'))
    fig.add_hline(y=imr['Maroc'],line_dash='dot',annotation_text='Couverture actuelle');fig.update_layout(height=330,yaxis=dict(range=[0,110],title='Indice / 100'),margin=dict(t=25,b=20));chart(fig)
    st.dataframe(scenarios.round(2),width='stretch')
    st.caption('Scénarios hypothétiques ; les gains ne représentent ni une rentabilité ni une prévision économique.')
mode=st.radio('Mode de sélection',['Top des priorités','Sélection individuelle'],horizontal=True)
if mode=='Top des priorités':
    n=st.slider('Nombre de réformes souhaitées',0,len(sc),5,key='n_reformes'); chosen=sc.head(n).index.tolist()
else:
    chosen=st.multiselect('Réformes souhaitées',sc.index.tolist(),default=sc.head(5).index.tolist(),format_func=lambda i:sc.loc[i,'Title'])
selected=selected_with_prerequisites(chosen); added=selected-set(chosen)
if added:st.caption('Prérequis ajoutés : '+ ' ; '.join(sc.loc[i,'Title'] for i in sorted(added)))
before,after,top=projection(a,sc,selected=selected,realization=realization); n=len(top)
m_before=maturity_index(pd.DataFrame({'Maroc':before}))['Maroc'];m_after=maturity_index(pd.DataFrame({'Maroc':after}))['Maroc']
gap_b,gap_a=gap_index(before),gap_index(after);red=100*(gap_b-gap_a)/gap_b if gap_b else 0
l,r=st.columns([1.5,1],gap='large')
with l, st.container(border=True):chart(before_after(before,after,best,names,n))
with r, st.container(border=True):
    st.markdown('##### Lecture')
    st.markdown(f'- Indice de couverture : **{m_before:.1f} → {m_after:.1f}** sur 100')
    st.markdown(f'- Écart pondéré à la meilleure couverture par dimension : **{gap_b:.1f} → {gap_a:.1f} pts** (réduction de **{red:.1f} %**)')
    st.caption('La projection applique une hypothèse explicite de réalisation aux critères communs. Chaque critère ciblé est compté une seule fois ; ND/NA exclus. Le gain peut dépasser la moyenne du meilleur pays par dimension si plusieurs références sont combinées.')
section('03', 'Points de vigilance complémentaires', 'Écarts mesurés ou conventionnels non ciblés par le portefeuille sélectionné.')
covered = {c for s in top.Criteria_Covered for c in s.split(';')}
rest = cg[(cg['Écart'] > 0) & (~cg.Criterion_ID.isin(covered))]
if rest.empty:
    st.caption('Tous les écarts identifiés sont ciblés ; leur réduction dépend de la réalisation effective et des critères comparables.')
else:
    with st.container(border=True):
        for _, r_ in rest.iterrows():
            st.markdown(f'- **{r_["Criterion"]}** ({names[r_["Criterion_ID"][:2]]}) — meilleure pratique : {r_["Pays de référence"]}')

from src.risk_analysis import risks
risk=risks('exploratory'); rm=risk[risk.Country=='Maroc'].copy(); mapping=D['a'] # mapping risk → criterion is documentary, not a forecast of risk reduction
from src.comparative_analysis import load
rm=rm.merge(load('regulatory_risks')[['Risk_ID','Criterion_ID']],on='Risk_ID',how='left')
rm['Ciblé par le scénario']=rm.Criterion_ID.isin(covered).map({True:'Oui',False:'Non'})
rm['Couverture actuelle']=rm.Coverage.map({'0':'Absente','0.5':'Partielle','1':'Complète','ND':'Non évaluée','NA':'Non applicable'}).fillna(rm.Coverage.astype(str))
with st.container(border=True):
    st.markdown('**Risques : couverture actuelle et ciblage du scénario**')
    st.dataframe(rm[['Risk','Activity','Couverture actuelle','Ciblé par le scénario']],hide_index=True,width='stretch')
    st.caption('Un risque ciblé ne signifie pas un risque réduit : aucun niveau futur de risque n’est estimé sans données opérationnelles.')
section('04', 'Exporter le benchmarking')
_, stats = sensitivity(sc)
sc['Indicateur de suivi']=sc.index.map(KPI)
roadmap = sc.sort_values(['Horizon', 'Rang'])[['Title', 'Horizon', 'Authority', 'Action', 'Condition','Indicateur de suivi']]
mat = d.rename(index=names)[list(d.columns)].round(1)
mat.loc['Indice de maturité'] = imr.round(1)
out = io.BytesIO()
with pd.ExcelWriter(out, engine='openpyxl') as xw:
    scenarios.round(2).to_excel(xw,sheet_name='Scénarios')
    dep.to_excel(xw,sheet_name='Dépendances')
    contribution(a,sc).round(3).to_excel(xw,sheet_name='Contribution')
    cg.to_excel(xw,sheet_name='Écarts par critère',index=False)
    pd.DataFrame({'Avant':before,'Après':after,'Référence':best}).to_excel(xw,sheet_name='Simulation')
    pd.DataFrame({'Poids':current_weights()}).to_excel(xw,sheet_name='Pondérations')
    pd.DataFrame({'Paramètre':['Réalisation (%)','Réformes choisies','Prérequis ajoutés','Convention ND NA'], 'Valeur':[realization*100, '; '.join(sorted(selected)), '; '.join(sorted(added)), '50 points décisionnels si référence chiffrée ; hors couverture mesurée']}).to_excel(xw,sheet_name='Hypothèses',index=False)
    mat.to_excel(xw, sheet_name='Maturité')
    dg.rename(index=names).round(1).to_excel(xw, sheet_name='Écarts')
    sc[['Title', 'Reference_Country', 'G', 'I', 'T', 'F', 'E', 'Score', 'Rang', 'Horizon']].round(1).rename(columns={
        'Title': 'Recommandation', 'Reference_Country': 'Pays de référence', 'G': 'Écart', 'I': 'Impact', 'T': 'Transposabilité', 'F': 'Faisabilité', 'E': 'Efficience', 'Score': 'Priorité'}).to_excel(xw, sheet_name='Priorisation')
    stats.round(0).join(sc.Title).to_excel(xw, sheet_name='Robustesse')
    roadmap.rename(columns={'Title': 'Recommandation', 'Authority': 'Autorités', 'Action': 'Mesure proposée'}).to_excel(xw, sheet_name='Feuille de route')
c1, c2 = st.columns(2)
c1.download_button('Télécharger le benchmarking (Excel)', out.getvalue(), 'benchmark_fintech_defi.xlsx',
                   'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', key='dl_xlsx', type='primary')
c2.download_button('Télécharger les recommandations (CSV)', sc.drop(columns=['Criteria_Covered']).to_csv().encode('utf-8-sig'), 'recommandations.csv', 'text/csv', key='dl_csv')
