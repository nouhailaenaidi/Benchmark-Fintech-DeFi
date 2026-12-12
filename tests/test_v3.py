import io,zipfile,sqlite3
import numpy as np
import pandas as pd
import pytest
from src.comparative_analysis import assessments,analyze,filtered,weighted,load,COUNTRIES,metrics
from src.gap_analysis import pair,common,gaps
from src.risk_analysis import risks
from src.decision import constrained,topsis,priority
from src.simulation import simulate
from src.agreement import weighted_kappa
from services.store import review,history,active,revision,version,save_scenario,scenarios
from services.library import rebuild,search
from services.reports import snapshot,bundle,excel,html_report
from src.quality import date_checks

def test_pair_inversion():
 a=assessments();x=pair(a,'Maroc','France');y=pair(a,'France','Maroc');np.testing.assert_allclose(x.Gap_pp,-y.Gap_pp,equal_nan=True);np.testing.assert_allclose(x.Lower_pp,-y.Upper_pp,equal_nan=True);assert (x.n==y.n).all()
def test_common_scope():
 a=assessments();z=common(a);assert z.n.nunique()==1;assert z.n.iloc[0]==a.pivot(index='Criterion_ID',columns='Country',values='score').dropna().shape[0]
def test_global_filters():
 a=filtered(assessments(),['Maroc','France'],['D1']);assert len(a)==10;assert len(gaps(a))==2;assert set(analyze(a)['Matrice quantitative'].columns)=={'Maroc','France'}
def test_no_applicable():
 m=metrics(pd.DataFrame({'Coverage':['NA'],'score':[np.nan]}));assert m.NA==1 and np.isnan(m.lower)
def test_review_lifecycle(tmp_path):
 db=tmp_path/'review.sqlite';base=load('regulatory_assessment');aid=base.Assessment_ID.iloc[0];before=version();assert revision(db)==0;review(aid,'0.5','Justification de test','Référence de test','TEST',path=db);assert revision(db)==1;assert assessments('final',db).score.count()==1;assert len(active(db,baseline='different'))==0;review(aid,'ND','Révocation test','','TEST',action='revoke',path=db);assert assessments('final',db).score.count()==0 and len(history(db))==2;assert version()==before
 def unused():pass

def test_review_requires_evidence(tmp_path):
 with pytest.raises(ValueError):review('1-D1.1','1','raison','','TEST',path=tmp_path/'a.sqlite')
def test_risk_final(tmp_path):
 db=tmp_path/'r.sqlite';r=risks('final',db);assert set(r.Coverage)=={'ND'};review(r.Control_ID.iloc[0],'1','Test','Test','TEST',path=db);assert (risks('final',db).Coverage=='1').sum()==1

def test_scenarios(tmp_path):
 db=tmp_path/'s.sqlite';save_scenario('test',{'weights':[35,25,25,15]},db);assert scenarios(db)['test']['weights']==[35,25,25,15]
def test_simulation_nd_and_overlap():
 a=assessments();z=simulate(a,{'D5.5':1});assert z.loc[z.Assessment_ID=='1-D5.5','Coverage'].iloc[0]=='ND';z=simulate(a,{'D5.5':1},True);assert z.loc[z.Assessment_ID=='1-D5.5','Coverage'].iloc[0]=='1';q=simulate(z,{'D5.5':1},True);assert q.score.equals(z.score);assert a.loc[a.Assessment_ID=='1-D5.5','Coverage'].iloc[0]=='ND'
def test_constrained_optimum():
 items=[('A',3,9),('B',2,6),('C',2,5)];assert constrained(items,4,2)==(['B','C'],4,11);assert constrained(items,5,2,dependencies=[('A','B')])==(['A','B'],5,15);assert constrained(items,4,2,incompatible=[('B','C')])==(['A'],3,9);with_error=lambda:constrained(items,1,required=['A']);
 with pytest.raises(ValueError):with_error()
def test_topsis_and_weighting():
 assert np.allclose(topsis([[5]*4,[0]*4],[25]*4),[1,0]);a=assessments();z=weighted(a,{d:1 for d in a.Dimension_ID.unique()});np.testing.assert_allclose(z.set_index('Country').Score.sort_index(),analyze(a)['Couverture globale'].set_index('Country').coverage.sort_index())
def test_kappa():
 assert weighted_kappa(pd.Series([0,.5,1,'ND']),pd.Series([0,.5,1,'NA']))==(3,1.)
def test_export_filters(tmp_path):
 a=filtered(assessments('final',tmp_path/'empty.sqlite'),['France'],['D1']);r=risks('final',tmp_path/'empty.sqlite');t=snapshot(a,r[r.Country=='France'],'final');assert 'Recommandations' not in t and 'Analyse critique' not in t;assert set(t['Évaluations'].Country)=={'France'};assert len(t['Évaluations'])==5;assert t['Preuves corpus'].empty;assert set(t['Matrice quantitative'].France)=={'ND'}
 data=bundle(t,['Excel','HTML','CSV']);withzip=zipfile.ZipFile(io.BytesIO(data));assert 'Benchmark.xlsx' in withzip.namelist();assert 'Partie_III.html' in withzip.namelist();assert b'final' in withzip.read('Partie_III.html')
def test_document_formats():
 t={'Paramètres':pd.DataFrame({'Paramètre':['Mode'],'Valeur':['exploratory']})};z=zipfile.ZipFile(io.BytesIO(bundle(t,['Word','PDF'])));assert z.read('Partie_III.pdf').startswith(b'%PDF');assert z.read('Partie_III.docx').startswith(b'PK')
def test_local_search(tmp_path):
 db=tmp_path/'lib.sqlite';assert rebuild(db)==[];assert not search('MiCA',db).empty

def test_operational_matrices():
 q=load('activity_matrix');assert len(q)==24 and (q.groupby('Activity').Country.nunique()==4).all();s=load('sandbox_matrix');assert set(s.Country)==set(COUNTRIES);assert set(';'.join(q.Text_IDs).split(';'))<=set(load('regulatory_inventory').Text_ID)
def test_dates():assert date_checks().empty

def test_app_navigation_files():
 from pathlib import Path
 root=Path(__file__).resolve().parents[1];assert len(list((root/'views').glob('[0-9]*.py')))==12
 for p in [root/'streamlit_app.py',*list((root/'views').glob('[0-9]*.py'))]:compile(p.read_text(),str(p),'exec')
