import streamlit as st
from components.benchmark_ui import data, chart, header, section, pill, priority_matrix, quadrant
from src.benchmark_engine import KPI, reference_note

D = data()
names, sc = D['names'], D['scored']
header('Recommandations pour le Maroc', 'Réformes inspirées des meilleures pratiques internationales, classées par priorité.')

section('01', 'Matrice de priorisation', 'Chaque réforme est notée de 0 à 100 sur cinq critères ; la colonne Priorité détermine le rang (1 = à engager en premier).')
with st.container(border=True):
    chart(priority_matrix(sc))
    st.caption('Écart : retard constaté du Maroc, calculé sur le corpus. Impact, transposabilité, faisabilité et efficience : appréciations proposées par l’auteur, à valider. '
               'Une priorité élevée n’est pas une preuve d’efficacité.')

section('02', 'Matrice impact – faisabilité', 'Le numéro dans la bulle est le rang de la matrice ci-dessus ; la taille indique l’écart, la couleur la priorité.')
with st.container(border=True):
    chart(quadrant(sc))

section('03', 'Fiches de recommandation')
pick = st.selectbox('Recommandation', sc.index.tolist(), format_func=lambda i: f'{int(sc.loc[i, "Rang"])}. {sc.loc[i, "Title"]}', key='fiche_pick')
x = sc.loc[pick]
with st.container(border=True):
    st.markdown(f'### {x.Title}')
    st.markdown(pill('Dimension : ' + names[x.Dimension_ID]) + pill('Référence : ' + x.Reference_Country) + pill(x.Horizon, '#F3EBD0') + pill(f'Priorité {x.Score:.0f}/100', '#0B2B26', '#FFFFFF'), unsafe_allow_html=True)
    a, b = st.columns(2, gap='large')
    a.markdown(f'**Pratique internationale**  \n{x.Practice}')
    b.markdown(f'**Mesure proposée pour le Maroc**  \n{x.Action}')
    a.markdown(f'**Autorités concernées**  \n{x.Authority}')
    b.markdown(f'**Bénéfice attendu**  \n{x.Benefit}')
    st.markdown(f'**Condition de réussite**  \n{x.Condition}')
    st.markdown('**Indicateur de suivi proposé** — ' + KPI[pick])
    st.caption(reference_note(D['a'], x))
    st.caption('Recommandation conditionnelle, à valider juridiquement avant toute mise en œuvre.')
