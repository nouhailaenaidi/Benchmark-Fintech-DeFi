import streamlit as st
from components.benchmark_ui import data, chart, header, section, maturity_matrix, criteria_heatmap, legend_status
from src.legal_matrix import dimension_table, inventory_view, capital_view, sandbox_table

D = data()
a, d, imr, names, cm = D['a'], D['d'], D['imr'], D['names'], D['cm']
header('Matrice comparative', 'Ce que prévoit le cadre de chaque pays, par thème du sujet, et à quel niveau de couverture.')
tab1, tab2, tab3 = st.tabs(['Vue d’ensemble', 'Comparaison juridique', 'Agrément et sandbox'])

with tab1:
    section('01', 'Matrice de maturité par dimension', 'Couverture du cadre réglementaire sur les critères évalués dans les quatre pays (0–100).')
    with st.container(border=True):
        chart(maturity_matrix(d, imr, names))
        st.caption('Niveaux : embryonnaire (< 20) · partiel (20–44) · intermédiaire (45–69) · avancé (70–89) · complet (≥ 90). '
                   'La couverture mesure l’existence d’un dispositif, pas son efficacité. '
                   'LCB-FT : les deux critères sur les prestataires d’actifs virtuels, non applicables au Maroc et en Égypte, sont exclus ; cette dimension n’est donc pas comparable pour les cryptoactifs.')
    section('02', 'Les 40 critères, pays par pays')
    options = ['Toutes les dimensions'] + [f'{k} · {names[k]}' for k in d.index]
    choice = st.selectbox('Dimension affichée', options, key='mat_dim')
    dims = None if choice == options[0] else [choice.split(' · ')[0]]
    with st.container(border=True):
        legend_status()
        chart(criteria_heatmap(cm, dims))
    nd, na = int((cm == 'ND').sum().sum()), int((cm == 'NA').sum().sum())
    st.caption(f'{len(cm) - 3}/{len(cm)} critères comparables dans les quatre pays ({nd} non évalués, {na} non applicables). '
               f'Évaluations validées par un relecteur humain : {(a.Review_Status == "Validé humain").sum()} sur {len(a)} ; les autres restent des propositions à valider.')

with tab2:
    section('01', 'Comparaison juridique par thème', 'Pour chaque critère : le niveau de couverture, la règle relevée, le texte cité et son statut. Le survol d’une règle affiche sa limite.')
    labels = {f'{k} · {names[k]}': k for k in d.index}
    theme = st.selectbox('Thème', list(labels), key='theme_juridique')
    st.markdown(dimension_table(a, labels[theme]), unsafe_allow_html=True)
    st.caption('Statuts : « en vigueur (présumé) » signifie que la vigueur n’a pas été vérifiée sur la version consolidée. Un projet de loi ou un texte non contraignant n’est jamais noté comme un texte en vigueur.')
    section('02', 'Inventaire des textes', 'Référence, nature, autorité, dates et statut juridique des textes mobilisés.')
    pays = st.selectbox('Pays', ['Tous', 'Maroc', 'France', 'Nigéria', 'Égypte'], key='inv_pays')
    st.dataframe(inventory_view(None if pays == 'Tous' else pays), hide_index=True, width='stretch', height=420)

with tab3:
    section('01', 'Capital minimum exigé', 'Montants relevés dans les textes ; ils ne sont comparables qu’à activité équivalente.')
    st.dataframe(capital_view(), hide_index=True, width='stretch')
    section('02', 'Dispositifs de test et d’accompagnement', 'Sandboxes et parcours d’orientation : nature, durée, limites et sortie.')
    st.markdown(sandbox_table(), unsafe_allow_html=True)
    st.caption('Un parcours d’orientation n’est pas une sandbox dérogatoire : « ND » signale une information non vérifiée, pas une absence.')
