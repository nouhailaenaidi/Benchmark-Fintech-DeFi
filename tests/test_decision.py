from src.decision import optimize,priority,WEIGHTS
from src.comparative_analysis import load
import pytest

def test_portfolio():
    assert optimize([('A',3,7),('B',2,6),('C',2,5)],4)==(['B','C'],4,11)
    assert optimize([('A',3,7)],2)==([],0,0)
def test_priority():
    assert priority([5,5,5,5],WEIGHTS['Référence'])==100
    assert priority([0,0,0,0],WEIGHTS['Référence'])==0
    with pytest.raises(ValueError):priority([6,0,0,0],WEIGHTS['Référence'])
def test_risk_links():
    r=load('risk_controls');i=load('regulatory_inventory');assert len(r)==36 and not r.duplicated(['Country','Risk_ID']).any();assert set(r.loc[r.Coverage!='ND','Text_ID'])<=set(i.Text_ID)
def test_recommendation_links():
    r=load('regulatory_recommendations'); a=load('regulatory_assessment'); assert set(r.Moroccan_Assessment_ID)<=set(a.Assessment_ID);assert set(r.Foreign_Assessment_ID)<=set(a.Assessment_ID)
