"""Visual theme; no analytical transformations or heatmap colour changes."""
import streamlit as st
import plotly.io as pio
import plotly.graph_objects as go
import plotly.express as px

GREEN = ['#051F20','#0B2B26','#163832','#235347','#8EB69B','#DAF1DE']
CHART_COLORS = ['#0B2B26','#235347','#59866B','#8EB69B','#163832','#B6D4BE']

def install_theme():
    # Copy a template, then update it; Template + Template is not supported.
    template = go.layout.Template(pio.templates['plotly_white'].to_plotly_json())
    template.update(layout=dict(colorway=CHART_COLORS, paper_bgcolor='#FFFFFF',
        plot_bgcolor='#FFFFFF', font=dict(color='#163832',family='Arial, sans-serif',size=12),
        xaxis=dict(gridcolor='#E5EFE8',zerolinecolor='#B9CEBE'),
        yaxis=dict(gridcolor='#E5EFE8',zerolinecolor='#B9CEBE'),
        title=dict(font=dict(color='#0B2B26',size=16)),
        hoverlabel=dict(bgcolor='#0B2B26',font=dict(color='#FFFFFF'))))
    pio.templates['benchmark_green'] = template
    px.defaults.template = 'benchmark_green'
    pio.templates.default = 'benchmark_green'

CSS = """
.stApp {background:#F5F8F5;color:#051F20;}
[data-testid="stHeader"] {background:#F5F8F5;}
[data-testid="stSidebar"] {background:#0B2B26;border-right:1px solid #163832;}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {padding-top:.4rem;}
[data-testid="stSidebarNav"] {padding-top:1rem;}
[data-testid="stSidebarNav"] a {border-radius:7px;margin:2px 8px;padding:6px 10px;color:#DAF1DE;}
[data-testid="stSidebarNav"] a[aria-current="page"] {background:#235347;border-left:3px solid #8EB69B;color:#FFFFFF;}
[data-testid="stSidebarNav"] a:hover {background:#163832;color:#FFFFFF;}
[data-testid="stSidebarNav"] a span,[data-testid="stSidebarNav"] a p {color:inherit;}
[data-testid="stSidebarNav"] [data-testid="stSidebarNavSeparator"] {border-color:#235347;}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {color:#DAF1DE;}
[data-testid="stSidebar"] [data-testid="stExpander"] {background:#163832;border-color:#235347;}
.block-container {max-width:1600px;padding-top:2.6rem;padding-bottom:2.5rem;padding-left:2.1rem;padding-right:2.1rem;}
.stApp h1,.stApp h2,.stApp h3 {color:#163832;letter-spacing:-.025em;}
[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3 {color:#DAF1DE;}
.stApp h1 {font-size:2rem;line-height:1.18;}
.stApp h2 {font-size:1.35rem;line-height:1.25;}
.stApp h3 {font-size:1.12rem;line-height:1.25;}
[data-testid="stMetric"] {background:#FFFFFF;border:1px solid #DCE8DF;border-radius:11px;padding:14px;min-height:96px;}
[data-testid="stMetricValue"] {color:#0B2B26;font-weight:700;font-size:1.7rem;}
[data-testid="stExpander"] {border-color:#D5E4D8;background:#FFFFFF;}
[data-testid="stBaseButton-primary"] {background:#235347;color:#FFFFFF;border-color:#235347;}
[data-testid="stBaseButton-secondary"] {border-color:#8EB69B;}
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] {color:#DAF1DE;}
[data-testid="stVerticalBlockBorderWrapper"] {border-color:#DCE8DF;border-radius:12px;}
.bm-hero {display:flex;justify-content:space-between;align-items:center;gap:24px;background:linear-gradient(112deg,#051F20 0%,#163832 62%,#235347 100%);border:1px solid #235347;border-radius:14px;padding:19px 24px;margin:0 0 12px;}
.bm-hero .bm-kicker {font-size:11px;letter-spacing:.11em;font-weight:700;color:#8EB69B;margin-bottom:8px;}
.bm-hero h1 {font-size:clamp(1.35rem,2.25vw,2.05rem);line-height:1.18;color:#FFFFFF;margin:0 0 7px;font-weight:700;letter-spacing:-.035em;padding:0;}
.bm-hero p {font-size:.9rem;color:#DAF1DE;margin:0;line-height:1.5;}
.bm-section {display:flex;align-items:center;gap:9px;border-bottom:1px solid #D8E5DB;padding:5px 0 9px;margin-top:15px;color:#163832;font-size:1.15rem;font-weight:700;}
.bm-section span {font-size:.75rem;color:#235347;background:#DAF1DE;border-radius:5px;padding:3px 7px;}
@media(max-width:1100px){.bm-hero{padding:18px 20px;}}
@media(max-width:620px){.bm-hero{display:block;}.block-container{padding-left:1rem;padding-right:1rem;}}
"""

def apply_interface_palette():
    install_theme()
    st.markdown('<style>'+CSS+'</style>',unsafe_allow_html=True)
