"""Local append-only review log. No CSV mutation."""
import sqlite3, json, hashlib
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/'database'/'regulatory.sqlite'
def connect(path=DB):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(path,timeout=10)
    c.execute('CREATE TABLE IF NOT EXISTS reviews(id INTEGER PRIMARY KEY, target TEXT NOT NULL, action TEXT NOT NULL, score TEXT, reason TEXT NOT NULL, evidence TEXT, reviewer TEXT NOT NULL, comment TEXT, created TEXT NOT NULL, baseline TEXT NOT NULL)')
    c.execute('CREATE TABLE IF NOT EXISTS scenarios(name TEXT PRIMARY KEY, payload TEXT NOT NULL, updated TEXT NOT NULL)')
    c.commit();return c
def version():
    h=hashlib.sha256()
    for p in sorted((ROOT/'data').glob('*.csv')):h.update(p.name.encode());h.update(p.read_bytes())
    return h.hexdigest()[:16]
def history(path=DB):
    import pandas as pd
    with connect(path) as c:return pd.read_sql_query('SELECT * FROM reviews ORDER BY id',c)
def revision(path=DB):
    with connect(path) as c:return c.execute('SELECT COALESCE(MAX(id),0) FROM reviews').fetchone()[0]
def review(target,score,reason,evidence,reviewer,comment='',action='validate',path=DB,baseline=None):
    if action not in ('validate','revoke') or not all(str(x).strip() for x in (target,reason,reviewer)):raise ValueError('Identifiant, justification et validateur obligatoires.')
    if action=='validate' and (score not in ('0','0.5','1','ND','NA') or not str(evidence).strip()):raise ValueError('Score admissible et preuve/recherche documentée obligatoires.')
    with connect(path) as c:
        if action=='revoke' and not c.execute("SELECT id FROM reviews WHERE target=? AND action='validate'",(target,)).fetchone():raise ValueError('Aucune validation à révoquer.')
        c.execute('INSERT INTO reviews(target,action,score,reason,evidence,reviewer,comment,created,baseline) VALUES (?,?,?,?,?,?,?,?,?)',(target,action,score,reason,evidence,reviewer,comment,datetime.now(timezone.utc).isoformat(),baseline or version()))
def active(path=DB,baseline=None):
    h=history(path);return h.loc[(h.id.isin(h.groupby('target').id.max())) & (h.action=='validate') & (h.baseline==(baseline or version()))]
def save_scenario(name,payload,path=DB):
    if not name.strip():raise ValueError('Nom obligatoire')
    with connect(path) as c:c.execute('INSERT OR REPLACE INTO scenarios VALUES (?,?,?)',(name,json.dumps(payload,ensure_ascii=False,allow_nan=False),datetime.now(timezone.utc).isoformat()))
def scenarios(path=DB):
    with connect(path) as c:return {n:json.loads(p) for n,p in c.execute('SELECT name,payload FROM scenarios ORDER BY name')}
def overlay(a,key,mode='exploratory',path=DB):
    a=a.copy(); a['Original_Coverage']=a.Coverage; a['Human_Evidence']='';a['Human_Reason']='';a['Human_Reviewer']='';a['Human_Date']='';a['Review_Status']='Proposé IA'
    for r in active(path).itertuples():
        mask=a[key]==r.target
        a.loc[mask,['Coverage','Review_Status','Human_Evidence','Human_Reason','Human_Reviewer','Human_Date']]=[r.score,'Validé humain',r.evidence,r.reason,r.reviewer,r.created]
        if 'Legal_Provision' in a:a.loc[mask,'Legal_Provision']=r.reason
        if 'Evidence' in a:a.loc[mask,'Evidence']=r.reason+' | '+r.evidence
    if mode=='final':
        mask=a.Review_Status!='Validé humain';a.loc[mask,['Coverage','Original_Coverage']]='ND'
        for col in ['Legal_Provision','Evidence_Summary','Legal_Approach','Operational_Status','Evidence','Confidence_Level','Limitation','Research_Notes']:
            if col in a:a.loc[mask,col]='Non validé humainement'
    return a
