from src.comparative_analysis import load,assessments
from src.gap_analysis import common
from src.validate_data import validate

def test_documentary_review_integrity():
    validate()
    a=load('regulatory_assessment'); e=load('evidence')
    assert len(a)==160 and set(a.Assessment_ID)<=set(e.Assessment_ID)
    assert set(a.Coverage)<= {'0','0.5','1','ND','NA'}
    assert (a.loc[a.Coverage=='NA','Limitation'].str.len()>0).all()
    assert len(common(assessments()))==4
