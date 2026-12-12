from services.store import connect,DB,ROOT
import re
import pandas as pd

def rebuild(path=DB):
    from src.comparative_analysis import load
    import pymupdf
    with connect(path) as c:
        c.execute('DROP TABLE IF EXISTS legal_fts');c.execute("CREATE VIRTUAL TABLE legal_fts USING fts5(text_id UNINDEXED, page UNINDEXED, body, tokenize='unicode61 remove_diacritics 2')")
        for r in load('regulatory_inventory').itertuples():c.execute('INSERT INTO legal_fts VALUES (?,?,?)',(r.Text_ID,'Notice',f'{r.Legal_Reference} {r.Title} {r.Scope} {r.Authority} {r.Legal_Status}'))
        for r in load('evidence').itertuples():c.execute('INSERT INTO legal_fts VALUES (?,?,?)',(r.Text_ID,'Résumé '+str(r.Article),str(r.French_Summary)))
        errors=[]
        for f in (ROOT/'references').rglob('*.pdf'):
            try:
                with pymupdf.open(f) as d:
                    for k,p in enumerate(d):c.execute('INSERT INTO legal_fts VALUES (?,?,?)',(f.stem,str(k+1),p.get_text()))
            except Exception as ex:errors.append(f'{f.name}: {ex}')
        return errors

def search(query,path=DB):
    words=re.findall(r'[^\W_]+',query,flags=re.UNICODE)
    if not words:return pd.DataFrame(columns=['text_id','page','body'])
    with connect(path) as c:
        if not c.execute("SELECT name FROM sqlite_master WHERE name='legal_fts'").fetchone():rebuild(path)
        return pd.read_sql_query('SELECT text_id,page,substr(body,1,1200) AS body FROM legal_fts WHERE legal_fts MATCH ? LIMIT 100',c,params=[' AND '.join('"'+w+'"*' for w in words)])
