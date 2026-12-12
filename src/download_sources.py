from src.comparative_analysis import ROOT,load
import requests,hashlib,json,re
import pymupdf as fitz
from pathlib import Path
def download():
 out=[]
 for _,r in load('regulatory_inventory').iterrows():
  folder=ROOT/'references'/{'Nigéria':'Nigeria','Égypte':'Egypte'}.get(r.Country,r.Country); folder.mkdir(exist_ok=True,parents=True)
  item={'id':r.Text_ID,'url':r.Official_URL}
  try:
   response=requests.get(r.Official_URL,timeout=(8,25)); response.raise_for_status(); b=response.content; pdf=b.startswith(b'%PDF'); f=folder/(r.Text_ID+('.pdf' if pdf else '.html')); f.write_bytes(b); item.update(sha256=hashlib.sha256(b).hexdigest(),file=str(f.relative_to(ROOT)))
   if pdf:
    with fitz.open(f) as doc: f.with_suffix('.txt').write_text('\n'.join(f'PAGE {i+1}\n{p.get_text()}' for i,p in enumerate(doc)),encoding='utf-8')
  except Exception as exc: item['error']=str(exc)
  out.append(item)
 (ROOT/'references'/'download_log.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__': download()
