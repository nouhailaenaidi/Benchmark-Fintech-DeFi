import pandas as pd
def simulate(a,changes,permit_nd=False):
    """Only user-entered counterfactuals; overlap uses maximum, not addition."""
    z=a.copy();z['Base_Coverage']=z.Coverage
    for cid,score in changes.items():
        mask=(z.Country=='Maroc')&(z.Criterion_ID==cid)&(z.Coverage!='NA')
        if score not in (0,.5,1):raise ValueError('Score hypothétique non admissible')
        for idx in z.index[mask]:
            old=z.loc[idx,'score'];
            if pd.isna(old) and not permit_nd:continue
            z.loc[idx,'Coverage']=str(max(float(old) if pd.notna(old) else 0.,score)).removesuffix('.0');z.loc[idx,'score']=max(float(old) if pd.notna(old) else 0.,score)
    return z
