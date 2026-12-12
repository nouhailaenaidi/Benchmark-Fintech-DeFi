import pandas as pd
import numpy as np
from src.validate_data import validate
from src.comparative_analysis import assessments,metrics
from src.gap_analysis import gaps
from src.recommendation_analysis import WEIGHTS

def test_data(): validate(); assert len(assessments())==160

def test_metrics():
 a=pd.DataFrame({'Coverage':['1','0.5','ND','NA'],'score':[1,.5,np.nan,np.nan]}); m=metrics(a); assert m.coverage==75 and m.lower==50 and round(m.upper,4)==83.3333

def test_empty(): assert np.isnan(metrics(pd.DataFrame({'Coverage':['ND'],'score':[np.nan]})).coverage)

def test_final(): assert assessments('final').score.count()==0

def test_pairs():
 g=gaps(assessments()); assert len(g)==54 and (g.n>=0).all(); assert g.loc[g.n==0,'Gap_pp'].isna().all()

def test_weights(): assert all(sum(w)==100 for w in WEIGHTS.values())
