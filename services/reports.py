"""All exports share one snapshot; no read of precomputed outputs."""
import io, json, zipfile, html
from datetime import datetime,timezone
import pandas as pd
from src.comparative_analysis import analyze,load
from src.gap_analysis import gaps,common
from services.store import version,revision

def snapshot(a,r,mode,metadata=None):
    t=analyze(a);g=gaps(a);e=load('evidence');e=e[e.Assessment_ID.isin(a.Assessment_ID)];i=load('regulatory_inventory');cs=a.Country.unique().tolist();dims=a.Dimension_ID.unique().tolist()
    meta={'Version':'V3','Corpus':version(),'Révision audit':revision(),'Arrêté visé':'2026-12-11','Mode':mode,'Pays':', '.join(cs),'Dimensions':', '.join(dims),'Risques':', '.join(r.Risk.unique()),'Généré UTC':datetime.now(timezone.utc).isoformat(),'Méthode':'0 absence documentée; 0.5 partiel; 1 explicite; ND inconnu; NA non applicable. Bornes extrêmes; pas de classement absolu.',**(metadata or {})}
    t={'Paramètres':pd.DataFrame(meta.items(),columns=['Paramètre','Valeur']),**t,'Écarts bilatéraux':g,'Commun':common(a),'Évaluations':a.drop(columns=['score']),'Contrôles risques':r,'Référentiel':load('criteria')[load('criteria').Dimension_ID.isin(dims)]}
    if mode=='final':
        e=e[e.Assessment_ID.isin(a.loc[a.Review_Status=='Validé humain','Assessment_ID'])]
    t['Preuves corpus']=e;t['Inventaire']=i[i.Country.isin(cs)];t['Référentiels internationaux']=load('international_references')
    if mode=='exploratory':
        from src.export_results import ANALYSIS
        if set(cs)==set(['Maroc','France','Nigéria','Égypte']):t['Analyse critique']=pd.DataFrame([(h,b) for h,b in ANALYSIS if h[:2] in dims],columns=['Dimension','Analyse'])
        acts=load('activity_matrix');sbox=load('sandbox_matrix');refs=load('regulatory_recommendations');refs=refs[refs.Reference_Country.isin(cs)&refs.Moroccan_Assessment_ID.isin(a.Assessment_ID)&refs.Foreign_Assessment_ID.isin(a.Assessment_ID)]
        if set(dims)&{'D1','D2','D4','D5'}:t['Activités']=acts[acts.Country.isin(cs)];t['Exigences financières']=load('capital_examples')[lambda x:x.Country.isin(cs)]
        if 'D7' in dims:t['Sandboxes']=sbox[sbox.Country.isin(cs)]
        t['Recommandations']=refs;t['Projets']=load('proposed_reforms')[lambda x:x.Country.isin(cs)&x.Criterion_ID.isin(a.Criterion_ID)];t['Aspects transversaux']=load('transversal')[lambda x:x.Country.isin(cs)]
    return t

def excel(t):
    b=io.BytesIO()
    with pd.ExcelWriter(b,engine='xlsxwriter',engine_kwargs={'options':{'strings_to_formulas':False,'strings_to_urls':True}}) as w:
        header=w.book.add_format({'bold':True,'font_color':'white','bg_color':'#163832','text_wrap':True,'valign':'top'});wrap=w.book.add_format({'text_wrap':True,'valign':'top'});num=w.book.add_format({'num_format':'0.00','valign':'top'})
        for name,d in t.items():
            x=d.reset_index() if not isinstance(d.index,pd.RangeIndex) else d;sheet=name[:31];x.to_excel(w,sheet_name=sheet,index=False);sh=w.sheets[sheet];sh.freeze_panes(1,1);sh.autofilter(0,0,len(x),max(0,len(x.columns)-1));sh.set_row(0,32)
            for k,c in enumerate(x.columns):
                sh.write(0,k,c,header);m=x[c].astype(str).str.len().max() if len(x) else 0;sh.set_column(k,k,min(58,max(14,len(str(c))+3, min(m+2,58))),num if pd.api.types.is_numeric_dtype(x[c]) else wrap)
            for j,row in enumerate(x.astype(str).itertuples(index=False,name=None),1):sh.set_row(j,min(180,max(20,15*(1+max((len(v)//45 for v in row),default=0)))))
            if name=='Couverture globale' and len(x):
                chart=w.book.add_chart({'type':'column'});ci=x.columns.get_loc('completeness');pi=x.columns.get_loc('Country');chart.add_series({'name':'Complétude (%)','categories':[sheet,1,pi,len(x),pi],'values':[sheet,1,ci,len(x),ci],'fill':{'color':'#235347'}});chart.set_y_axis({'min':0,'max':100});chart.set_legend({'none':True});sh.insert_chart('M2',chart)
    return b.getvalue()
def html_report(t):
    parts=['<!doctype html><html lang="fr"><meta charset="utf-8"><title>Partie III | V3</title><style>body{font:15px/1.6 system-ui;color:#051F20;margin:40px auto;max-width:1400px;padding:0 28px}h1{font-size:32px}h2{border-bottom:2px solid #8EB69B;padding-bottom:6px;color:#235347}table{border-collapse:collapse;font-size:12px;width:100%}th,td{border:1px solid #D8E5DB;padding:8px;vertical-align:top;overflow-wrap:anywhere}th{background:#DAF1DE}section{overflow:auto;margin-bottom:36px}</style><h1>Partie III — Benchmarking réglementaire Fintech &amp; DeFi</h1><p>Analyse documentaire et comparative. Les évaluations proposées ne constituent pas un avis juridique.</p>']
    for n,d in t.items():parts.extend(['<h2>'+html.escape(n)+'</h2><section>',d.round(2).to_html(escape=True,na_rep='ND'),'</section>'])
    return ('\n'.join(parts)+'</html>').encode('utf-8')
def lines(t):
    # Long-form cards rather than unreadably wide tables in portrait documents.
    for n,d in t.items():
        yield ('h',n)
        x=d.reset_index() if not isinstance(d.index,pd.RangeIndex) else d
        for k,row in x.iterrows():
            yield ('p',' | '.join(f'{c}: {("ND" if pd.isna(v) else v)}' for c,v in row.items() if str(v)!=''))
def word(t):
    from docx import Document
    from docx.shared import Pt,RGBColor
    d=Document();s=d.styles['Normal'];s.font.name='Calibri';s.font.size=Pt(10);s.paragraph_format.space_after=Pt(6)
    d.add_heading('Partie III — Benchmarking international',0);d.add_paragraph('Fintech & DeFi · V3 · Analyse documentaire')
    for kind,text in lines(t):
        if kind=='h':d.add_heading(text,1)
        else:d.add_paragraph(text)
    b=io.BytesIO();d.save(b);return b.getvalue()
def pdf(t):
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer
    from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.colors import HexColor
    from xml.sax.saxutils import escape
    s=getSampleStyleSheet();s['BodyText'].fontSize=8.5;s['BodyText'].leading=12;s['Heading2'].textColor=HexColor('#235347');b=io.BytesIO();story=[Paragraph('Partie III — Benchmarking international',s['Title']),Paragraph('Fintech &amp; DeFi · V3 · Analyse documentaire',s['BodyText'])]
    for kind,text in lines(t):story.extend([Paragraph(escape(text),s['Heading2' if kind=='h' else 'BodyText']),Spacer(1,4)])
    def footer(canvas,doc):canvas.setFont('Helvetica',8);canvas.drawString(36,22,'Regulatory Intelligence | V3');canvas.drawRightString(A4[0]-36,22,str(doc.page))
    SimpleDocTemplate(b,pagesize=A4,rightMargin=38,leftMargin=38,topMargin=38,bottomMargin=38).build(story,onFirstPage=footer,onLaterPages=footer);return b.getvalue()
def figures(t):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    out={}
    for key,title in [('Matrice quantitative','Couverture par critère'),('Couverture par dimension','Couverture par dimension (%)'),('Contrôles risques','Contrôles spécifiques')]:
        if key not in t:continue
        d=t[key];d=d.pivot(index='Dimension_ID',columns='Country',values='coverage') if key=='Couverture par dimension' else d.pivot(index='Risk',columns='Country',values='Coverage') if key=='Contrôles risques' else d
        if d.empty:continue
        n=d.apply(pd.to_numeric,errors='coerce');fig,ax=plt.subplots(figsize=(8,max(3,len(d)*.28)));cmap=plt.get_cmap('cividis').copy();cmap.set_bad('#dfe5eb');hi=100 if key=='Couverture par dimension' else 1;im=ax.imshow(n,aspect='auto',vmin=0,vmax=hi,cmap=cmap);ax.set_xticks(range(len(d.columns)),d.columns);ax.set_yticks(range(len(d)),d.index);ax.set_title(title);fig.colorbar(im,ax=ax,shrink=.7)
        for j in range(len(d)):
            for k in range(len(d.columns)):
                v=n.iat[j,k];ax.text(k,j,('NA' if d.iat[j,k]=='NA' else 'ND') if pd.isna(v) else f'{v:.1f}',ha='center',va='center',fontsize=7,color='white' if pd.notna(v) and v<hi*.6 else 'black')
        fig.text(.02,.012,'Source : corpus V3 | arrêté visé 11/12/2026 | '+str(t.get('Paramètres',pd.DataFrame()).loc[lambda z:z.Paramètre=='Mode','Valeur'].iloc[0] if 'Paramètres' in t else ''),fontsize=8);fig.tight_layout(rect=[0,.04,1,1]);
        for fmt in ['png','svg']:
            b=io.BytesIO();fig.savefig(b,format=fmt,dpi=300);out[key+'.'+fmt]=b.getvalue()
        plt.close(fig)
    return out

def bundle(t,formats):
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED) as z:
        if 'Excel' in formats:z.writestr('Benchmark.xlsx',excel(t))
        if 'HTML' in formats:z.writestr('Partie_III.html',html_report(t))
        if 'Word' in formats:z.writestr('Partie_III.docx',word(t))
        if 'PDF' in formats:z.writestr('Partie_III.pdf',pdf(t))
        if 'CSV' in formats:
            for n,d in t.items():z.writestr('tables/'+n+'.csv',d.to_csv(index=True).encode('utf-8-sig'))
        if 'Figures' in formats:
            for n,v in figures(t).items():z.writestr('figures/'+n,v)
    return b.getvalue()
