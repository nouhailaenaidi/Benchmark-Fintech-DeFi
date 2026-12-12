from pathlib import Path
import ast
import plotly.io as pio
import plotly.graph_objects as go
import plotly.express as px
from src.comparative_analysis import assessments,filtered
from src.dashboard_metrics import dashboard_metrics
from services.store import version

ROOT=Path(__file__).resolve().parents[1]
def test_dashboard_metrics_documentary(tmp_path):
    a=assessments(path=tmp_path/'empty.sqlite'); m=dashboard_metrics(a)
    assert m['total']==160 and m['numeric']==154 and m['applicable']==156
    assert m['na']==4 and m['nd']==2 and m['classified']==158 and m['common']==37
    assert abs(m['completeness']-154/156)<1e-12

def test_dashboard_metrics_filtered_and_final(tmp_path):
    a=assessments(path=tmp_path/'empty.sqlite');m=dashboard_metrics(filtered(a,['France'],['D1']))
    assert m['total']==5 and m['countries']==1 and m['criteria']==5
    final=dashboard_metrics(assessments('final',tmp_path/'empty.sqlite'))
    assert final['numeric']==0 and final['nd']==160 and final['common']==0

def test_plotly_template_and_matrix_scale():
    p=ROOT/'components/interface_palette.py'; tree=ast.parse(p.read_text())
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='install_theme' or isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='CHART_COLORS' for t in n.targets)]
    namespace={'pio':pio,'go':go,'px':px};old=pio.templates.default;oldpx=px.defaults.template
    try:
        exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),namespace);namespace['install_theme']()
        assert pio.templates['benchmark_green'].layout.colorway[0]=='#0B2B26'
        fig=go.Figure(go.Heatmap(z=[[0,.5,1]],colorscale=[[0,'#D9A5A5'],[.5,'#F1D8A4'],[1,'#65A98C']]))
        assert fig.data[0].colorscale[0][1]=='#D9A5A5'
        assert "[[0,'#D9A5A5'],[.5,'#F1D8A4'],[1,'#65A98C']]" in (ROOT/'components/ui.py').read_text()
    finally:pio.templates.default=old;px.defaults.template=oldpx
