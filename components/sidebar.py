"""Sommaire latéral : barre verte arrondie, icônes, rubrique active en pastille blanche."""
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
SIDEBAR_CSS = """
[data-testid="stSidebar"] {background:linear-gradient(185deg,#0F7A58 0%,#0A4A39 38%,#06211A 72%,#020A08 100%);
  border-right:1px solid rgba(255,255,255,.10);border-radius:0 26px 26px 0;box-shadow:6px 0 28px rgba(2,10,8,.18);}
[data-testid="stSidebar"] > div:first-child {background:transparent;}
[data-testid="stSidebarHeader"] {padding:1.3rem 1rem .5rem 1.1rem;}
[data-testid="stSidebarHeader"] img {max-height:52px;}
[data-testid="stSidebarCollapseButton"] button,[data-testid="stSidebarCollapsedControl"] button {color:#E6F5EA;}
[data-testid="stSidebarNav"] {padding-top:.4rem;}
[data-testid="stSidebarNav"] ul {padding:0 .5rem;gap:.15rem;}
[data-testid="stSidebarNav"] a,[data-testid="stSidebarNavLink"] {border-radius:999px;margin:5px 6px;padding:.62rem 1rem;
  background:rgba(255,255,255,.075);border:1px solid rgba(255,255,255,.06);color:#E6F5EA;font-weight:500;transition:all .15s ease;}
[data-testid="stSidebarNav"] a:hover,[data-testid="stSidebarNavLink"]:hover {background:rgba(255,255,255,.17);color:#FFFFFF;}
[data-testid="stSidebarNav"] a[aria-current="page"],[data-testid="stSidebarNavLink"][aria-current="page"] {
  background:#FFFFFF;color:#06211A;font-weight:650;border:1px solid #FFFFFF;box-shadow:0 6px 18px rgba(0,0,0,.28);}
[data-testid="stSidebarNav"] a span,[data-testid="stSidebarNav"] a p,[data-testid="stSidebarNavLink"] span,[data-testid="stSidebarNavLink"] p {color:inherit !important;}
.sb-foot {margin:1.4rem 1.1rem 0;padding-top:.9rem;border-top:1px solid rgba(255,255,255,.14);font-size:.74rem;line-height:1.55;color:#A9D3B9;}
.sb-foot b {color:#E6F5EA;font-weight:600;}
"""


def render_sidebar():
    st.markdown('<style>' + SIDEBAR_CSS + '</style>', unsafe_allow_html=True)
    logo = ROOT / 'assets' / 'logo.svg'
    if logo.is_file():
        st.logo(str(logo), size='large')
    st.sidebar.markdown('<div class="sb-foot"><b>Pays comparés</b><br>Maroc · France (UE) · Nigéria · Égypte<br><br>'
                        '<b>Lecture</b><br>Évaluations documentaires proposées, à valider juridiquement.</div>',
                        unsafe_allow_html=True)
