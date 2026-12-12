import streamlit as st
from components.benchmark_ui import data, chart, header, section, maturity_matrix, criteria_heatmap, legend_status
from src.benchmark_engine import DIM_WEIGHTS, common_matrix

D = data()
d, imr, names, cm = D['d'], D['imr'], D['names'], D['cm']
header('Maturité réglementaire', 'Mesure comparée du degré de couverture du cadre juridique, par dimension et par critère.')

section('01', 'Matrice de maturité par dimension', 'Couverture du cadre réglementaire sur les critères communs (0–100). La dernière ligne agrège les huit dimensions.')
with st.container(border=True):
    chart(maturity_matrix(d, imr, names))
    st.caption('Niveaux : embryonnaire (< 20) · partiel (20–44) · intermédiaire (45–69) · avancé (70–89) · complet (≥ 90). '
               'La couverture mesure l’existence d’un dispositif, pas son efficacité.')
with st.expander('Poids des dimensions dans l’indice de maturité'):
    st.write(' · '.join(f'{names[k]} {w} %' for k, w in DIM_WEIGHTS.items()))
    st.caption('Choix méthodologique de l’auteur : cryptoactifs et statut juridique pèsent davantage ; les critères non applicables ou non vérifiés sont exclus du calcul.')

section('02', 'Matrice détaillée par critère', 'Situation de chaque pays sur les 40 critères du benchmark.')
options = ['Toutes les dimensions'] + [f'{k} · {names[k]}' for k in d.index]
choice = st.selectbox('Dimension affichée', options, key='mat_dim')
dims = None if choice == options[0] else [choice.split(' · ')[0]]
with st.container(border=True):
    legend_status()
    chart(criteria_heatmap(cm, dims))

section('03','Périmètre et fiabilité des comparaisons')
a=D['a']; common=common_matrix(a); n=len(common)
st.caption(f'{n}/{len(cm)} critères comparables simultanément ; ND et NA exclus de la couverture mesurée. La convention de 50 points est réservée aux écarts décisionnels par critère.')
from components.benchmark_ui import heat
import pandas as pd
q=pd.DataFrame({'Évalués':cm.apply(lambda s:pd.to_numeric(s,errors='coerce').notna().sum()),'ND':cm.eq('ND').sum(),'NA':cm.eq('NA').sum()})
chart(heat(q.T,lo=0,hi=len(cm),fmt='{:.0f}',height=245))
st.caption(f"Évaluations humaines validées : {(a.Review_Status=='Validé humain').sum()} sur {len(a)}. Les autres observations restent exploratoires.")
