"""Briques d'affichage du benchmarking : matrices, graphiques, en-têtes. Aucune source ni texte juridique."""
import html
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from src.comparative_analysis import COUNTRIES, assessments
from src.benchmark_engine import (dimension_scores, maturity_index, dimension_gaps, criterion_gaps, criteria_matrix,
                                  scoring, short_dimension_names, level, DIM_WEIGHTS, FOREIGN)
from services.store import version, revision

COUNTRY_COLORS = {'Maroc': '#B4532A', 'France': '#235347', 'Nigéria': '#59866B', 'Égypte': '#9CC3A8'}
SCALE = [[0, '#F1D5C6'], [.42, '#F6EDCF'], [.75, '#9ECBAA'], [1, '#1F7A5A']]
GAP_SCALE = [[0, '#2E8B63'], [.5, '#F7F4EA'], [1, '#B4532A']]
INK = '#0B2B26'


@st.cache_data(show_spinner=False)
def _load(v, r):
    a = assessments('exploratory')
    d = dimension_scores(a)
    return {'a': a, 'd': d, 'imr': maturity_index(d), 'dg': dimension_gaps(d), 'cg': criterion_gaps(a),
            'cm': criteria_matrix(a), 'scored': scoring(a), 'names': short_dimension_names(a)}


def data():
    return _load(version(), revision())


def chart(fig, **kw):
    kw.setdefault('width', 'stretch')
    kw.setdefault('theme', None)
    kw.setdefault('config', {'displayModeBar': False})
    return st.plotly_chart(fig, **kw)


def header(title, subtitle):
    st.markdown(f'<div class="bm-hero"><div><h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p></div></div>',
                unsafe_allow_html=True)


def section(num, label, note=None):
    st.markdown(f'<div class="bm-section"><span>{html.escape(num)}</span>{html.escape(label)}</div>', unsafe_allow_html=True)
    if note:
        st.caption(note)


def pill(text, color='#DAF1DE', fg='#163832'):
    return f'<span style="background:{color};color:{fg};border-radius:999px;padding:2px 10px;font-size:.78rem;font-weight:600;margin-right:6px;white-space:nowrap">{html.escape(text)}</span>'


def _text_color(v, lo, hi):
    if pd.isna(v):
        return INK
    return '#FFFFFF' if (v - lo) / (hi - lo + 1e-9) > .78 else INK


def heat(df, title='', lo=0, hi=100, scale=SCALE, fmt='{:.0f}', height=None, text=None, colorbar=False, margin_l=190,
         xside='top', reverse_text_scale=False):
    """Matrice thermique générique, valeurs écrites dans chaque cellule."""
    z = df.apply(pd.to_numeric, errors='coerce')
    labels = text if text is not None else z.map(lambda v: '—' if pd.isna(v) else fmt.format(v))
    fig = go.Figure(go.Heatmap(z=z.to_numpy(), x=list(df.columns), y=list(df.index), zmin=lo, zmax=hi, colorscale=scale,
                               xgap=3, ygap=3, showscale=colorbar, hoverongaps=False,
                               hovertemplate='%{y}<br>%{x} : %{z:.0f}<extra></extra>'))
    for i, y in enumerate(df.index):
        for j, x in enumerate(df.columns):
            v = z.iat[i, j]
            col = _text_color(v, lo, hi) if not reverse_text_scale else INK
            fig.add_annotation(x=x, y=y, text=str(labels.iat[i, j]) if hasattr(labels, 'iat') else str(labels[i][j]),
                               showarrow=False, font=dict(size=12, color=col))
    fig.update_layout(title=title, height=height or max(240, 46 * len(df) + 110), margin=dict(l=margin_l, r=20, t=70 if title else 50, b=15),
                      plot_bgcolor='#F5F8F5', paper_bgcolor='#FFFFFF')
    fig.update_xaxes(side=xside, showgrid=False, tickfont=dict(size=12, color=INK))
    fig.update_yaxes(autorange='reversed', showgrid=False, tickfont=dict(size=12, color=INK))
    return fig


def maturity_matrix(d, imr, names):
    rows = {f'{k} · {names[k]}': d.loc[k] for k in d.index}
    df = pd.DataFrame(rows).T[COUNTRIES]
    df.loc['Indice de maturité'] = imr[COUNTRIES]
    txt = df.map(lambda v: '—' if pd.isna(v) else f'{v:.0f}<br><span style="font-size:10px">{level(v)}</span>')
    fig = heat(df, '', text=txt, height=46 * len(df) + 120)
    last = len(df) - 1
    fig.add_shape(type='rect', xref='paper', yref='y', x0=0, x1=1, y0=last - .5, y1=last + .5, line=dict(color=INK, width=1.6), layer='above')
    return fig


STATUS = {1.0: 'Complet', 0.5: 'Partiel', 0.0: 'Absent', 'NA': 'Non applicable', 'ND': 'Non évalué'}
STATUS_Z = {'Complet': 1.0, 'Partiel': .5, 'Absent': 0.0, 'Non applicable': -.5, 'Non évalué': -1.0}
STATUS_COLORS = ['#E3E8E4', '#C9D1CC', '#E9B9A2', '#F2E3A9', '#1F7A5A']


def _status(v):
    if v in ('NA', 'ND'):
        return STATUS[v]
    try:
        return STATUS[float(v)]
    except (TypeError, ValueError, KeyError):
        return 'Non évalué'


def criteria_heatmap(cm, dims=None):
    m = cm.copy()
    if dims:
        m = m[m.index.get_level_values('Dimension_ID').isin(dims)]
    lab = m.map(_status)
    z = lab.map(STATUS_Z.get)
    scale, edges = [], [0, .125, .375, .625, .875, 1.0]
    for i, c in enumerate(STATUS_COLORS):
        scale += [[edges[i], c], [edges[i + 1], c]]
    ylabels = [f'{i[1]} · {i[2]}' for i in m.index]
    fig = go.Figure(go.Heatmap(z=z.to_numpy(), x=list(m.columns), y=ylabels, zmin=-1, zmax=1, colorscale=scale, showscale=False,
                               xgap=3, ygap=3, text=lab.to_numpy(), hovertemplate='%{y}<br>%{x} : %{text}<extra></extra>'))
    for i, y in enumerate(ylabels):
        for j, x in enumerate(m.columns):
            t = lab.iat[i, j]
            fig.add_annotation(x=x, y=y, text=t, showarrow=False, font=dict(size=11, color='#FFFFFF' if t == 'Complet' else INK))
    fig.update_layout(height=max(260, 33 * len(m) + 90), margin=dict(l=230, r=15, t=45, b=10), plot_bgcolor='#F5F8F5', paper_bgcolor='#FFFFFF')
    fig.update_xaxes(side='top', showgrid=False, tickfont=dict(size=12, color=INK))
    fig.update_yaxes(autorange='reversed', showgrid=False, tickfont=dict(size=11.5, color=INK))
    return fig


def legend_status():
    chips = [('Complet', '#1F7A5A', '#FFFFFF'), ('Partiel', '#F2E3A9', INK), ('Absent', '#E9B9A2', INK), ('Non applicable', '#C9D1CC', INK), ('Non évalué', '#E3E8E4', INK)]
    st.markdown(''.join(pill(t, c, f) for t, c, f in chips), unsafe_allow_html=True)


def radar(d, names):
    cats = [names[k] for k in d.index]
    fig = go.Figure()
    for c in COUNTRIES:
        v = d[c].tolist()
        fig.add_trace(go.Scatterpolar(r=v + v[:1], theta=cats + cats[:1], name=c, fill='toself' if c == 'Maroc' else None,
                                      line=dict(color=COUNTRY_COLORS[c], width=3 if c == 'Maroc' else 1.8),
                                      fillcolor='rgba(180,83,42,.16)' if c == 'Maroc' else None))
    fig.update_layout(polar=dict(radialaxis=dict(range=[0, 100], tickvals=[25, 50, 75, 100], gridcolor='#DCE8DF', tickfont=dict(size=10)),
                                 angularaxis=dict(tickfont=dict(size=12, color=INK))),
                      height=420, margin=dict(l=40, r=40, t=30, b=20), legend=dict(orientation='h', y=-.08, x=.5, xanchor='center'))
    return fig


def maturity_bars(imr):
    s = imr.sort_values()
    fig = go.Figure(go.Bar(x=s.values, y=s.index, orientation='h', marker_color=[COUNTRY_COLORS[c] for c in s.index],
                           text=[f'{v:.0f}  ·  {level(v)}' for v in s.values], textposition='outside', cliponaxis=False,
                           hovertemplate='%{y} : %{x:.1f}<extra></extra>'))
    fig.update_layout(height=300, margin=dict(l=10, r=120, t=20, b=10), xaxis=dict(range=[0, 118], showgrid=False, visible=False),
                      yaxis=dict(tickfont=dict(size=13, color=INK)), bargap=.38)
    return fig


def gap_bars(dg, names):
    z = dg.sort_values('Écart')
    labels = [f'{k} · {names[k]}' for k in z.index]
    fig = go.Figure(go.Bar(x=z['Écart'], y=labels, orientation='h', marker_color=['#B4532A' if v >= 40 else '#D9A27F' if v >= 15 else '#BFD6C6' for v in z['Écart']],
                           text=[f'{v:.0f} pts · réf. {r.split(" / ")[0] + (" +" + str(len(r.split(" / ")) - 1) if " / " in r else "")}' for v, r in zip(z['Écart'], z['Pays de référence'])],
                           textposition='outside', cliponaxis=False, hovertemplate='%{y}<br>Écart : %{x:.0f} pts<extra></extra>'))
    fig.update_layout(height=max(300, 44 * len(z) + 60), margin=dict(l=10, r=150, t=15, b=10), xaxis=dict(range=[0, 135], visible=False),
                      yaxis=dict(tickfont=dict(size=12.5, color=INK)), bargap=.35)
    return fig


def gap_matrix(d, names):
    rows = {f'{k} · {names[k]}': {c: d.loc[k, c] for c in FOREIGN} for k in d.index}
    g = pd.DataFrame(rows).T
    delta = g.sub(d['Maroc'].set_axis(g.index), axis=0)
    delta['Meilleure pratique'] = delta[FOREIGN].max(axis=1)
    txt = delta.map(lambda v: '—' if pd.isna(v) else ('0' if abs(v) < .5 else f'{v:+.0f}'))
    fig = heat(delta, '', lo=-100, hi=100, scale=GAP_SCALE, text=txt, height=46 * len(delta) + 100, reverse_text_scale=True)
    fig.update_traces(colorscale=[[0, '#2E8B63'], [.35, '#CFE6D6'], [.5, '#F7F4EA'], [.75, '#E6B79C'], [1, '#B4532A']])
    return fig


def criteria_gap_bars(cg, top=14):
    z = cg[cg['Écart'] > 0].sort_values('Écart', ascending=False).head(top).iloc[::-1]
    lab = [f'{r.Criterion_ID} · {r.Criterion}' for r in z.itertuples()]
    fig = go.Figure(go.Bar(x=z['Écart'], y=lab, orientation='h', marker_color=['#B4532A' if v >= 100 else '#D9A27F' for v in z['Écart']],
                           text=[f'{v:.0f} pts · {r}' + (' · convention ND/NA' if n else '') for v, r, n in zip(z['Écart'], z['Pays de référence'], z['Non évalué'])],
                           textposition='outside', cliponaxis=False, hovertemplate='%{y}<br>%{x:.0f} pts<extra></extra>'))
    fig.update_layout(height=max(320, 30 * len(z) + 60), margin=dict(l=10, r=190, t=10, b=10), xaxis=dict(range=[0, 160], visible=False),
                      yaxis=dict(tickfont=dict(size=11.5, color=INK)), bargap=.3)
    return fig


def priority_matrix(sc):
    z = sc.sort_values('Rang')
    cols = {'G': 'Écart', 'I': 'Impact', 'T': 'Transposabilité', 'F': 'Faisabilité', 'E': 'Efficience', 'Score': 'Priorité'}
    df = z[list(cols)].rename(columns=cols)
    df.index = [f'{int(r)} · {t}' for r, t in zip(z.Rang, z.Title)]
    fig = heat(df, '', height=40 * len(df) + 90, margin_l=330, fmt='{:.0f}')
    fig.add_shape(type='rect', xref='x', yref='paper', x0=4.5, x1=5.5, y0=0, y1=1, line=dict(color=INK, width=1.6), layer='above')
    return fig


def quadrant(sc, f_cut=60, i_cut=70):
    z = sc.sort_values('Rang')
    fig = go.Figure()
    fig.add_shape(type='rect', x0=f_cut, x1=105, y0=i_cut, y1=100, fillcolor='rgba(31,122,90,.10)', line_width=0, layer='below')
    fig.add_shape(type='rect', x0=25, x1=f_cut, y0=i_cut, y1=100, fillcolor='rgba(180,83,42,.07)', line_width=0, layer='below')
    fig.add_shape(type='line', x0=f_cut, x1=f_cut, y0=40, y1=100, line=dict(color='#8EB69B', dash='dot'))
    fig.add_shape(type='line', x0=25, x1=105, y0=i_cut, y1=i_cut, line=dict(color='#8EB69B', dash='dot'))
    for x, y, t, al in [(103, 98.5, 'Gains rapides', 'right'), (27, 98.5, 'Réformes structurantes', 'left'), (103, 42, 'À planifier', 'right'), (27, 42, 'À différer', 'left')]:
        fig.add_annotation(x=x, y=y, text=f'<b>{t}</b>', showarrow=False, xanchor=al, font=dict(size=12, color='#235347'))
    fig.add_trace(go.Scatter(x=z.F, y=z.I, mode='markers+text', text=[i.replace('REC', '') for i in z.index], textposition='middle center',
                             textfont=dict(color='#FFFFFF', size=11, family='Arial'),
                             marker=dict(size=24 + z.G / 100 * 26, color=z.Score, colorscale=[[0, '#C98B6B'], [.5, '#59866B'], [1, '#0B2B26']], cmin=35, cmax=85,
                                         line=dict(color='#FFFFFF', width=1.5), colorbar=dict(title='Priorité', thickness=10, len=.6)),
                             customdata=np.stack([z.Title, z.G.round(0), z.Score.round(0), z.Rang], axis=-1),
                             hovertemplate='<b>%{customdata[0]}</b><br>Faisabilité %{x:.0f} · Impact %{y:.0f}<br>Écart %{customdata[1]} · Priorité %{customdata[2]} · Rang %{customdata[3]}<extra></extra>'))
    fig.update_layout(height=470, margin=dict(l=55, r=20, t=20, b=55), xaxis=dict(title='Faisabilité institutionnelle et technique', range=[25, 105], gridcolor='#E5EFE8'),
                      yaxis=dict(title='Impact attendu', range=[40, 100], gridcolor='#E5EFE8'), showlegend=False)
    return fig


def rank_matrix(ranks, sc):
    order = sc.sort_values('Rang').index
    df = ranks.loc[order]
    df.index = [f'{i} · {sc.loc[i, "Title"]}' for i in order]
    return heat(df, '', lo=1, hi=len(df), scale=[[0, '#1F7A5A'], [.5, '#F6EDCF'], [1, '#F1D5C6']], fmt='{:.0f}', height=40 * len(df) + 100, margin_l=330, reverse_text_scale=True)


def before_after(before, after, best, names, n):
    labels = [f'{k} · {names[k]}' for k in before.index]
    fig = go.Figure()
    fig.add_trace(go.Bar(y=labels, x=best, name='Meilleure pratique', orientation='h', marker_color='#DDE9E0'))
    fig.add_trace(go.Bar(y=labels, x=after, name=f'Maroc après {n} réforme(s)', orientation='h', marker_color='#59866B'))
    fig.add_trace(go.Bar(y=labels, x=before, name='Maroc aujourd’hui', orientation='h', marker_color='#B4532A'))
    fig.update_layout(barmode='group', height=520, margin=dict(l=10, r=20, t=10, b=10), xaxis=dict(range=[0, 105], title='Couverture (%)', gridcolor='#E5EFE8'),
                      yaxis=dict(autorange='reversed', tickfont=dict(size=12, color=INK)), legend=dict(orientation='h', y=-.12), bargap=.25)
    return fig


def calendar(sc):
    start = {'Court': 0, 'Moyen': 12, 'Long': 24}
    z = sc.copy()
    z['h'] = z.Horizon.str.split().str[0]
    z = z.sort_values(['h', 'Rang'], key=lambda s: s.map(start) if s.name == 'h' else s)
    colors = {'Court': '#1F7A5A', 'Moyen': '#59866B', 'Long': '#9CC3A8'}
    fig = go.Figure()
    for h in ['Court', 'Moyen', 'Long']:
        y = z[z.h == h]
        fig.add_trace(go.Bar(y=[f'{i.replace("REC", "R")} · {t}' for i, t in zip(y.index, y.Title)], x=[12] * len(y), base=[start[h]] * len(y), orientation='h',
                             name={'Court': 'Court terme', 'Moyen': 'Moyen terme', 'Long': 'Long terme'}[h], marker_color=colors[h],
                             hovertemplate='%{y}<extra></extra>'))
    fig.update_layout(height=40 * len(z) + 90, margin=dict(l=10, r=20, t=10, b=40), barmode='overlay', bargap=.3,
                      xaxis=dict(range=[0, 36], tickvals=[0, 6, 12, 18, 24, 30, 36], title='Mois après lancement du programme', gridcolor='#E5EFE8'),
                      yaxis=dict(autorange='reversed', tickfont=dict(size=11.5, color=INK)), legend=dict(orientation='h', y=-.2))
    return fig


def current_weights():
    from src.benchmark_engine import BASE_WEIGHTS
    return st.session_state.get('active_benchmark_weights',BASE_WEIGHTS).copy()


def risk_matrix():
    from src.risk_analysis import risks
    r=risks('exploratory'); r['label']=r.Risk_ID+' · '+r.Risk+' / '+r.Activity
    m=r.pivot(index='label',columns='Country',values='Coverage').reindex(columns=COUNTRIES)
    lab=m.map(_status); z=lab.map(STATUS_Z.get)
    scale=[]; edges=[0,.125,.375,.625,.875,1]
    for i,c in enumerate(STATUS_COLORS):scale.extend([[edges[i],c],[edges[i+1],c]])
    fig=heat(z,lo=-1,hi=1,scale=scale,text=lab,margin_l=230,reverse_text_scale=False)
    return fig


def pareto_chart(p,names):
    from plotly.subplots import make_subplots
    fig=make_subplots(specs=[[{'secondary_y':True}]])
    labels=[names[k] for k in p.index]
    fig.add_bar(x=labels,y=p['Contribution (%)'],name='Contribution',marker_color='#235347',secondary_y=False)
    fig.add_scatter(x=labels,y=p['Cumul (%)'],name='Cumul',mode='lines+markers',line=dict(color='#B4532A'),secondary_y=True)
    fig.add_hline(y=80,line_dash='dot',line_color='#B4532A',secondary_y=True)
    fig.update_yaxes(title_text='Contribution (%)',secondary_y=False);fig.update_yaxes(title_text='Cumul (%)',range=[0,105],secondary_y=True)
    fig.update_layout(height=430,legend=dict(orientation='h'),margin=dict(t=35,b=90));return fig
