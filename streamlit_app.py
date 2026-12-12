import streamlit as st
from src.comparative_analysis import COUNTRIES
st.set_page_config(page_title='Benchmark international | Fintech & DeFi', layout='wide', initial_sidebar_state='expanded')
from components.ui import style, dimension_names
from components.interface_palette import apply_interface_palette
from components.sidebar import render_sidebar
style()
apply_interface_palette()
render_sidebar()
# Valeurs par défaut conservées pour les vues historiques (masquées du sommaire).
if 'mode' not in st.session_state: st.session_state.mode = 'exploratory'
if 'countries' not in st.session_state: st.session_state.countries = COUNTRIES.copy()
if 'dimensions' not in st.session_state: st.session_state.dimensions = list(dimension_names())
items = [('p1_synthese', 'Synthèse', ':material/home:'), ('p2_maturite', 'Maturité', ':material/straighten:'),
         ('p3_ecarts', 'Écarts et bonnes pratiques', ':material/query_stats:'), ('p4_recommandations', 'Recommandations', ':material/trending_down:'),
         ('p5_feuille_route', 'Feuille de route', ':material/summarize:')]
pages = [st.Page('views/' + f + '.py', title=t, icon=i, default=k == 0) for k, (f, t, i) in enumerate(items)]
st.navigation(pages).run()
