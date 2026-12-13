import io
import pandas as pd
import streamlit as st
from components.benchmark_ui import data, chart, header, section, calendar
from src.benchmark_engine import HORIZONS, KPI

D = data()
a, d, names, sc, cg, dg, imr = D['a'], D['d'], D['names'], D['scored'], D['cg'], D['dg'], D['imr']
header('Feuille de route', 'Calendrier indicatif des réformes, écarts non traités et export du benchmarking.')

section('01', 'Calendrier de mise en œuvre', 'L’horizon de chaque réforme découle de sa faisabilité (même règle que dans toutes les pages) ; il reste indicatif et à valider par les autorités.')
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
            st.markdown(f'**{r.Title}**  \n<span style="font-size:.82rem;color:#4b6a5c">{r.Authority} · rang {int(r.Rang)}</span>', unsafe_allow_html=True)

section('02', 'Écarts non traités par les recommandations', 'Écarts mesurés sur les critères évalués qu’aucune réforme ne cible directement.')
covered = {c for s in sc.Criteria_Covered for c in s.split(';')}
rest = cg[(cg['Écart'] > 0) & (~cg.Criterion_ID.isin(covered)) & (~cg['Convention 50'])]
if rest.empty:
    st.caption('Tous les écarts mesurés sont ciblés par au moins une recommandation.')
else:
    with st.container(border=True):
        for _, r_ in rest.iterrows():
            st.markdown(f'- **{r_["Criterion"]}** ({names[r_["Criterion_ID"][:2]]}) — meilleure pratique : {r_["Pays de référence"]}')
pending = cg[cg['Convention 50'] & ~cg.Criterion_ID.isin(covered)]
if len(pending):
    st.caption('Critères non évalués ou non applicables au Maroc, à vérifier : ' + ' ; '.join(pending['Criterion']) + '.')

section('03', 'Exporter le benchmarking')
mat = d.rename(index=names).round(1)
mat.loc['Indice de maturité'] = imr.round(1)
road = sc.assign(Indicateur=sc.index.map(KPI)).sort_values(['Horizon', 'Rang'])[['Rang', 'Title', 'Horizon', 'Authority', 'Action', 'Condition', 'Indicateur']]
juridique = a[['Country', 'Criterion_ID', 'Legal_Provision', 'Coverage', 'Limitation', 'Confidence_Level', 'Review_Status']]
out = io.BytesIO()
with pd.ExcelWriter(out, engine='openpyxl') as xw:
    mat.to_excel(xw, sheet_name='Maturité')
    dg.rename(index=names).round(1).to_excel(xw, sheet_name='Écarts')
    cg.to_excel(xw, sheet_name='Écarts par critère', index=False)
    sc[['Title', 'Reference_Country', 'G', 'I', 'T', 'F', 'E', 'Score', 'Rang', 'Horizon']].round(1).rename(columns={
        'Title': 'Recommandation', 'Reference_Country': 'Pays de référence', 'G': 'Écart', 'I': 'Impact', 'T': 'Transposabilité', 'F': 'Faisabilité', 'E': 'Efficience', 'Score': 'Priorité'}).to_excel(xw, sheet_name='Priorisation')
    road.rename(columns={'Title': 'Recommandation', 'Authority': 'Autorités', 'Action': 'Mesure proposée'}).to_excel(xw, sheet_name='Feuille de route', index=False)
    juridique.to_excel(xw, sheet_name='Comparaison juridique', index=False)
c1, c2 = st.columns(2)
c1.download_button('Télécharger le benchmarking (Excel)', out.getvalue(), 'benchmark_fintech_defi.xlsx',
                   'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', key='dl_xlsx', type='primary')
c2.download_button('Télécharger les recommandations (CSV)', sc.drop(columns=['Criteria_Covered']).to_csv().encode('utf-8-sig'), 'recommandations.csv', 'text/csv', key='dl_csv')
