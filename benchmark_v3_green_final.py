#!/usr/bin/env python3
"""Complément final pour la V3 Green déjà installée à cinq pages.
Conserve navigation, palette, corpus et notation personnalisée. ND/NA : écart conventionnel de 50 points lorsqu’une référence chiffrée existe.
Usage : python benchmark_v3_green_final.py [--project CHEMIN] [--dry-run] [--restore]
"""
from pathlib import Path
from datetime import datetime
import argparse, hashlib, shutil, tempfile

FILES = {'src/benchmark_engine.py': '"""Moteur du benchmarking : maturité, écarts, bonnes pratiques, priorisation, '
                            'robustesse.\n'
                            'Les évaluations de couverture viennent du corpus existant (non modifié). Les '
                            "notes d'impact, de\n"
                            'transposabilité et de faisabilité viennent de data/benchmark_scoring.csv (à '
                            'valider par l\'auteur)."""\n'
                            'import numpy as np\n'
                            'import pandas as pd\n'
                            'from src.comparative_analysis import COUNTRIES, load, assessments\n'
                            '\n'
                            'FOREIGN = COUNTRIES[1:]\n'
                            "DIM_WEIGHTS = {'D1': 15, 'D2': 12, 'D3': 12, 'D4': 15, 'D5': 10, 'D6': 12, "
                            "'D7': 12, 'D8': 12}\n"
                            "CRITERIA = {'G': 'Importance de l’écart', 'I': 'Impact attendu', 'T': "
                            "'Transposabilité', 'F': 'Faisabilité', 'E': 'Efficience'}\n"
                            "BASE_WEIGHTS = {'G': 30, 'I': 25, 'T': 20, 'F': 15, 'E': 10}\n"
                            'SCENARIOS = {\n'
                            "    'Référence': BASE_WEIGHTS,\n"
                            "    'Pondération égale': {'G': 20, 'I': 20, 'T': 20, 'F': 20, 'E': 20},\n"
                            "    'Priorité aux écarts': {'G': 45, 'I': 20, 'T': 15, 'F': 10, 'E': 10},\n"
                            "    'Priorité à l’impact': {'G': 20, 'I': 40, 'T': 15, 'F': 15, 'E': 10},\n"
                            "    'Priorité à la transposabilité': {'G': 20, 'I': 20, 'T': 35, 'F': 15, 'E': "
                            '10},\n'
                            "    'Priorité à la faisabilité': {'G': 20, 'I': 20, 'T': 15, 'F': 35, 'E': "
                            '10},\n'
                            '}\n'
                            "LEGAL_PROXIMITY = {'France': 80, 'Égypte': 75, 'Nigéria': 55}\n"
                            "HORIZONS = ['Court terme (0–12 mois)', 'Moyen terme (12–24 mois)', 'Long terme "
                            "(24–36 mois)']\n"
                            "LEVELS = [(90, 'Complet'), (70, 'Avancé'), (45, 'Intermédiaire'), (20, "
                            "'Partiel'), (-1, 'Embryonnaire')]\n"
                            '\n'
                            '\n'
                            'def level(score):\n'
                            '    if pd.isna(score):\n'
                            "        return 'Non évalué'\n"
                            '    return next(label for floor, label in LEVELS if score >= floor)\n'
                            '\n'
                            '\n'
                            'def horizon(f):\n'
                            '    return HORIZONS[0] if f >= 70 else HORIZONS[1] if f >= 50 else HORIZONS[2]\n'
                            '\n'
                            '\n'
                            'def short_dimension_names(a):\n'
                            '    return '
                            "a.drop_duplicates('Dimension_ID').set_index('Dimension_ID').Dimension.to_dict()\n"
                            '\n'
                            '\n'
                            'def criteria_matrix(a):\n'
                            '    """Critère × pays ; valeurs 0 / 0,5 / 1 ou \'ND\' / \'NA\'."""\n'
                            "    m = a.pivot(index=['Dimension_ID', 'Criterion_ID', 'Criterion'], "
                            "columns='Country', values='Coverage')\n"
                            '    return m.reindex(columns=COUNTRIES)\n'
                            '\n'
                            '\n'
                            'def common_matrix(a):\n'
                            "    m = criteria_matrix(a).apply(pd.to_numeric, errors='coerce')\n"
                            '    return m.loc[m.isin([0,.5,1]).all(axis=1)]\n'
                            '\n'
                            '\n'
                            'def dimension_scores(a):\n'
                            '    """Identical perimeter across countries; ND/NA remain outside measured '
                            'coverage."""\n'
                            '    return '
                            '(common_matrix(a).groupby(level=0).mean()*100).reindex(columns=COUNTRIES,index=sorted(DIM_WEIGHTS))\n'
                            '\n'
                            '\n'
                            'def maturity_index(d):\n'
                            '    w = pd.Series(DIM_WEIGHTS, dtype=float)\n'
                            '    out = {}\n'
                            '    for c in d.columns:\n'
                            '        s = d[c].dropna()\n'
                            '        out[c] = float((s * w[s.index]).sum() / w[s.index].sum()) if len(s) '
                            'else np.nan\n'
                            '    return pd.Series(out)\n'
                            '\n'
                            '\n'
                            'def dimension_gaps(d):\n'
                            '    """Écart du Maroc à la meilleure pratique, par dimension (points)."""\n'
                            '    best = d[FOREIGN].max(axis=1)\n'
                            "    leaders = d[FOREIGN].apply(lambda r: ' / '.join(r.index[(r == r.max()) & "
                            'r.notna()]), axis=1)\n'
                            "    return pd.DataFrame({'Maroc': d['Maroc'], 'Meilleure pratique': best, 'Pays "
                            "de référence': leaders,\n"
                            "                         'Écart': (best - d['Maroc']).clip(lower=0)})\n"
                            '\n'
                            '\n'
                            'def criterion_gaps(a):\n'
                            '    m = criteria_matrix(a)\n'
                            "    num = m.apply(pd.to_numeric, errors='coerce')\n"
                            '    best = num[FOREIGN].max(axis=1)\n'
                            "    ref = num[FOREIGN].apply(lambda r: ' / '.join(r.index[(r == r.max()) & "
                            "r.notna()]) if r.notna().any() else '', axis=1)\n"
                            "    mar = num['Maroc']\n"
                            '    gap = ((best - mar) * 100).where(mar.notna(), '
                            '50.0).clip(lower=0).where(best.notna())\n'
                            "    out = pd.DataFrame({'Maroc': m['Maroc'], 'Meilleure pratique': best * 100, "
                            "'Pays de référence': ref, 'Écart': gap,\n"
                            "                        'Non évalué': mar.isna(), 'Convention 50': mar.isna() & "
                            "best.notna(), 'Comparable': num.notna().all(axis=1)}).reset_index()\n"
                            '    return out\n'
                            '\n'
                            '\n'
                            'def recommendations():\n'
                            "    return load('benchmark_scoring')\n"
                            '\n'
                            '\n'
                            'def scoring(a, weights=None):\n'
                            '    """Tableau de priorisation : G, I, T, F, E, score, rang, horizon."""\n'
                            '    r = recommendations().copy()\n'
                            "    dg = dimension_gaps(dimension_scores(a))['Écart']\n"
                            "    cg = criterion_gaps(a).set_index('Criterion_ID')['Écart']\n"
                            '    rows = []\n'
                            '    for _, x in r.iterrows():\n'
                            "        crit = x.Criteria_Covered.split(';')\n"
                            '        g_crit = float(cg.reindex(crit).mean())\n'
                            '        g = 0.5 * g_crit + 0.5 * float(dg.get(x.Dimension_ID, np.nan))\n'
                            "        if pd.isna(g): raise ValueError('Écart insuffisamment renseigné : "
                            "'+x.Recommendation_ID)\n"
                            '        t = (LEGAL_PROXIMITY[x.Reference_Country] + x.Institutional_Fit + '
                            'x.Proportionality) / 3\n'
                            '        f = (x.Legislative_Ease + x.Capacity_Readiness) / 2\n'
                            "        rows.append({'G': g, 'I': float(x.Impact), 'T': t, 'F': f, 'E': "
                            'float(x.Efficiency)})\n'
                            '    s = pd.DataFrame(rows, index=r.Recommendation_ID)\n'
                            "    out = r.set_index('Recommendation_ID').join(s)\n"
                            '    out = rescore(out, weights or BASE_WEIGHTS)\n'
                            "    out['Horizon'] = out.F.map(horizon)\n"
                            '    return out\n'
                            '\n'
                            '\n'
                            'def rescore(df, weights):\n'
                            '    w = pd.Series(weights, dtype=float)\n'
                            '    if not np.isfinite(w).all() or (w<0).any() or w.sum()<=0: raise '
                            "ValueError('Pondération invalide')\n"
                            '    w = w / w.sum()\n'
                            '    df = df.copy()\n'
                            "    df['Score'] = sum(df[k] * w[k] for k in CRITERIA)\n"
                            "    df['Rang'] = df.Score.rank(ascending=False, method='min').astype(int)\n"
                            "    return df.sort_values(['Rang', 'Score'], ascending=[True, False])\n"
                            '\n'
                            '\n'
                            'def sensitivity(df, draws=2000, seed=7):\n'
                            '    """Rang de chaque recommandation selon des jeux de pondérations alternatifs '
                            'et tirages aléatoires."""\n'
                            '    ranks = pd.DataFrame({name: rescore(df, w).Rang for name, w in '
                            'SCENARIOS.items()}).reindex(df.index)\n'
                            '    base = np.array([BASE_WEIGHTS[k] for k in CRITERIA], dtype=float)\n'
                            '    rng = np.random.default_rng(seed)\n'
                            '    sample = rng.dirichlet(base / base.sum() * 20, size=draws)\n'
                            '    sc = df[list(CRITERIA)].to_numpy() @ sample.T\n'
                            '    rk = (-sc).argsort(axis=0).argsort(axis=0) + 1\n'
                            "    stats = pd.DataFrame({'Rang médian': np.median(rk, axis=1), 'Meilleur "
                            "rang': rk.min(axis=1), 'Moins bon rang': rk.max(axis=1),\n"
                            "                          'Part du top 3 (%)': (rk <= 3).mean(axis=1) * 100, "
                            "'Part du top 5 (%)': (rk <= 5).mean(axis=1) * 100},\n"
                            '                         index=df.index)\n'
                            '    return ranks, stats\n'
                            '\n'
                            '\n'
                            "DEPENDENCIES = {'REC4': ('REC1',), 'REC5': ('REC1',), 'REC12': ('REC1',), "
                            "'REC3': ('REC2',), 'REC11': ('REC2',), 'REC9': ('REC2',)}\n"
                            '# Proposed sequencing for this project, not legal prerequisites established by '
                            'law.\n'
                            "KPI = {'REC1':'Part des prestataires identifiés ayant un agrément', "
                            "'REC2':'Délai médian de traitement des dossiers mixtes', 'REC3':'Taux de sortie "
                            "du sandbox vers un agrément', 'REC4':'Ratio réserves / engagements de "
                            "remboursement', 'REC5':'Part des transferts soumis à la Travel Rule conformes', "
                            "'REC6':'Délai médian de rétablissement après incident', 'REC7':'Part des "
                            "contrats intelligents concernés audités', 'REC8':'Taux de réclamations résolues "
                            "dans le délai cible', 'REC9':'Délai médian d’instruction des dossiers', "
                            "'REC10':'Part des dossiers dont le périmètre réglementaire est clarifié', "
                            "'REC11':'Part des rapports de supervision remis à temps', 'REC12':'Part des "
                            "prestataires concernés dont la ségrégation est contrôlée'}\n"
                            "SCENARIO_PORTFOLIOS = {'Prudent':['REC2','REC3','REC6','REC11'], "
                            "'Équilibré':['REC2','REC3','REC6','REC11','REC9','REC10','REC1','REC12','REC8'], "
                            "'Ambitieux':list(KPI)}\n"
                            '# Hypothèses de réalisation, modifiables dans l’interface ; pas des '
                            'probabilités.\n'
                            '\n'
                            'def selected_with_prerequisites(ids):\n'
                            '    chosen=set(ids)\n'
                            '    while True:\n'
                            '        expanded=chosen|{p for r in chosen for p in DEPENDENCIES.get(r,())}\n'
                            '        if expanded==chosen:return chosen\n'
                            '        chosen=expanded\n'
                            '\n'
                            '\n'
                            'def contribution(a, scored):\n'
                            '    m=common_matrix(a); best=m[FOREIGN].max(axis=1); '
                            'gap=(best-m.Maroc).clip(lower=0)*100\n'
                            '    counts=m.groupby(level=0).size(); w=pd.Series(DIM_WEIGHTS,dtype=float)\n'
                            '    w=w/w[counts.index].sum()\n'
                            '    out={}\n'
                            '    for rid,x in scored.iterrows():\n'
                            '        '
                            "mask=m.index.get_level_values('Criterion_ID').isin(x.Criteria_Covered.split(';'))\n"
                            '        '
                            'sums=gap[mask].groupby(level=0).sum().reindex(counts.index,fill_value=0)\n'
                            '        '
                            'out[rid]=(sums/counts*w[counts.index]).reindex(sorted(DIM_WEIGHTS),fill_value=0)\n'
                            '    return pd.DataFrame(out).T\n'
                            '\n'
                            '\n'
                            'def projection(a, scored, n=None, *, selected=None, realization=.5):\n'
                            '    """Scenario on common measured criteria only; union prevents overlap."""\n'
                            "    if not 0<=realization<=1:raise ValueError('Réalisation hors limites')\n"
                            "    ids=scored.sort_values('Rang').head(n).index if selected is None else "
                            'selected\n'
                            "    ids=set(ids); top=scored.loc[scored.index.isin(ids)].sort_values('Rang')\n"
                            '    m=common_matrix(a); num=m.Maroc.copy(); best=m[FOREIGN].max(axis=1)\n'
                            "    covered={c for s in top.Criteria_Covered for c in s.split(';')}\n"
                            "    hit=m.index.get_level_values('Criterion_ID').isin(covered)\n"
                            '    after=(num+(best-num).clip(lower=0)*hit*realization).rename(num.name)\n'
                            '    def dim(s):return '
                            '(s.groupby(level=0).mean()*100).reindex(sorted(DIM_WEIGHTS))\n'
                            '    return dim(num),dim(after),top\n'
                            '\n'
                            '\n'
                            'def pareto(d):\n'
                            "    g=dimension_gaps(d)['Écart']*pd.Series(DIM_WEIGHTS)/100\n"
                            '    g=g.dropna().sort_values(ascending=False); share=g/g.sum()*100 if g.sum()>0 '
                            'else g*0\n'
                            "    return pd.DataFrame({'Contribution (%)':share,'Cumul (%)':share.cumsum()})\n"
                            '\n'
                            '\n'
                            'def uncertainty(sc, weights, delta=10, draws=2000, seed=17):\n'
                            '    """Sensitivity to subjective notes, not a statistical confidence '
                            'interval."""\n'
                            '    rng=np.random.default_rng(seed); w=np.array([weights[k] for k in '
                            'CRITERIA],dtype=float);w/=w.sum()\n'
                            '    z=sc[list(CRITERIA)].to_numpy(dtype=float)\n'
                            '    noise=rng.uniform(-delta,delta,(draws,len(sc),4)); '
                            'sample=np.broadcast_to(z,(draws,*z.shape)).copy()\n'
                            '    sample[:,:,1:]=np.clip(sample[:,:,1:]+noise,0,100)\n'
                            '    scores=sample@w; ranks=(-scores).argsort(axis=1).argsort(axis=1)+1\n'
                            "    return pd.DataFrame({'Top 5 (%)':(ranks<=5).mean(axis=0)*100,'Rang "
                            "médian':np.median(ranks,axis=0)},index=sc.index)\n"
                            '\n'
                            '\n'
                            'def reference_note(a, row):\n'
                            "    m=criteria_matrix(a).apply(pd.to_numeric,errors='coerce'); "
                            "ids=row.Criteria_Covered.split(';')\n"
                            '    '
                            "q=m.loc[m.index.get_level_values('Criterion_ID').isin(ids),FOREIGN].dropna()\n"
                            "    if q.empty:return 'Comparaison de la pratique à approfondir : aucun critère "
                            "étranger commun.'\n"
                            "    v=q.mean()*100; leaders=' / '.join(v.index[np.isclose(v,v.max())]); "
                            'ref=row.Reference_Country\n'
                            "    if np.isclose(v[ref],v.max()): return f'Référence alignée sur la meilleure "
                            "couverture des critères étrangers communs ({len(q)} critères).'\n"
                            "    return f'{ref} : {v[ref]:.0f}/100 contre {v.max():.0f}/100 ({leaders}), sur "
                            '{len(q)} critères étrangers communs. Choix d’adaptation proposé, à justifier ; '
                            "le pays le mieux couvert n’est pas automatiquement le plus transposable.'\n",
 'components/benchmark_ui.py': '"""Briques d\'affichage du benchmarking : matrices, graphiques, en-têtes. '
                               'Aucune source ni texte juridique."""\n'
                               'import html\n'
                               'import numpy as np\n'
                               'import pandas as pd\n'
                               'import plotly.graph_objects as go\n'
                               'import streamlit as st\n'
                               'from src.comparative_analysis import COUNTRIES, assessments\n'
                               'from src.benchmark_engine import (dimension_scores, maturity_index, '
                               'dimension_gaps, criterion_gaps, criteria_matrix,\n'
                               '                                  scoring, short_dimension_names, level, '
                               'DIM_WEIGHTS, FOREIGN)\n'
                               'from services.store import version, revision\n'
                               '\n'
                               "COUNTRY_COLORS = {'Maroc': '#B4532A', 'France': '#235347', 'Nigéria': "
                               "'#59866B', 'Égypte': '#9CC3A8'}\n"
                               "SCALE = [[0, '#F1D5C6'], [.42, '#F6EDCF'], [.75, '#9ECBAA'], [1, "
                               "'#1F7A5A']]\n"
                               "GAP_SCALE = [[0, '#2E8B63'], [.5, '#F7F4EA'], [1, '#B4532A']]\n"
                               "INK = '#0B2B26'\n"
                               '\n'
                               '\n'
                               '@st.cache_data(show_spinner=False)\n'
                               'def _load(v, r):\n'
                               "    a = assessments('exploratory')\n"
                               '    d = dimension_scores(a)\n'
                               "    return {'a': a, 'd': d, 'imr': maturity_index(d), 'dg': "
                               "dimension_gaps(d), 'cg': criterion_gaps(a),\n"
                               "            'cm': criteria_matrix(a), 'scored': scoring(a), 'names': "
                               'short_dimension_names(a)}\n'
                               '\n'
                               '\n'
                               'def data():\n'
                               '    return _load(version(), revision())\n'
                               '\n'
                               '\n'
                               'def chart(fig, **kw):\n'
                               "    kw.setdefault('width', 'stretch')\n"
                               "    kw.setdefault('theme', None)\n"
                               "    kw.setdefault('config', {'displayModeBar': False})\n"
                               '    return st.plotly_chart(fig, **kw)\n'
                               '\n'
                               '\n'
                               'def header(title, subtitle):\n'
                               "    st.markdown(f'<div "
                               'class="bm-hero"><div><h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p></div></div>\',\n'
                               '                unsafe_allow_html=True)\n'
                               '\n'
                               '\n'
                               'def section(num, label, note=None):\n'
                               "    st.markdown(f'<div "
                               'class="bm-section"><span>{html.escape(num)}</span>{html.escape(label)}</div>\', '
                               'unsafe_allow_html=True)\n'
                               '    if note:\n'
                               '        st.caption(note)\n'
                               '\n'
                               '\n'
                               "def pill(text, color='#DAF1DE', fg='#163832'):\n"
                               "    return f'<span "
                               'style="background:{color};color:{fg};border-radius:999px;padding:2px '
                               '10px;font-size:.78rem;font-weight:600;margin-right:6px;white-space:nowrap">{html.escape(text)}</span>\'\n'
                               '\n'
                               '\n'
                               'def _text_color(v, lo, hi):\n'
                               '    if pd.isna(v):\n'
                               '        return INK\n'
                               "    return '#FFFFFF' if (v - lo) / (hi - lo + 1e-9) > .78 else INK\n"
                               '\n'
                               '\n'
                               "def heat(df, title='', lo=0, hi=100, scale=SCALE, fmt='{:.0f}', height=None, "
                               'text=None, colorbar=False, margin_l=190,\n'
                               "         xside='top', reverse_text_scale=False):\n"
                               '    """Matrice thermique générique, valeurs écrites dans chaque cellule."""\n'
                               "    z = df.apply(pd.to_numeric, errors='coerce')\n"
                               "    labels = text if text is not None else z.map(lambda v: '—' if pd.isna(v) "
                               'else fmt.format(v))\n'
                               '    fig = go.Figure(go.Heatmap(z=z.to_numpy(), x=list(df.columns), '
                               'y=list(df.index), zmin=lo, zmax=hi, colorscale=scale,\n'
                               '                               xgap=3, ygap=3, showscale=colorbar, '
                               'hoverongaps=False,\n'
                               "                               hovertemplate='%{y}<br>%{x} : "
                               "%{z:.0f}<extra></extra>'))\n"
                               '    for i, y in enumerate(df.index):\n'
                               '        for j, x in enumerate(df.columns):\n'
                               '            v = z.iat[i, j]\n'
                               '            col = _text_color(v, lo, hi) if not reverse_text_scale else INK\n'
                               '            fig.add_annotation(x=x, y=y, text=str(labels.iat[i, j]) if '
                               "hasattr(labels, 'iat') else str(labels[i][j]),\n"
                               '                               showarrow=False, font=dict(size=12, '
                               'color=col))\n'
                               '    fig.update_layout(title=title, height=height or max(240, 46 * len(df) + '
                               '110), margin=dict(l=margin_l, r=20, t=70 if title else 50, b=15),\n'
                               "                      plot_bgcolor='#F5F8F5', paper_bgcolor='#FFFFFF')\n"
                               '    fig.update_xaxes(side=xside, showgrid=False, tickfont=dict(size=12, '
                               'color=INK))\n'
                               "    fig.update_yaxes(autorange='reversed', showgrid=False, "
                               'tickfont=dict(size=12, color=INK))\n'
                               '    return fig\n'
                               '\n'
                               '\n'
                               'def maturity_matrix(d, imr, names):\n'
                               "    rows = {f'{k} · {names[k]}': d.loc[k] for k in d.index}\n"
                               '    df = pd.DataFrame(rows).T[COUNTRIES]\n'
                               "    df.loc['Indice de maturité'] = imr[COUNTRIES]\n"
                               "    txt = df.map(lambda v: '—' if pd.isna(v) else f'{v:.0f}<br><span "
                               'style="font-size:10px">{level(v)}</span>\')\n'
                               "    fig = heat(df, '', text=txt, height=46 * len(df) + 120)\n"
                               '    last = len(df) - 1\n'
                               "    fig.add_shape(type='rect', xref='paper', yref='y', x0=0, x1=1, y0=last - "
                               ".5, y1=last + .5, line=dict(color=INK, width=1.6), layer='above')\n"
                               '    return fig\n'
                               '\n'
                               '\n'
                               "STATUS = {1.0: 'Complet', 0.5: 'Partiel', 0.0: 'Absent', 'NA': 'Non "
                               "applicable', 'ND': 'Non évalué'}\n"
                               "STATUS_Z = {'Complet': 1.0, 'Partiel': .5, 'Absent': 0.0, 'Non applicable': "
                               "-.5, 'Non évalué': -1.0}\n"
                               "STATUS_COLORS = ['#E3E8E4', '#C9D1CC', '#E9B9A2', '#F2E3A9', '#1F7A5A']\n"
                               '\n'
                               '\n'
                               'def _status(v):\n'
                               "    if v in ('NA', 'ND'):\n"
                               '        return STATUS[v]\n'
                               '    try:\n'
                               '        return STATUS[float(v)]\n'
                               '    except (TypeError, ValueError, KeyError):\n'
                               "        return 'Non évalué'\n"
                               '\n'
                               '\n'
                               'def criteria_heatmap(cm, dims=None):\n'
                               '    m = cm.copy()\n'
                               '    if dims:\n'
                               "        m = m[m.index.get_level_values('Dimension_ID').isin(dims)]\n"
                               '    lab = m.map(_status)\n'
                               '    z = lab.map(STATUS_Z.get)\n'
                               '    scale, edges = [], [0, .125, .375, .625, .875, 1.0]\n'
                               '    for i, c in enumerate(STATUS_COLORS):\n'
                               '        scale += [[edges[i], c], [edges[i + 1], c]]\n'
                               "    ylabels = [f'{i[1]} · {i[2]}' for i in m.index]\n"
                               '    fig = go.Figure(go.Heatmap(z=z.to_numpy(), x=list(m.columns), y=ylabels, '
                               'zmin=-1, zmax=1, colorscale=scale, showscale=False,\n'
                               '                               xgap=3, ygap=3, text=lab.to_numpy(), '
                               "hovertemplate='%{y}<br>%{x} : %{text}<extra></extra>'))\n"
                               '    for i, y in enumerate(ylabels):\n'
                               '        for j, x in enumerate(m.columns):\n'
                               '            t = lab.iat[i, j]\n'
                               '            fig.add_annotation(x=x, y=y, text=t, showarrow=False, '
                               "font=dict(size=11, color='#FFFFFF' if t == 'Complet' else INK))\n"
                               '    fig.update_layout(height=max(260, 33 * len(m) + 90), margin=dict(l=230, '
                               "r=15, t=45, b=10), plot_bgcolor='#F5F8F5', paper_bgcolor='#FFFFFF')\n"
                               "    fig.update_xaxes(side='top', showgrid=False, tickfont=dict(size=12, "
                               'color=INK))\n'
                               "    fig.update_yaxes(autorange='reversed', showgrid=False, "
                               'tickfont=dict(size=11.5, color=INK))\n'
                               '    return fig\n'
                               '\n'
                               '\n'
                               'def legend_status():\n'
                               "    chips = [('Complet', '#1F7A5A', '#FFFFFF'), ('Partiel', '#F2E3A9', INK), "
                               "('Absent', '#E9B9A2', INK), ('Non applicable', '#C9D1CC', INK), ('Non "
                               "évalué', '#E3E8E4', INK)]\n"
                               "    st.markdown(''.join(pill(t, c, f) for t, c, f in chips), "
                               'unsafe_allow_html=True)\n'
                               '\n'
                               '\n'
                               'def radar(d, names):\n'
                               '    cats = [names[k] for k in d.index]\n'
                               '    fig = go.Figure()\n'
                               '    for c in COUNTRIES:\n'
                               '        v = d[c].tolist()\n'
                               '        fig.add_trace(go.Scatterpolar(r=v + v[:1], theta=cats + cats[:1], '
                               "name=c, fill='toself' if c == 'Maroc' else None,\n"
                               '                                      line=dict(color=COUNTRY_COLORS[c], '
                               "width=3 if c == 'Maroc' else 1.8),\n"
                               "                                      fillcolor='rgba(180,83,42,.16)' if c "
                               "== 'Maroc' else None))\n"
                               '    fig.update_layout(polar=dict(radialaxis=dict(range=[0, 100], '
                               "tickvals=[25, 50, 75, 100], gridcolor='#DCE8DF', tickfont=dict(size=10)),\n"
                               '                                 angularaxis=dict(tickfont=dict(size=12, '
                               'color=INK))),\n'
                               '                      height=420, margin=dict(l=40, r=40, t=30, b=20), '
                               "legend=dict(orientation='h', y=-.08, x=.5, xanchor='center'))\n"
                               '    return fig\n'
                               '\n'
                               '\n'
                               'def maturity_bars(imr):\n'
                               '    s = imr.sort_values()\n'
                               "    fig = go.Figure(go.Bar(x=s.values, y=s.index, orientation='h', "
                               'marker_color=[COUNTRY_COLORS[c] for c in s.index],\n'
                               "                           text=[f'{v:.0f}  ·  {level(v)}' for v in "
                               "s.values], textposition='outside', cliponaxis=False,\n"
                               "                           hovertemplate='%{y} : %{x:.1f}<extra></extra>'))\n"
                               '    fig.update_layout(height=300, margin=dict(l=10, r=120, t=20, b=10), '
                               'xaxis=dict(range=[0, 118], showgrid=False, visible=False),\n'
                               '                      yaxis=dict(tickfont=dict(size=13, color=INK)), '
                               'bargap=.38)\n'
                               '    return fig\n'
                               '\n'
                               '\n'
                               'def gap_bars(dg, names):\n'
                               "    z = dg.sort_values('Écart')\n"
                               "    labels = [f'{k} · {names[k]}' for k in z.index]\n"
                               "    fig = go.Figure(go.Bar(x=z['Écart'], y=labels, orientation='h', "
                               "marker_color=['#B4532A' if v >= 40 else '#D9A27F' if v >= 15 else '#BFD6C6' "
                               "for v in z['Écart']],\n"
                               '                           text=[f\'{v:.0f} pts · réf. {r.split(" / ")[0] + '
                               '(" +" + str(len(r.split(" / ")) - 1) if " / " in r else "")}\' for v, r in '
                               "zip(z['Écart'], z['Pays de référence'])],\n"
                               "                           textposition='outside', cliponaxis=False, "
                               "hovertemplate='%{y}<br>Écart : %{x:.0f} pts<extra></extra>'))\n"
                               '    fig.update_layout(height=max(300, 44 * len(z) + 60), margin=dict(l=10, '
                               'r=150, t=15, b=10), xaxis=dict(range=[0, 135], visible=False),\n'
                               '                      yaxis=dict(tickfont=dict(size=12.5, color=INK)), '
                               'bargap=.35)\n'
                               '    return fig\n'
                               '\n'
                               '\n'
                               'def gap_matrix(d, names):\n'
                               "    rows = {f'{k} · {names[k]}': {c: d.loc[k, c] for c in FOREIGN} for k in "
                               'd.index}\n'
                               '    g = pd.DataFrame(rows).T\n'
                               "    delta = g.sub(d['Maroc'].set_axis(g.index), axis=0)\n"
                               "    delta['Meilleure pratique'] = delta[FOREIGN].max(axis=1)\n"
                               "    txt = delta.map(lambda v: '—' if pd.isna(v) else ('0' if abs(v) < .5 "
                               "else f'{v:+.0f}'))\n"
                               "    fig = heat(delta, '', lo=-100, hi=100, scale=GAP_SCALE, text=txt, "
                               'height=46 * len(delta) + 100, reverse_text_scale=True)\n'
                               "    fig.update_traces(colorscale=[[0, '#2E8B63'], [.35, '#CFE6D6'], [.5, "
                               "'#F7F4EA'], [.75, '#E6B79C'], [1, '#B4532A']])\n"
                               '    return fig\n'
                               '\n'
                               '\n'
                               'def criteria_gap_bars(cg, top=14):\n'
                               "    z = cg[cg['Écart'] > 0].sort_values('Écart', "
                               'ascending=False).head(top).iloc[::-1]\n'
                               "    lab = [f'{r.Criterion_ID} · {r.Criterion}' for r in z.itertuples()]\n"
                               "    fig = go.Figure(go.Bar(x=z['Écart'], y=lab, orientation='h', "
                               "marker_color=['#B4532A' if v >= 100 else '#D9A27F' for v in z['Écart']],\n"
                               "                           text=[f'{v:.0f} pts · {r}' + (' · convention "
                               "ND/NA' if n else '') for v, r, n in zip(z['Écart'], z['Pays de référence'], "
                               "z['Non évalué'])],\n"
                               "                           textposition='outside', cliponaxis=False, "
                               "hovertemplate='%{y}<br>%{x:.0f} pts<extra></extra>'))\n"
                               '    fig.update_layout(height=max(320, 30 * len(z) + 60), margin=dict(l=10, '
                               'r=190, t=10, b=10), xaxis=dict(range=[0, 160], visible=False),\n'
                               '                      yaxis=dict(tickfont=dict(size=11.5, color=INK)), '
                               'bargap=.3)\n'
                               '    return fig\n'
                               '\n'
                               '\n'
                               'def priority_matrix(sc):\n'
                               "    z = sc.sort_values('Rang')\n"
                               "    cols = {'G': 'Écart', 'I': 'Impact', 'T': 'Transposabilité', 'F': "
                               "'Faisabilité', 'E': 'Efficience', 'Score': 'Priorité'}\n"
                               '    df = z[list(cols)].rename(columns=cols)\n'
                               "    df.index = [f'{int(r)} · {t}' for r, t in zip(z.Rang, z.Title)]\n"
                               "    fig = heat(df, '', height=40 * len(df) + 90, margin_l=330, "
                               "fmt='{:.0f}')\n"
                               "    fig.add_shape(type='rect', xref='x', yref='paper', x0=4.5, x1=5.5, y0=0, "
                               "y1=1, line=dict(color=INK, width=1.6), layer='above')\n"
                               '    return fig\n'
                               '\n'
                               '\n'
                               'def quadrant(sc, f_cut=60, i_cut=70):\n'
                               "    z = sc.sort_values('Rang')\n"
                               '    fig = go.Figure()\n'
                               "    fig.add_shape(type='rect', x0=f_cut, x1=105, y0=i_cut, y1=100, "
                               "fillcolor='rgba(31,122,90,.10)', line_width=0, layer='below')\n"
                               "    fig.add_shape(type='rect', x0=25, x1=f_cut, y0=i_cut, y1=100, "
                               "fillcolor='rgba(180,83,42,.07)', line_width=0, layer='below')\n"
                               "    fig.add_shape(type='line', x0=f_cut, x1=f_cut, y0=40, y1=100, "
                               "line=dict(color='#8EB69B', dash='dot'))\n"
                               "    fig.add_shape(type='line', x0=25, x1=105, y0=i_cut, y1=i_cut, "
                               "line=dict(color='#8EB69B', dash='dot'))\n"
                               "    for x, y, t, al in [(103, 98.5, 'Gains rapides', 'right'), (27, 98.5, "
                               "'Réformes structurantes', 'left'), (103, 42, 'À planifier', 'right'), (27, "
                               "42, 'À différer', 'left')]:\n"
                               "        fig.add_annotation(x=x, y=y, text=f'<b>{t}</b>', showarrow=False, "
                               "xanchor=al, font=dict(size=12, color='#235347'))\n"
                               "    fig.add_trace(go.Scatter(x=z.F, y=z.I, mode='markers+text', "
                               "text=[i.replace('REC', '') for i in z.index], textposition='middle center',\n"
                               "                             textfont=dict(color='#FFFFFF', size=11, "
                               "family='Arial'),\n"
                               '                             marker=dict(size=24 + z.G / 100 * 26, '
                               "color=z.Score, colorscale=[[0, '#C98B6B'], [.5, '#59866B'], [1, '#0B2B26']], "
                               'cmin=35, cmax=85,\n'
                               "                                         line=dict(color='#FFFFFF', "
                               "width=1.5), colorbar=dict(title='Priorité', thickness=10, len=.6)),\n"
                               '                             customdata=np.stack([z.Title, z.G.round(0), '
                               'z.Score.round(0), z.Rang], axis=-1),\n'
                               '                             '
                               "hovertemplate='<b>%{customdata[0]}</b><br>Faisabilité %{x:.0f} · Impact "
                               '%{y:.0f}<br>Écart %{customdata[1]} · Priorité %{customdata[2]} · Rang '
                               "%{customdata[3]}<extra></extra>'))\n"
                               '    fig.update_layout(height=470, margin=dict(l=55, r=20, t=20, b=55), '
                               "xaxis=dict(title='Faisabilité institutionnelle et technique', range=[25, "
                               "105], gridcolor='#E5EFE8'),\n"
                               "                      yaxis=dict(title='Impact attendu', range=[40, 100], "
                               "gridcolor='#E5EFE8'), showlegend=False)\n"
                               '    return fig\n'
                               '\n'
                               '\n'
                               'def rank_matrix(ranks, sc):\n'
                               "    order = sc.sort_values('Rang').index\n"
                               '    df = ranks.loc[order]\n'
                               '    df.index = [f\'{i} · {sc.loc[i, "Title"]}\' for i in order]\n'
                               "    return heat(df, '', lo=1, hi=len(df), scale=[[0, '#1F7A5A'], [.5, "
                               "'#F6EDCF'], [1, '#F1D5C6']], fmt='{:.0f}', height=40 * len(df) + 100, "
                               'margin_l=330, reverse_text_scale=True)\n'
                               '\n'
                               '\n'
                               'def before_after(before, after, best, names, n):\n'
                               "    labels = [f'{k} · {names[k]}' for k in before.index]\n"
                               '    fig = go.Figure()\n'
                               "    fig.add_trace(go.Bar(y=labels, x=best, name='Meilleure pratique', "
                               "orientation='h', marker_color='#DDE9E0'))\n"
                               "    fig.add_trace(go.Bar(y=labels, x=after, name=f'Maroc après {n} "
                               "réforme(s)', orientation='h', marker_color='#59866B'))\n"
                               "    fig.add_trace(go.Bar(y=labels, x=before, name='Maroc aujourd’hui', "
                               "orientation='h', marker_color='#B4532A'))\n"
                               "    fig.update_layout(barmode='group', height=520, margin=dict(l=10, r=20, "
                               "t=10, b=10), xaxis=dict(range=[0, 105], title='Couverture (%)', "
                               "gridcolor='#E5EFE8'),\n"
                               "                      yaxis=dict(autorange='reversed', "
                               "tickfont=dict(size=12, color=INK)), legend=dict(orientation='h', y=-.12), "
                               'bargap=.25)\n'
                               '    return fig\n'
                               '\n'
                               '\n'
                               'def calendar(sc):\n'
                               "    start = {'Court': 0, 'Moyen': 12, 'Long': 24}\n"
                               '    z = sc.copy()\n'
                               "    z['h'] = z.Horizon.str.split().str[0]\n"
                               "    z = z.sort_values(['h', 'Rang'], key=lambda s: s.map(start) if s.name == "
                               "'h' else s)\n"
                               "    colors = {'Court': '#1F7A5A', 'Moyen': '#59866B', 'Long': '#9CC3A8'}\n"
                               '    fig = go.Figure()\n'
                               "    for h in ['Court', 'Moyen', 'Long']:\n"
                               '        y = z[z.h == h]\n'
                               '        fig.add_trace(go.Bar(y=[f\'{i.replace("REC", "R")} · {t}\' for i, t '
                               'in zip(y.index, y.Title)], x=[12] * len(y), base=[start[h]] * len(y), '
                               "orientation='h',\n"
                               "                             name={'Court': 'Court terme', 'Moyen': 'Moyen "
                               "terme', 'Long': 'Long terme'}[h], marker_color=colors[h],\n"
                               "                             hovertemplate='%{y}<extra></extra>'))\n"
                               '    fig.update_layout(height=40 * len(z) + 90, margin=dict(l=10, r=20, t=10, '
                               "b=40), barmode='overlay', bargap=.3,\n"
                               '                      xaxis=dict(range=[0, 36], tickvals=[0, 6, 12, 18, 24, '
                               "30, 36], title='Mois après lancement du programme', gridcolor='#E5EFE8'),\n"
                               "                      yaxis=dict(autorange='reversed', "
                               "tickfont=dict(size=11.5, color=INK)), legend=dict(orientation='h', y=-.2))\n"
                               '    return fig\n'
                               '\n'
                               '\n'
                               'def current_weights():\n'
                               '    from src.benchmark_engine import BASE_WEIGHTS\n'
                               '    return '
                               "st.session_state.get('active_benchmark_weights',BASE_WEIGHTS).copy()\n"
                               '\n'
                               '\n'
                               'def risk_matrix():\n'
                               '    from src.risk_analysis import risks\n'
                               "    r=risks('exploratory'); r['label']=r.Risk_ID+' · '+r.Risk+' / "
                               "'+r.Activity\n"
                               '    '
                               "m=r.pivot(index='label',columns='Country',values='Coverage').reindex(columns=COUNTRIES)\n"
                               '    lab=m.map(_status); z=lab.map(STATUS_Z.get)\n'
                               '    scale=[]; edges=[0,.125,.375,.625,.875,1]\n'
                               '    for i,c in '
                               'enumerate(STATUS_COLORS):scale.extend([[edges[i],c],[edges[i+1],c]])\n'
                               '    '
                               'fig=heat(z,lo=-1,hi=1,scale=scale,text=lab,margin_l=230,reverse_text_scale=False)\n'
                               '    return fig\n'
                               '\n'
                               '\n'
                               'def pareto_chart(p,names):\n'
                               '    from plotly.subplots import make_subplots\n'
                               "    fig=make_subplots(specs=[[{'secondary_y':True}]])\n"
                               '    labels=[names[k] for k in p.index]\n'
                               "    fig.add_bar(x=labels,y=p['Contribution "
                               "(%)'],name='Contribution',marker_color='#235347',secondary_y=False)\n"
                               "    fig.add_scatter(x=labels,y=p['Cumul "
                               "(%)'],name='Cumul',mode='lines+markers',line=dict(color='#B4532A'),secondary_y=True)\n"
                               '    '
                               "fig.add_hline(y=80,line_dash='dot',line_color='#B4532A',secondary_y=True)\n"
                               "    fig.update_yaxes(title_text='Contribution "
                               "(%)',secondary_y=False);fig.update_yaxes(title_text='Cumul "
                               "(%)',range=[0,105],secondary_y=True)\n"
                               '    '
                               "fig.update_layout(height=430,legend=dict(orientation='h'),margin=dict(t=35,b=90));return "
                               'fig\n',
 'views/p1_synthese.py': 'import streamlit as st\n'
                         'from components.benchmark_ui import data, chart, header, section, pill, '
                         'maturity_bars, radar\n'
                         'from src.benchmark_engine import level, COUNTRIES, rescore, common_matrix\n'
                         'from components.benchmark_ui import current_weights\n'
                         '\n'
                         'D = data()\n'
                         "d, imr, dg, names, sc = D['d'], D['imr'], D['dg'], D['names'], D['scored']\n"
                         'sc=rescore(sc,current_weights())\n'
                         "header('Benchmark international Fintech & DeFi', 'Maroc · France (UE) · Nigéria · "
                         'Égypte — maturité réglementaire, écarts à la meilleure pratique et réformes à '
                         "engager.')\n"
                         '\n'
                         "section('01', 'Positionnement du Maroc')\n"
                         "left, right = st.columns([1, 1.1], gap='large')\n"
                         'with left:\n'
                         '    with st.container(border=True):\n'
                         "        st.markdown('**Indice de maturité réglementaire** (0–100)')\n"
                         '        chart(maturity_bars(imr))\n'
                         "        st.caption('Couverture documentaire pondérée sur les critères communs aux "
                         "quatre pays. Classement exploratoire, non mesure de l’efficacité.')\n"
                         'with right:\n'
                         '    with st.container(border=True):\n'
                         "        st.markdown('**Profil réglementaire par dimension**')\n"
                         '        chart(radar(d, names))\n'
                         '\n'
                         "section('02', 'Messages clés')\n"
                         'rank = int(imr.rank(ascending=False)[COUNTRIES[0]])\n'
                         "best = imr.drop('Maroc').idxmax()\n"
                         "worst = dg.sort_values('Écart', ascending=False).head(3)\n"
                         "close = dg[dg['Écart'] <= 15]\n"
                         "top3 = sc.sort_values('Rang').head(3)\n"
                         "c1, c2, c3 = st.columns(3, gap='medium')\n"
                         'with c1, st.container(border=True, height=250):\n'
                         "    st.markdown('##### Position d’ensemble')\n"
                         "    st.write(f'Le Maroc se place **{rank}ᵉ sur 4** avec un indice de "
                         '**{imr["Maroc"]:.0f}/100** (niveau {level(imr["Maroc"]).lower()}), \'\n'
                         "             f'contre **{imr[best]:.0f}** pour {best}, première du classement.')\n"
                         'with c2, st.container(border=True, height=250):\n'
                         "    st.markdown('##### Retards les plus marqués')\n"
                         '    for k, r in worst.iterrows():\n'
                         '        st.markdown(f\'- **{names[k]}** : {r["Écart"]:.0f} pts de retard '
                         '(référence : {r["Pays de référence"].split(" / ")[0]})\')\n'
                         '    if len(close):\n'
                         "        st.caption('À niveau ou proche (≤ 15 pts) : ' + ', '.join(names[k] for k "
                         "in close.index) + '.')\n"
                         'with c3, st.container(border=True, height=250):\n'
                         "    st.markdown('##### Réformes prioritaires')\n"
                         '    for rid, r in top3.iterrows():\n'
                         "        st.markdown(f'**{int(r.Rang)}.** {r.Title}')\n"
                         "    st.caption('Classement détaillé et robustesse dans « Recommandations ».')\n"
                         '\n'
                         "section('03', 'Cinq réformes à engager en priorité')\n"
                         "st.caption('Score de priorité sur 100, combinant écart constaté, impact, "
                         "transposabilité, faisabilité et efficience.')\n"
                         "for rid, r in sc.sort_values('Rang').head(5).iterrows():\n"
                         '    with st.container(border=True):\n'
                         '        a, b, c, e = st.columns([.35, 3.3, 2.2, 1.6], '
                         "vertical_alignment='center')\n"
                         "        a.markdown(f'### {int(r.Rang)}')\n"
                         "        b.markdown(f'**{r.Title}**  \\n{r.Action}')\n"
                         "        c.markdown(pill('Réf. ' + r.Reference_Country, '#DAF1DE') + "
                         "pill(r.Horizon.split(' (')[0], '#F3EBD0') + '<br><span "
                         'style="font-size:.8rem;color:#4b6a5c">\' + r.Authority + \'</span>\', '
                         'unsafe_allow_html=True)\n'
                         "        e.progress(int(round(r.Score)), text=f'Priorité {r.Score:.0f}/100')\n",
 'views/p2_maturite.py': 'import streamlit as st\n'
                         'from components.benchmark_ui import data, chart, header, section, maturity_matrix, '
                         'criteria_heatmap, legend_status\n'
                         'from src.benchmark_engine import DIM_WEIGHTS, common_matrix\n'
                         '\n'
                         'D = data()\n'
                         "d, imr, names, cm = D['d'], D['imr'], D['names'], D['cm']\n"
                         "header('Maturité réglementaire', 'Mesure comparée du degré de couverture du cadre "
                         "juridique, par dimension et par critère.')\n"
                         '\n'
                         "section('01', 'Matrice de maturité par dimension', 'Couverture du cadre "
                         'réglementaire sur les critères communs (0–100). La dernière ligne agrège les huit '
                         "dimensions.')\n"
                         'with st.container(border=True):\n'
                         '    chart(maturity_matrix(d, imr, names))\n'
                         "    st.caption('Niveaux : embryonnaire (< 20) · partiel (20–44) · intermédiaire "
                         "(45–69) · avancé (70–89) · complet (≥ 90). '\n"
                         "               'La couverture mesure l’existence d’un dispositif, pas son "
                         "efficacité.')\n"
                         "with st.expander('Poids des dimensions dans l’indice de maturité'):\n"
                         "    st.write(' · '.join(f'{names[k]} {w} %' for k, w in DIM_WEIGHTS.items()))\n"
                         "    st.caption('Choix méthodologique de l’auteur : cryptoactifs et statut "
                         'juridique pèsent davantage ; les critères non applicables ou non vérifiés sont '
                         "exclus du calcul.')\n"
                         '\n'
                         "section('02', 'Matrice détaillée par critère', 'Situation de chaque pays sur les "
                         "40 critères du benchmark.')\n"
                         "options = ['Toutes les dimensions'] + [f'{k} · {names[k]}' for k in d.index]\n"
                         "choice = st.selectbox('Dimension affichée', options, key='mat_dim')\n"
                         "dims = None if choice == options[0] else [choice.split(' · ')[0]]\n"
                         'with st.container(border=True):\n'
                         '    legend_status()\n'
                         '    chart(criteria_heatmap(cm, dims))\n'
                         '\n'
                         "section('03','Périmètre et fiabilité des comparaisons')\n"
                         "a=D['a']; common=common_matrix(a); n=len(common)\n"
                         "st.caption(f'{n}/{len(cm)} critères comparables simultanément ; ND et NA exclus de "
                         'la couverture mesurée. La convention de 50 points est réservée aux écarts '
                         "décisionnels par critère.')\n"
                         'from components.benchmark_ui import heat\n'
                         'import pandas as pd\n'
                         "q=pd.DataFrame({'Évalués':cm.apply(lambda "
                         "s:pd.to_numeric(s,errors='coerce').notna().sum()),'ND':cm.eq('ND').sum(),'NA':cm.eq('NA').sum()})\n"
                         "chart(heat(q.T,lo=0,hi=len(cm),fmt='{:.0f}',height=245))\n"
                         'st.caption(f"Évaluations humaines validées : {(a.Review_Status==\'Validé '
                         'humain\').sum()} sur {len(a)}. Les autres observations restent exploratoires.")\n',
 'views/p3_ecarts.py': 'import pandas as pd\n'
                       'import streamlit as st\n'
                       'from components.benchmark_ui import (data, chart, header, section, pill, gap_matrix, '
                       'gap_bars, criteria_gap_bars, heat, rank_matrix)\n'
                       'from src.benchmark_engine import COUNTRIES, FOREIGN, LEGAL_PROXIMITY, pareto, '
                       'reference_note\n'
                       'from components.benchmark_ui import risk_matrix, pareto_chart, legend_status\n'
                       '\n'
                       'D = data()\n'
                       "d, dg, cg, names, sc = D['d'], D['dg'], D['cg'], D['names'], D['scored']\n"
                       "header('Écarts et meilleures pratiques', 'Où le Maroc est en retard, et quelles "
                       "pratiques étrangères peuvent être mobilisées.')\n"
                       "tab1, tab2 = st.tabs(['Écarts du Maroc', 'Meilleures pratiques et "
                       "transposabilité'])\n"
                       '\n'
                       'with tab1:\n'
                       "    section('01', 'Matrice des écarts', 'Écart de chaque pays au Maroc, en points de "
                       "couverture. Terracotta : le Maroc est en retard ; vert : le Maroc est en avance.')\n"
                       '    with st.container(border=True):\n'
                       '        chart(gap_matrix(d, names))\n'
                       "    c1, c2 = st.columns([1, 1.15], gap='large')\n"
                       '    with c1:\n'
                       "        section('02', 'Écart à la meilleure pratique')\n"
                       '        with st.container(border=True):\n'
                       '            chart(gap_bars(dg, names))\n'
                       '    with c2:\n'
                       "        section('03', 'Critères les plus en retard')\n"
                       '        with st.container(border=True):\n'
                       '            chart(criteria_gap_bars(cg))\n'
                       "    st.info('Les critères non applicables au Maroc (restriction sur les prestataires "
                       "d’actifs virtuels) sont exclus du calcul de la dimension LCB-FT ; '\n"
                       "            'l’absence d’écart sur cette dimension ne signifie pas absence de besoin "
                       "de réforme.', icon=':material/info:')\n"
                       '\n'
                       "    st.caption('Convention conservée : ND et NA marocains reçoivent 50 points si une "
                       "référence étrangère chiffrée existe. Ce ne sont pas des écarts observés.')\n"
                       "    section('04','Concentration des écarts — Pareto')\n"
                       '    p=pareto(d)\n'
                       '    with st.container(border=True):\n'
                       '        chart(pareto_chart(p,names))\n'
                       "        st.caption('Écarts mesurés sur le périmètre commun, pondérés par dimension ; "
                       "convention ND/NA exclue.')\n"
                       "    section('05','Couverture réglementaire des risques')\n"
                       '    with st.container(border=True):\n'
                       '        legend_status(); chart(risk_matrix())\n'
                       "        st.caption('Couverture des contrôles réglementaires du corpus ; ni "
                       "probabilité de perte ni mesure du risque résiduel réel.')\n"
                       '\n'
                       'with tab2:\n'
                       "    section('01', 'Matrice des pays de référence', '★ : pays disposant de la "
                       "meilleure couverture sur la dimension.')\n"
                       '    z = d.copy()\n'
                       '    best = z[FOREIGN].max(axis=1)\n'
                       '    txt = z.copy().astype(object)\n'
                       '    for k in z.index:\n'
                       '        for c in COUNTRIES:\n'
                       '            v = z.loc[k, c]\n'
                       "            mark = ' ★' if c in FOREIGN and pd.notna(v) and abs(v - best[k]) < 1e-9 "
                       "else ''\n"
                       "            txt.loc[k, c] = ('—' if pd.isna(v) else f'{v:.0f}') + mark\n"
                       "    z.index = [f'{k} · {names[k]}' for k in z.index]\n"
                       '    txt.index = z.index\n'
                       '    with st.container(border=True):\n'
                       "        chart(heat(z[COUNTRIES], '', text=txt[COUNTRIES], height=46 * len(z) + "
                       '100))\n'
                       '\n'
                       "    section('02', 'Transposabilité des pratiques au Maroc', 'Aptitude de chaque "
                       'pratique étrangère à être adaptée au contexte juridique et institutionnel '
                       "marocain.')\n"
                       "    rec = sc.sort_values('Rang').copy()\n"
                       "    tm = pd.DataFrame({'Proximité juridique': "
                       "rec.Reference_Country.map(LEGAL_PROXIMITY), 'Adéquation institutionnelle': "
                       'rec.Institutional_Fit,\n'
                       "                       'Proportionnalité': rec.Proportionality, 'Transposabilité': "
                       "rec['T']})\n"
                       "    tm.index = [f'{r.Reference_Country} · {r.Title}' for r in rec.itertuples()]\n"
                       '    with st.container(border=True):\n'
                       "        chart(heat(tm, '', height=40 * len(tm) + 90, margin_l=360))\n"
                       "        st.caption('Notes de 0 à 100 proposées par l’auteur du benchmark à partir "
                       "d’une grille commune ; modifiables dans le fichier de notation.')\n"
                       '\n'
                       "    section('03', 'Fiche d’une pratique de référence')\n"
                       "    pick = st.selectbox('Pratique', rec.index.tolist(), format_func=lambda i: "
                       'f\'{rec.loc[i, "Reference_Country"]} — {rec.loc[i, "Title"]}\', '
                       "key='pratique_pick')\n"
                       '    r = rec.loc[pick]\n'
                       '    with st.container(border=True):\n'
                       "        st.markdown(pill('Pays de référence : ' + r.Reference_Country) + "
                       'pill(names[r.Dimension_ID]), unsafe_allow_html=True)\n'
                       "        st.markdown(f'**Pratique observée** — {r.Practice}')\n"
                       "        st.markdown(f'**Adaptation proposée pour le Maroc** — {r.Action}')\n"
                       "        st.markdown(f'**Condition de réussite** — {r.Condition}')\n"
                       "        st.caption(reference_note(D['a'],r))\n",
 'views/p4_recommandations.py': 'import pandas as pd\n'
                                'import streamlit as st\n'
                                'from components.benchmark_ui import data, chart, header, section, pill, '
                                'priority_matrix, quadrant, rank_matrix\n'
                                'from src.benchmark_engine import rescore, sensitivity, BASE_WEIGHTS, '
                                'CRITERIA, contribution, uncertainty, KPI, reference_note\n'
                                'from components.benchmark_ui import heat, current_weights\n'
                                '\n'
                                'D = data()\n'
                                "names, base = D['names'], D['scored']\n"
                                "header('Recommandations pour le Maroc', 'Hiérarchisation des réformes "
                                "inspirées des meilleures pratiques internationales.')\n"
                                '\n'
                                "section('01', 'Ajuster les priorités', 'Le classement se recalcule "
                                "instantanément selon l’importance accordée à chaque critère.')\n"
                                "if st.session_state.pop('reset_weights', False):\n"
                                '    for k in CRITERIA:\n'
                                "        st.session_state['w_' + k] = BASE_WEIGHTS[k]\n"
                                'with st.container(border=True):\n'
                                '    cols = st.columns(5)\n'
                                '    weights = {}\n'
                                '    for col, (k, label) in zip(cols, CRITERIA.items()):\n'
                                '        weights[k] = col.slider(label, 0, 100, current_weights()[k], 5, '
                                "key='w_' + k)\n"
                                '    if sum(weights.values()) == 0:\n'
                                "        st.warning('Au moins un critère doit avoir un poids positif.')\n"
                                '        st.stop()\n'
                                "    if st.button('Rétablir la pondération de référence', key='btn_reset'):\n"
                                "        st.session_state['reset_weights'] = True\n"
                                '        st.rerun()\n'
                                'st.session_state.active_benchmark_weights = weights.copy()\n'
                                'sc = rescore(base, weights)\n'
                                '\n'
                                "section('02', 'Matrice de priorisation', 'Chaque réforme est notée de 0 à "
                                "100 sur cinq critères ; la colonne Priorité détermine le rang.')\n"
                                'with st.container(border=True):\n'
                                '    chart(priority_matrix(sc))\n'
                                "    st.caption('Écart : retard constaté du Maroc · Impact : bénéfice "
                                'économique et financier attendu · Transposabilité : adaptation au cadre '
                                "marocain · '\n"
                                "               'Faisabilité : capacités institutionnelles et techniques · "
                                "Efficience : rapport bénéfice/coût attendu.')\n"
                                '\n'
                                "section('03', 'Matrice impact – faisabilité', 'Taille des bulles : "
                                "importance de l’écart ; couleur : priorité globale.')\n"
                                'with st.container(border=True):\n'
                                '    chart(quadrant(sc))\n'
                                '\n'
                                "section('04', 'Robustesse du classement', 'Les réformes en tête "
                                "restent-elles en tête lorsque les pondérations changent ?')\n"
                                'ranks, stats = sensitivity(base)\n'
                                "ranks['Choix actuel']=sc.Rang.reindex(ranks.index)\n"
                                "l, r = st.columns([1.7, 1], gap='large')\n"
                                'with l, st.container(border=True):\n'
                                "    st.markdown('**Rang selon six scénarios et le choix actuel**')\n"
                                '    chart(rank_matrix(ranks, sc))\n'
                                'with r, st.container(border=True):\n'
                                "    st.markdown('**Fréquence dans le top 5** (2 000 pondérations simulées, "
                                "en %)')\n"
                                "    s = stats.loc[sc.index, 'Part du top 5 (%)']\n"
                                '    df = pd.DataFrame({\'Réforme\': [f\'{i} · {sc.loc[i, "Title"]}\' for i '
                                "in s.index], 'Top 5 (%)': s.values})\n"
                                "    st.dataframe(df, hide_index=True, width='stretch', height=40 * len(df) "
                                '+ 38,\n'
                                "                 column_config={'Top 5 (%)': "
                                "st.column_config.ProgressColumn('Top 5 (%)', min_value=0, max_value=100, "
                                "format='%d %%')})\n"
                                "robust = stats[stats['Part du top 5 (%)'] >= 90].index.tolist()\n"
                                'if robust:\n'
                                "    st.success('Réformes dans le top 5 pour au moins 90 % des pondérations "
                                'simulées : \' + \' ; \'.join(f\'**{base.loc[i, "Title"]}**\' for i in '
                                "sc.index if i in robust) + '.', icon=':material/verified:')\n"
                                '\n'
                                "section('05','Contribution au rattrapage mesuré')\n"
                                "c=contribution(D['a'],sc); labels=c.copy(); "
                                "labels['Total']=labels.sum(axis=1); labels.index=[f'{i} · "
                                '{sc.loc[i,"Title"]}\' for i in labels.index]\n'
                                'with st.container(border=True):\n'
                                '    '
                                "chart(heat(labels,lo=0,hi=max(1,labels.max().max()),fmt='{:.2f}',margin_l=330))\n"
                                "    st.caption('Gain maximal individuel en points d’indice pondéré, à 100 % "
                                'de réalisation. Les gains individuels ne sont pas additifs en cas de '
                                "chevauchement. ND/NA exclus.')\n"
                                "section('06','Sensibilité aux notes proposées')\n"
                                "delta=st.slider('Variation des notes qualitatives (± "
                                "points)',0,30,10,5,key='note_delta')\n"
                                'u=uncertainty(sc,weights,delta=delta)\n'
                                'u.index=[f\'{i} · {sc.loc[i,"Title"]}\' for i in u.index]\n'
                                "chart(heat(u[['Top 5 (%)']],lo=0,hi=100,margin_l=330))\n"
                                "st.caption('2 000 scénarios uniformes autour des notes proposées ; "
                                'fréquence simulée, pas probabilité de succès. La proximité juridique et les '
                                "autres notes restent des hypothèses à valider.')\n"
                                "section('07', 'Fiches de recommandation')\n"
                                "pick = st.selectbox('Recommandation', sc.index.tolist(), format_func=lambda "
                                'i: f\'{int(sc.loc[i, "Rang"])}. {sc.loc[i, "Title"]}\', '
                                "key='fiche_pick')\n"
                                'x = sc.loc[pick]\n'
                                'with st.container(border=True):\n'
                                "    st.markdown(f'### {x.Title}')\n"
                                "    st.markdown(pill('Dimension : ' + names[x.Dimension_ID]) + "
                                "pill('Référence : ' + x.Reference_Country) + pill(x.Horizon, '#F3EBD0') + "
                                "pill(f'Priorité {x.Score:.0f}/100', '#0B2B26', '#FFFFFF'), "
                                'unsafe_allow_html=True)\n'
                                "    a, b = st.columns(2, gap='large')\n"
                                "    a.markdown(f'**Pratique internationale**  \\n{x.Practice}')\n"
                                "    b.markdown(f'**Mesure proposée pour le Maroc**  \\n{x.Action}')\n"
                                "    a.markdown(f'**Autorités concernées**  \\n{x.Authority}')\n"
                                "    b.markdown(f'**Bénéfice attendu**  \\n{x.Benefit}')\n"
                                "    st.markdown(f'**Condition de réussite**  \\n{x.Condition}')\n"
                                "    st.markdown('**Indicateur de suivi proposé** — '+KPI[pick])\n"
                                "    st.caption(reference_note(D['a'],x))\n"
                                "    st.caption('Recommandation conditionnelle, à valider juridiquement "
                                "avant toute mise en œuvre.')\n",
 'views/p5_feuille_route.py': 'import io\n'
                              'import pandas as pd\n'
                              'import streamlit as st\n'
                              'from components.benchmark_ui import data, chart, header, section, pill, '
                              'before_after, calendar\n'
                              'from src.benchmark_engine import projection, maturity_index, sensitivity, '
                              'HORIZONS, FOREIGN, rescore, DIM_WEIGHTS, DEPENDENCIES, SCENARIO_PORTFOLIOS, '
                              'selected_with_prerequisites, KPI, contribution, uncertainty\n'
                              'from components.benchmark_ui import current_weights, heat\n'
                              'import plotly.graph_objects as go\n'
                              '\n'
                              'D = data()\n'
                              "a, d, names, sc, cg, dg, imr = D['a'], D['d'], D['names'], D['scored'], "
                              "D['cg'], D['dg'], D['imr']\n"
                              'sc=rescore(sc,current_weights())\n'
                              "header('Feuille de route et rapport', 'Calendrier des réformes, trajectoire "
                              "de maturité attendue et export du benchmarking.')\n"
                              '\n'
                              "section('01','Dépendances et calendrier de mise en œuvre','Séquençage "
                              "proposé, à valider par les autorités. Les horizons sont indicatifs.')\n"
                              'dep=pd.DataFrame(0,index=sc.index,columns=sc.index)\n'
                              'for rid,prereqs in DEPENDENCIES.items():\n'
                              '    for p in prereqs: dep.loc[rid,p]=1\n'
                              'with st.container(border=True):\n'
                              "    st.markdown('**Matrice des prérequis**')\n"
                              "    chart(heat(dep,lo=0,hi=1,fmt='{:.0f}',margin_l=75,height=430))\n"
                              "    st.caption('1 : la réforme en ligne dépend de la réforme en colonne. 0 : "
                              "aucun prérequis proposé dans ce modèle.')\n"
                              '# Move dependent reforms to a later horizon where needed, without claiming '
                              'exact dates.\n'
                              'sc=sc.copy()\n'
                              'for rid in sc.index:\n'
                              '    prereqs=selected_with_prerequisites([rid])-{rid}\n'
                              '    if prereqs:\n'
                              "        latest=max(HORIZONS.index(sc.loc[p,'Horizon']) for p in prereqs)\n"
                              '        '
                              "sc.loc[rid,'Horizon']=HORIZONS[max(HORIZONS.index(sc.loc[rid,'Horizon']),min(2,latest+1))]\n"
                              '\n'
                              'with st.container(border=True):\n'
                              '    chart(calendar(sc))\n'
                              "cols = st.columns(3, gap='medium')\n"
                              'for col, h in zip(cols, HORIZONS):\n'
                              '    with col, st.container(border=True, height=430):\n'
                              "        st.markdown(f'##### {h}')\n"
                              "        part = sc[sc.Horizon == h].sort_values('Rang')\n"
                              '        if part.empty:\n'
                              "            st.caption('Aucune réforme sur cet horizon.')\n"
                              '        for rid, r in part.iterrows():\n'
                              "            st.markdown(f'**{r.Title}**  \\n<span "
                              'style="font-size:.82rem;color:#4b6a5c">{r.Authority} · priorité '
                              "{r.Score:.0f}</span>', unsafe_allow_html=True)\n"
                              '\n'
                              "section('02','Scénarios stratégiques et trajectoire de maturité')\n"
                              "realization=st.slider('Part des écarts ciblés supposée comblée "
                              "(%)',0,100,50,5,key='realization')/100\n"
                              'best=d[FOREIGN].max(axis=1)\n'
                              'weights=pd.Series(DIM_WEIGHTS,dtype=float)\n'
                              'def gap_index(s):\n'
                              '    v=(best-s).clip(lower=0).dropna();return '
                              'float((v*weights[v.index]).sum()/weights[v.index].sum())\n'
                              'rows=[]\n'
                              'for label,ids in SCENARIO_PORTFOLIOS.items():\n'
                              '    ids=selected_with_prerequisites(ids)\n'
                              '    b,af,_=projection(a,sc,selected=ids,realization=realization)\n'
                              "    base=maturity_index(pd.DataFrame({'Maroc':b}))['Maroc']; "
                              "end=maturity_index(pd.DataFrame({'Maroc':af}))['Maroc']\n"
                              '    gb,ga=gap_index(b),gap_index(af)\n'
                              "    rows.append({'Scénario':label,'Réformes':len(ids),'Couverture "
                              "simulée':end,'Gain (pts)':end-base,'Écart résiduel':ga,'Réduction "
                              "(%)':100*(gb-ga)/gb if gb else 0})\n"
                              "scenarios=pd.DataFrame(rows).set_index('Scénario')\n"
                              'with st.container(border=True):\n'
                              "    st.markdown('**Comparaison des trois portefeuilles**')\n"
                              "    fig=go.Figure(go.Bar(x=scenarios.index,y=scenarios['Couverture "
                              "simulée'],marker_color=['#9CC3A8','#59866B','#235347'],text=scenarios['Couverture "
                              "simulée'].round(1),textposition='outside'))\n"
                              "    fig.add_hline(y=imr['Maroc'],line_dash='dot',annotation_text='Couverture "
                              "actuelle');fig.update_layout(height=330,yaxis=dict(range=[0,110],title='Indice "
                              "/ 100'),margin=dict(t=25,b=20));chart(fig)\n"
                              "    st.dataframe(scenarios.round(2),width='stretch')\n"
                              "    st.caption('Scénarios hypothétiques ; les gains ne représentent ni une "
                              "rentabilité ni une prévision économique.')\n"
                              "mode=st.radio('Mode de sélection',['Top des priorités','Sélection "
                              "individuelle'],horizontal=True)\n"
                              "if mode=='Top des priorités':\n"
                              "    n=st.slider('Nombre de réformes "
                              "souhaitées',0,len(sc),5,key='n_reformes'); chosen=sc.head(n).index.tolist()\n"
                              'else:\n'
                              "    chosen=st.multiselect('Réformes "
                              "souhaitées',sc.index.tolist(),default=sc.head(5).index.tolist(),format_func=lambda "
                              "i:sc.loc[i,'Title'])\n"
                              'selected=selected_with_prerequisites(chosen); added=selected-set(chosen)\n'
                              "if added:st.caption('Prérequis ajoutés : '+ ' ; '.join(sc.loc[i,'Title'] for "
                              'i in sorted(added)))\n'
                              'before,after,top=projection(a,sc,selected=selected,realization=realization); '
                              'n=len(top)\n'
                              "m_before=maturity_index(pd.DataFrame({'Maroc':before}))['Maroc'];m_after=maturity_index(pd.DataFrame({'Maroc':after}))['Maroc']\n"
                              'gap_b,gap_a=gap_index(before),gap_index(after);red=100*(gap_b-gap_a)/gap_b if '
                              'gap_b else 0\n'
                              "l,r=st.columns([1.5,1],gap='large')\n"
                              'with l, '
                              'st.container(border=True):chart(before_after(before,after,best,names,n))\n'
                              'with r, st.container(border=True):\n'
                              "    st.markdown('##### Lecture')\n"
                              "    st.markdown(f'- Indice de couverture : **{m_before:.1f} → {m_after:.1f}** "
                              "sur 100')\n"
                              "    st.markdown(f'- Écart pondéré à la meilleure couverture par dimension : "
                              "**{gap_b:.1f} → {gap_a:.1f} pts** (réduction de **{red:.1f} %**)')\n"
                              "    st.caption('La projection applique une hypothèse explicite de réalisation "
                              'aux critères communs. Chaque critère ciblé est compté une seule fois ; ND/NA '
                              'exclus. Le gain peut dépasser la moyenne du meilleur pays par dimension si '
                              "plusieurs références sont combinées.')\n"
                              "section('03', 'Points de vigilance complémentaires', 'Écarts mesurés ou "
                              "conventionnels non ciblés par le portefeuille sélectionné.')\n"
                              "covered = {c for s in top.Criteria_Covered for c in s.split(';')}\n"
                              "rest = cg[(cg['Écart'] > 0) & (~cg.Criterion_ID.isin(covered))]\n"
                              'if rest.empty:\n'
                              "    st.caption('Tous les écarts identifiés sont ciblés ; leur réduction "
                              "dépend de la réalisation effective et des critères comparables.')\n"
                              'else:\n'
                              '    with st.container(border=True):\n'
                              '        for _, r_ in rest.iterrows():\n'
                              '            st.markdown(f\'- **{r_["Criterion"]}** '
                              '({names[r_["Criterion_ID"][:2]]}) — meilleure pratique : {r_["Pays de '
                              'référence"]}\')\n'
                              '\n'
                              'from src.risk_analysis import risks\n'
                              "risk=risks('exploratory'); rm=risk[risk.Country=='Maroc'].copy(); "
                              "mapping=D['a'] # mapping risk → criterion is documentary, not a forecast of "
                              'risk reduction\n'
                              'from src.comparative_analysis import load\n'
                              "rm=rm.merge(load('regulatory_risks')[['Risk_ID','Criterion_ID']],on='Risk_ID',how='left')\n"
                              "rm['Ciblé par le "
                              "scénario']=rm.Criterion_ID.isin(covered).map({True:'Oui',False:'Non'})\n"
                              "rm['Couverture "
                              "actuelle']=rm.Coverage.map({'0':'Absente','0.5':'Partielle','1':'Complète','ND':'Non "
                              "évaluée','NA':'Non applicable'}).fillna(rm.Coverage.astype(str))\n"
                              'with st.container(border=True):\n'
                              "    st.markdown('**Risques : couverture actuelle et ciblage du scénario**')\n"
                              "    st.dataframe(rm[['Risk','Activity','Couverture actuelle','Ciblé par le "
                              "scénario']],hide_index=True,width='stretch')\n"
                              "    st.caption('Un risque ciblé ne signifie pas un risque réduit : aucun "
                              "niveau futur de risque n’est estimé sans données opérationnelles.')\n"
                              "section('04', 'Exporter le benchmarking')\n"
                              '_, stats = sensitivity(sc)\n'
                              "sc['Indicateur de suivi']=sc.index.map(KPI)\n"
                              "roadmap = sc.sort_values(['Horizon', 'Rang'])[['Title', 'Horizon', "
                              "'Authority', 'Action', 'Condition','Indicateur de suivi']]\n"
                              'mat = d.rename(index=names)[list(d.columns)].round(1)\n'
                              "mat.loc['Indice de maturité'] = imr.round(1)\n"
                              'out = io.BytesIO()\n'
                              "with pd.ExcelWriter(out, engine='openpyxl') as xw:\n"
                              "    scenarios.round(2).to_excel(xw,sheet_name='Scénarios')\n"
                              "    dep.to_excel(xw,sheet_name='Dépendances')\n"
                              "    contribution(a,sc).round(3).to_excel(xw,sheet_name='Contribution')\n"
                              "    cg.to_excel(xw,sheet_name='Écarts par critère',index=False)\n"
                              '    '
                              "pd.DataFrame({'Avant':before,'Après':after,'Référence':best}).to_excel(xw,sheet_name='Simulation')\n"
                              '    '
                              "pd.DataFrame({'Poids':current_weights()}).to_excel(xw,sheet_name='Pondérations')\n"
                              "    pd.DataFrame({'Paramètre':['Réalisation (%)','Réformes "
                              "choisies','Prérequis ajoutés','Convention ND NA'], 'Valeur':[realization*100, "
                              "'; '.join(sorted(selected)), '; '.join(sorted(added)), '50 points "
                              'décisionnels si référence chiffrée ; hors couverture '
                              "mesurée']}).to_excel(xw,sheet_name='Hypothèses',index=False)\n"
                              "    mat.to_excel(xw, sheet_name='Maturité')\n"
                              "    dg.rename(index=names).round(1).to_excel(xw, sheet_name='Écarts')\n"
                              "    sc[['Title', 'Reference_Country', 'G', 'I', 'T', 'F', 'E', 'Score', "
                              "'Rang', 'Horizon']].round(1).rename(columns={\n"
                              "        'Title': 'Recommandation', 'Reference_Country': 'Pays de référence', "
                              "'G': 'Écart', 'I': 'Impact', 'T': 'Transposabilité', 'F': 'Faisabilité', 'E': "
                              "'Efficience', 'Score': 'Priorité'}).to_excel(xw, sheet_name='Priorisation')\n"
                              "    stats.round(0).join(sc.Title).to_excel(xw, sheet_name='Robustesse')\n"
                              "    roadmap.rename(columns={'Title': 'Recommandation', 'Authority': "
                              "'Autorités', 'Action': 'Mesure proposée'}).to_excel(xw, sheet_name='Feuille "
                              "de route')\n"
                              'c1, c2 = st.columns(2)\n'
                              "c1.download_button('Télécharger le benchmarking (Excel)', out.getvalue(), "
                              "'benchmark_fintech_defi.xlsx',\n"
                              '                   '
                              "'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', "
                              "key='dl_xlsx', type='primary')\n"
                              "c2.download_button('Télécharger les recommandations (CSV)', "
                              "sc.drop(columns=['Criteria_Covered']).to_csv().encode('utf-8-sig'), "
                              "'recommandations.csv', 'text/csv', key='dl_csv')\n",
 'tests/test_benchmark_engine.py': 'import numpy as np\n'
                                   'import pandas as pd\n'
                                   'from src.comparative_analysis import assessments, load\n'
                                   'from src.benchmark_engine import (dimension_scores, maturity_index, '
                                   'dimension_gaps, scoring, rescore, sensitivity, projection,\n'
                                   '                                  criteria_matrix, BASE_WEIGHTS, '
                                   'DIM_WEIGHTS, SCENARIOS)\n'
                                   '\n'
                                   "A = assessments('exploratory')\n"
                                   '\n'
                                   'def test_weights_sum_to_100():\n'
                                   '    assert sum(DIM_WEIGHTS.values()) == 100\n'
                                   '    for w in [BASE_WEIGHTS, *SCENARIOS.values()]:\n'
                                   '        assert sum(w.values()) == 100\n'
                                   '\n'
                                   'def test_dimension_scores_bounds_and_maroc_gaps():\n'
                                   '    d = dimension_scores(A)\n'
                                   '    assert d.shape == (8, 4) and d.min().min() >= 0 and d.max().max() <= '
                                   '100\n'
                                   '    g = dimension_gaps(d)\n'
                                   "    assert (g['Écart'] >= 0).all() and g.loc['D7', 'Écart'] == 100 and "
                                   "g.loc['D8', 'Écart'] == 0\n"
                                   '\n'
                                   'def test_maturity_index_matches_manual_weighted_mean():\n'
                                   '    d = dimension_scores(A)\n'
                                   '    w = pd.Series(DIM_WEIGHTS, dtype=float)\n'
                                   "    assert abs(maturity_index(d)['France'] - (d['France'] * w).sum() / "
                                   'w.sum()) < 1e-9\n'
                                   '\n'
                                   'def test_scoring_complete_and_ranked():\n'
                                   '    s = scoring(A)\n'
                                   '    assert len(s) == 12 and s.Rang.min() == 1\n'
                                   "    assert s[['G', 'I', 'T', 'F', 'E', 'Score']].apply(lambda c: "
                                   'c.between(0, 100)).all().all()\n'
                                   "    assert set(s.Criteria_Covered.str.split(';').explode()) <= "
                                   'set(A.Criterion_ID)\n'
                                   "    assert s.loc['REC3', 'G'] == 100 and s.loc['REC3', 'Rang'] == 1\n"
                                   '\n'
                                   'def test_rescore_is_scale_invariant_and_reorders():\n'
                                   '    s = scoring(A)\n'
                                   '    assert (rescore(s, {k: v * 2 for k, v in '
                                   "BASE_WEIGHTS.items()}).index == s.sort_values('Rang').index).all()\n"
                                   "    f = rescore(s, {'G': 0, 'I': 0, 'T': 0, 'F': 100, 'E': 0})\n"
                                   '    assert f.iloc[0].F == s.F.max()\n'
                                   '\n'
                                   'def test_sensitivity_reproducible_and_consistent():\n'
                                   '    s = scoring(A)\n'
                                   '    r1, st1 = sensitivity(s)\n'
                                   '    r2, st2 = sensitivity(s)\n'
                                   '    pd.testing.assert_frame_equal(st1, st2)\n'
                                   "    assert (r1['Référence'] == s.Rang.reindex(r1.index)).all()\n"
                                   "    assert st1['Part du top 5 (%)'].between(0, 100).all()\n"
                                   '\n'
                                   'def test_projection_monotonic():\n'
                                   '    s = scoring(A)\n'
                                   '    prev = None\n'
                                   '    for n in (0, 3, 6, 12):\n'
                                   '        b, af, _ = projection(A, s, n)\n'
                                   "        m = maturity_index(pd.DataFrame({'Maroc': af}))['Maroc']\n"
                                   '        assert prev is None or m >= prev - 1e-9\n'
                                   '        prev = m\n'
                                   '    b0, a0, _ = projection(A, s, 0)\n'
                                   '    pd.testing.assert_series_equal(b0, a0)\n'
                                   '\n'
                                   'def test_corpus_untouched_shape():\n'
                                   '    assert criteria_matrix(A).shape == (40, 4)\n'
                                   "    assert len(load('regulatory_assessment')) == 160\n"
                                   '\n'
                                   '\n'
                                   'def test_common_and_convention():\n'
                                   '    from src.benchmark_engine import common_matrix, criterion_gaps\n'
                                   '    m=common_matrix(A); assert m.notna().all().all()\n'
                                   "    g=criterion_gaps(A); c=g[g['Convention 50']]\n"
                                   "    assert (c['Écart']==50).all()\n"
                                   "    assert set(c.Maroc)<= {'ND','NA'}\n"
                                   "    assert not c['Comparable'].any()\n"
                                   '\n'
                                   '\n'
                                   'def test_contribution_union_and_uncertainty():\n'
                                   '    from src.benchmark_engine import contribution, '
                                   'selected_with_prerequisites, uncertainty, pareto\n'
                                   '    s=scoring(A); c=contribution(A,s); assert (c>=0).all().all()\n'
                                   "    assert 'REC1' in selected_with_prerequisites(['REC5'])\n"
                                   "    b,af,_=projection(A,s,selected=['REC1','REC1'],realization=1)\n"
                                   "    _,af2,_=projection(A,s,selected=['REC1'],realization=1)\n"
                                   '    pd.testing.assert_series_equal(af,af2)\n'
                                   "    assert abs(pareto(dimension_scores(A))['Contribution "
                                   "(%)'].sum()-100)<1e-8\n"
                                   "    assert uncertainty(s,BASE_WEIGHTS,delta=10,draws=20)['Top 5 "
                                   "(%)'].between(0,100).all()\n"}

REQUIRED = ('data/benchmark_scoring.csv', 'components/sidebar.py', 'views/p1_synthese.py', 'data/regulatory_assessment.csv', 'data/criteria.csv', 'services/store.py', 'components/ui.py', 'components/interface_palette.py', 'src/comparative_analysis.py')
BACKUPS = 'backups_benchmark_reco_final'


def fingerprints(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for folder in ('data', 'database', 'src', 'services') for p in (root / folder).rglob('*')
            if p.is_file() and '__pycache__' not in p.parts and str(p.relative_to(root)) not in FILES}


def check_project(root):
    for rel in REQUIRED:
        if not (root / rel).is_file():
            raise ValueError('Projet V3 Green introuvable ou incomplet : ' + rel)
    ui = (root / 'components/ui.py').read_text(encoding='utf-8')
    store = (root / 'services/store.py').read_text(encoding='utf-8')
    if 'def style(' not in ui or 'def dimension_names(' not in ui or 'def version(' not in store or 'def revision(' not in store:
        raise ValueError('Composants V3 Green attendus absents (style, dimension_names, version, revision).')
    for rel in FILES:
        p = root / rel
        if p.is_symlink() or any((root / Path(*Path(rel).parts[:i])).is_symlink() for i in range(1, len(Path(rel).parts) + 1)):
            raise ValueError('Lien symbolique refusé : ' + rel)
        if rel.endswith('.py'):
            compile(FILES[rel], rel, 'exec')


def restore(root, dry):
    snaps = sorted((p for p in (root / BACKUPS).glob('*') if (p / 'manifest.txt').is_file()), key=lambda p: p.name, reverse=True)
    if not snaps:
        print('Aucune sauvegarde à restaurer.')
        return
    snap = snaps[0]
    for line in (snap / 'manifest.txt').read_text(encoding='utf-8').splitlines():
        kind, rel = line.split(' ', 1)
        if dry:
            print(('Restaurer ' if kind == 'MODIFIE' else 'Supprimer ') + rel)
        elif kind == 'MODIFIE':
            shutil.copy2(snap / 'avant' / rel, root / rel)
        else:
            (root / rel).unlink(missing_ok=True)
    if not dry:
        shutil.move(str(snap), str(root / BACKUPS / ('restaure_' + snap.name)))
        print('Version précédente restaurée depuis', snap.name)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--project', type=Path, default=Path.home() / 'Fintech_Benchmark_V3')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--restore', action='store_true', help='Revenir à la version précédant ce script')
    args = ap.parse_args()
    root = args.project.expanduser().resolve()
    try:
        if args.restore:
            return restore(root, args.dry_run)
        check_project(root)
    except (ValueError, SyntaxError, OSError) as e:
        ap.error(str(e))
    changes = {rel: text for rel, text in FILES.items() if not (root / rel).is_file() or (root / rel).read_text(encoding='utf-8') != text}
    print('Projet :', root)
    for rel in changes:
        print('  ' + ('modifier ' if (root / rel).is_file() else 'créer    ') + rel)
    print('Fichiers concernés :', len(changes))
    if args.dry_run or not changes:
        return
    before = fingerprints(root)
    snap = root / BACKUPS / datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    manifest = []
    for rel in changes:
        if (root / rel).is_file():
            dest = snap / 'avant' / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(root / rel, dest)
            manifest.append('MODIFIE ' + rel)
        else:
            manifest.append('CREE ' + rel)
    snap.mkdir(parents=True, exist_ok=True)
    (snap / 'manifest.txt').write_text('\n'.join(manifest), encoding='utf-8')
    done = []
    try:
        for rel, text in changes.items():
            p = root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=p.parent, delete=False) as f:
                f.write(text.encode('utf-8'))
                tmp = Path(f.name)
            if p.is_file():
                shutil.copymode(p, tmp)
            tmp.replace(p)
            done.append(rel)
        if before != fingerprints(root):
            raise RuntimeError('Modification inattendue des données ou des moteurs.')
    except BaseException:
        for rel in reversed(done):
            if (snap / 'avant' / rel).is_file():
                shutil.copy2(snap / 'avant' / rel, root / rel)
            else:
                (root / rel).unlink(missing_ok=True)
        raise
    print('Refonte appliquée. Sauvegarde :', snap)
    print('Corpus, SQLite et moteurs existants inchangés. Navigation, palette et fichier de notation conservés.')
    print('Relancer : python -m pytest tests/ -q && python -m streamlit run streamlit_app.py --server.port 8502')
    print('Pour annuler : python benchmark_v3_green_final.py --restore')


if __name__ == '__main__':
    main()
