"""Single source for dashboard counts, independent of Streamlit."""
from src.gap_analysis import common

def dashboard_metrics(a):
    n=len(a); scored=int(a.score.count()); na=int(a.Coverage.eq('NA').sum()); nd=int(a.Coverage.eq('ND').sum()); applicable=n-na
    cm=common(a) if n else None
    return dict(total=n, numeric=scored, na=na, nd=nd, applicable=applicable,
        classified=scored+na, completeness=scored/applicable if applicable else None,
        common=int(cm.n.iloc[0]) if cm is not None and not cm.empty else 0,
        countries=a.Country.nunique(), criteria=a.Criterion_ID.nunique(),
        validated=int(a.Review_Status.eq('Validé humain').sum()))
