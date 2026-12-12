import pandas as pd
import streamlit as st
from components.benchmark_ui import (data, chart, header, section, pill, gap_matrix, gap_bars, criteria_gap_bars, heat, rank_matrix)
from src.benchmark_engine import COUNTRIES, FOREIGN, LEGAL_PROXIMITY, pareto, reference_note
from components.benchmark_ui import risk_matrix, pareto_chart, legend_status

D = data()
d, dg, cg, names, sc = D['d'], D['dg'], D['cg'], D['names'], D['scored']
header('Écarts et meilleures pratiques', 'Où le Maroc est en retard, et quelles pratiques étrangères peuvent être mobilisées.')
tab1, tab2 = st.tabs(['Écarts du Maroc', 'Meilleures pratiques et transposabilité'])

with tab1:
    section('01', 'Matrice des écarts', 'Écart de chaque pays au Maroc, en points de couverture. Terracotta : le Maroc est en retard ; vert : le Maroc est en avance.')
    with st.container(border=True):
        chart(gap_matrix(d, names))
    c1, c2 = st.columns([1, 1.15], gap='large')
    with c1:
        section('02', 'Écart à la meilleure pratique')
        with st.container(border=True):
            chart(gap_bars(dg, names))
    with c2:
        section('03', 'Critères les plus en retard')
        with st.container(border=True):
            chart(criteria_gap_bars(cg))
    st.info('Les critères non applicables au Maroc (restriction sur les prestataires d’actifs virtuels) sont exclus du calcul de la dimension LCB-FT ; '
            'l’absence d’écart sur cette dimension ne signifie pas absence de besoin de réforme.', icon=':material/info:')

    st.caption('Convention conservée : ND et NA marocains reçoivent 50 points si une référence étrangère chiffrée existe. Ce ne sont pas des écarts observés.')
    section('04','Concentration des écarts — Pareto')
    p=pareto(d)
    with st.container(border=True):
        chart(pareto_chart(p,names))
        st.caption('Écarts mesurés sur le périmètre commun, pondérés par dimension ; convention ND/NA exclue.')
    section('05','Couverture réglementaire des risques')
    with st.container(border=True):
        legend_status(); chart(risk_matrix())
        st.caption('Couverture des contrôles réglementaires du corpus ; ni probabilité de perte ni mesure du risque résiduel réel.')

with tab2:
    section('01', 'Matrice des pays de référence', '★ : pays disposant de la meilleure couverture sur la dimension.')
    z = d.copy()
    best = z[FOREIGN].max(axis=1)
    txt = z.copy().astype(object)
    for k in z.index:
        for c in COUNTRIES:
            v = z.loc[k, c]
            mark = ' ★' if c in FOREIGN and pd.notna(v) and abs(v - best[k]) < 1e-9 else ''
            txt.loc[k, c] = ('—' if pd.isna(v) else f'{v:.0f}') + mark
    z.index = [f'{k} · {names[k]}' for k in z.index]
    txt.index = z.index
    with st.container(border=True):
        chart(heat(z[COUNTRIES], '', text=txt[COUNTRIES], height=46 * len(z) + 100))

    section('02', 'Transposabilité des pratiques au Maroc', 'Aptitude de chaque pratique étrangère à être adaptée au contexte juridique et institutionnel marocain.')
    rec = sc.sort_values('Rang').copy()
    tm = pd.DataFrame({'Proximité juridique': rec.Reference_Country.map(LEGAL_PROXIMITY), 'Adéquation institutionnelle': rec.Institutional_Fit,
                       'Proportionnalité': rec.Proportionality, 'Transposabilité': rec['T']})
    tm.index = [f'{r.Reference_Country} · {r.Title}' for r in rec.itertuples()]
    with st.container(border=True):
        chart(heat(tm, '', height=40 * len(tm) + 90, margin_l=360))
        st.caption('Notes de 0 à 100 proposées par l’auteur du benchmark à partir d’une grille commune ; modifiables dans le fichier de notation.')

    section('03', 'Fiche d’une pratique de référence')
    pick = st.selectbox('Pratique', rec.index.tolist(), format_func=lambda i: f'{rec.loc[i, "Reference_Country"]} — {rec.loc[i, "Title"]}', key='pratique_pick')
    r = rec.loc[pick]
    with st.container(border=True):
        st.markdown(pill('Pays de référence : ' + r.Reference_Country) + pill(names[r.Dimension_ID]), unsafe_allow_html=True)
        st.markdown(f'**Pratique observée** — {r.Practice}')
        st.markdown(f'**Adaptation proposée pour le Maroc** — {r.Action}')
        st.markdown(f'**Condition de réussite** — {r.Condition}')
        st.caption(reference_note(D['a'],r))
