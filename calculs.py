"""Recalcul des indices et de la priorisation à partir des CSV agrégés."""
import csv
from pathlib import Path
p=Path(__file__).parent
with (p/'dimensions.csv').open() as f: d=list(csv.DictReader(f))
for c in ['Maroc','France','Nigeria','Egypte']:
    print(c, sum(float(x[c])*float(x['Poids'])/100 for x in d))
with (p/'priorisation.csv').open() as f: r=list(csv.DictReader(f))
for x in r:
    score=sum(float(x[k])*w for k,w in zip('GITFE',[.30,.25,.20,.15,.10]))
    print(x['ID'],round(score,2))
