import pandas as pd
import streamlit as st
from components.benchmark_ui import data, chart, header, section, pill, priority_matrix, quadrant, rank_matrix
from src.benchmark_engine import rescore, sensitivity, BASE_WEIGHTS, CRITERIA, contribution, uncertainty, KPI, reference_note
from components.benchmark_ui import heat, current_weights

D = data()
names, base = D['names'], D['scored']
header('Recommandations pour le Maroc', 'Hiérarchisation des réformes inspirées des meilleures pratiques internationales.')

section('01', 'Ajuster les priorités', 'Le classement se recalcule instantanément selon l’importance accordée à chaque critère.')
if st.session_state.pop('reset_weights', False):
    for k in CRITERIA:
        st.session_state['w_' + k] = BASE_WEIGHTS[k]
with st.container(border=True):
    cols = st.columns(5)
    weights = {}
    for col, (k, label) in zip(cols, CRITERIA.items()):
        weights[k] = col.slider(label, 0, 100, current_weights()[k], 5, key='w_' + k)
    if sum(weights.values()) == 0:
        st.warning('Au moins un critère doit avoir un poids positif.')
        st.stop()
    if st.button('Rétablir la pondération de référence', key='btn_reset'):
        st.session_state['reset_weights'] = True
        st.rerun()
st.session_state.active_benchmark_weights = weights.copy()
sc = rescore(base, weights)

section('02', 'Matrice de priorisation', 'Chaque réforme est notée de 0 à 100 sur cinq critères ; la colonne Priorité détermine le rang.')
with st.container(border=True):
    chart(priority_matrix(sc))
    st.caption('Écart : retard constaté du Maroc · Impact : bénéfice économique et financier attendu · Transposabilité : adaptation au cadre marocain · '
               'Faisabilité : capacités institutionnelles et techniques · Efficience : rapport bénéfice/coût attendu.')

section('03', 'Matrice impact – faisabilité', 'Taille des bulles : importance de l’écart ; couleur : priorité globale.')
with st.container(border=True):
    chart(quadrant(sc))

section('04', 'Robustesse du classement', 'Les réformes en tête restent-elles en tête lorsque les pondérations changent ?')
ranks, stats = sensitivity(base)
ranks['Choix actuel']=sc.Rang.reindex(ranks.index)
l, r = st.columns([1.7, 1], gap='large')
with l, st.container(border=True):
    st.markdown('**Rang selon six scénarios et le choix actuel**')
    chart(rank_matrix(ranks, sc))
with r, st.container(border=True):
    st.markdown('**Fréquence dans le top 5** (2 000 pondérations simulées, en %)')
    s = stats.loc[sc.index, 'Part du top 5 (%)']
    df = pd.DataFrame({'Réforme': [f'{i} · {sc.loc[i, "Title"]}' for i in s.index], 'Top 5 (%)': s.values})
    st.dataframe(df, hide_index=True, width='stretch', height=40 * len(df) + 38,
                 column_config={'Top 5 (%)': st.column_config.ProgressColumn('Top 5 (%)', min_value=0, max_value=100, format='%d %%')})
robust = stats[stats['Part du top 5 (%)'] >= 90].index.tolist()
if robust:
    st.success('Réformes dans le top 5 pour au moins 90 % des pondérations simulées : ' + ' ; '.join(f'**{base.loc[i, "Title"]}**' for i in sc.index if i in robust) + '.', icon=':material/verified:')

section('05','Contribution au rattrapage mesuré')
c=contribution(D['a'],sc); labels=c.copy(); labels['Total']=labels.sum(axis=1); labels.index=[f'{i} · {sc.loc[i,"Title"]}' for i in labels.index]
with st.container(border=True):
    chart(heat(labels,lo=0,hi=max(1,labels.max().max()),fmt='{:.2f}',margin_l=330))
    st.caption('Gain maximal individuel en points d’indice pondéré, à 100 % de réalisation. Les gains individuels ne sont pas additifs en cas de chevauchement. ND/NA exclus.')
section('06','Sensibilité aux notes proposées')
delta=st.slider('Variation des notes qualitatives (± points)',0,30,10,5,key='note_delta')
u=uncertainty(sc,weights,delta=delta)
u.index=[f'{i} · {sc.loc[i,"Title"]}' for i in u.index]
chart(heat(u[['Top 5 (%)']],lo=0,hi=100,margin_l=330))
st.caption('2 000 scénarios uniformes autour des notes proposées ; fréquence simulée, pas probabilité de succès. La proximité juridique et les autres notes restent des hypothèses à valider.')
section('07', 'Fiches de recommandation')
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
    st.markdown('**Indicateur de suivi proposé** — '+KPI[pick])
    st.caption(reference_note(D['a'],x))
    st.caption('Recommandation conditionnelle, à valider juridiquement avant toute mise en œuvre.')
