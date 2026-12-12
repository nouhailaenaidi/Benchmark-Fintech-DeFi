import numpy as np
import pandas as pd
from src.comparative_analysis import assessments, filtered, COUNTRIES
from src.benchmark_ux import benchmark, recommendations, scenario, sensitivity, BUNDLES

def test_common_and_real_results(tmp_path):
    a=assessments(path=tmp_path/'empty.sqlite');raw,scores,common,dim,gaps=benchmark(a)
    assert raw.shape==(40,4) and len(common)==37
    assert raw.loc['D5.5','Maroc']=='ND' and raw.loc['D8.5','Maroc']=='NA'
    assert np.isnan(scores.loc['D5.5','Maroc']) and np.isnan(scores.loc['D8.5','Maroc'])
    assert np.isclose(dim.loc['Global','Maroc'],52.7027027)
    assert dim.loc['D7','Écart']==100 and dim.loc['D4','Écart']==60
    assert gaps.loc['D4.3','France']==100

def test_rec_and_scenario(tmp_path):
    a=assessments(path=tmp_path/'empty.sqlite');r=recommendations(a);assert r.iloc[0]['Réforme']=='Sandbox supervisée';assert r.iloc[0]['Points cumulés']==500
    ids=[i for b in BUNDLES for i in b[2]];assert len(ids)==len(set(ids))
    names=r['Réforme'].tolist();none=scenario(a,names,0);half=scenario(a,names,.5);full=scenario(a,names,1)
    assert none['before']==none['after'];assert none['after']<half['after']<full['after']<=full['frontier'];assert 0<=full['reduction']<=100
    assert np.isclose(scenario(a,[names[0]],.5)['after'],59.45945946)
    assert sensitivity(a).shape==(8,3)

def test_missing_and_subset(tmp_path):
    a=assessments('final',path=tmp_path/'empty.sqlite');assert benchmark(a)[2].empty;assert recommendations(a)['Points cumulés'].isna().all()
    assert np.isnan(scenario(a,[],.5)['after'])
    b=filtered(assessments(path=tmp_path/'empty.sqlite'),COUNTRIES,['D8']);assert len(benchmark(b)[2])==3 and recommendations(b).empty
