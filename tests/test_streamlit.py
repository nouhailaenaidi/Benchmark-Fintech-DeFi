"""5-page local smoke test. Requires Streamlit with st.navigation AppTest support."""
import pytest
st=pytest.importorskip('streamlit')
from streamlit.testing.v1 import AppTest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PAGES=[ROOT/'views'/(name+'.py') for name in ('p1_synthese','p2_maturite','p3_ecarts','p4_recommandations','p5_feuille_route')]
@pytest.mark.parametrize('page',PAGES,ids=[p.stem for p in PAGES])
def test_page_smoke(page):
    at=AppTest.from_file(str(ROOT/'streamlit_app.py'),default_timeout=90).run()
    assert not at.exception, str(at.exception)
    if page!=PAGES[0]:at.switch_page(str(page.relative_to(ROOT))).run()
    assert not at.exception, str(at.exception)
