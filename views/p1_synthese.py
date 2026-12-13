import streamlit as st
from components.benchmark_ui import data, chart, header, section, pill, maturity_bars, radar
from src.benchmark_engine import level, COUNTRIES, rescore, common_matrix
from components.benchmark_ui import current_weights

D = data()
d, imr, dg, names, sc = D['d'], D['imr'], D['dg'], D['names'], D['scored']
sc=rescore(sc,current_weights())
header('Benchmark international Fintech & DeFi', 'Maroc · France (UE) · Nigéria · Égypte — maturité réglementaire, écarts à la meilleure pratique et réformes à engager.')

section('01', 'Positionnement du Maroc')
left, right = st.columns([1, 1.1], gap='large')
with left:
    with st.container(border=True):
        st.markdown('**Indice de maturité réglementaire** (0–100)')
        chart(maturity_bars(imr))
        st.caption('Couverture documentaire pondérée sur les critères communs aux quatre pays. Classement exploratoire, non mesure de l’efficacité.')
with right:
    with st.container(border=True):
        st.markdown('**Profil réglementaire par dimension**')
        chart(radar(d, names))

section('02', 'Messages clés')
rank = int(imr.rank(ascending=False)[COUNTRIES[0]])
best = imr.drop('Maroc').idxmax()
worst = dg.sort_values('Écart', ascending=False).head(3)
close = dg[dg['Écart'] <= 15]
top3 = sc.sort_values('Rang').head(3)
c1, c2, c3 = st.columns(3, gap='medium')
with c1, st.container(border=True, height=250):
    st.markdown('##### Position d’ensemble')
    st.write(f'Le Maroc se place **{rank}ᵉ sur 4** avec un indice de **{imr["Maroc"]:.0f}/100** (niveau {level(imr["Maroc"]).lower()}), '
             f'contre **{imr[best]:.0f}** pour {best}, première du classement.')
with c2, st.container(border=True, height=250):
    st.markdown('##### Retards les plus marqués')
    for k, r in worst.iterrows():
        st.markdown(f'- **{names[k]}** : {r["Écart"]:.0f} pts de retard (référence : {r["Pays de référence"].split(" / ")[0]})')
    if len(close):
        st.caption('À niveau ou proche (≤ 15 pts) : ' + ', '.join(names[k] for k in close.index) + '.' + (' LCB-FT : hors prestataires d’actifs virtuels, non comparables.' if 'D8' in close.index else ''))
with c3, st.container(border=True, height=250):
    st.markdown('##### Réformes prioritaires')
    for rid, r in top3.iterrows():
        st.markdown(f'**{int(r.Rang)}.** {r.Title}')
    st.caption('Classement détaillé dans « Recommandations ».')

section('03', 'Cinq réformes à engager en priorité')
st.caption('Score de priorité sur 100, combinant écart constaté, impact, transposabilité, faisabilité et efficience.')
for rid, r in sc.sort_values('Rang').head(5).iterrows():
    with st.container(border=True):
        a, b, c, e = st.columns([.35, 3.3, 2.2, 1.6], vertical_alignment='center')
        a.markdown(f'### {int(r.Rang)}')
        b.markdown(f'**{r.Title}**  \n{r.Action}')
        c.markdown(pill('Réf. ' + r.Reference_Country, '#DAF1DE') + pill(r.Horizon.split(' (')[0], '#F3EBD0') + '<br><span style="font-size:.8rem;color:#4b6a5c">' + r.Authority + '</span>', unsafe_allow_html=True)
        e.progress(int(round(r.Score)), text=f'Priorité {r.Score:.0f}/100')
