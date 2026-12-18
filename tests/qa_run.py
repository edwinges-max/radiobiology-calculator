import math, json, re, zipfile
from playwright.sync_api import sync_playwright
from docx import Document
H={}
# ---- independent hand calculations ----
bed=lambda n,d,ab: n*d*(1+d/ab)
bp,ba=bed(30,2,10),bed(5,1.8,10); dF=5*(math.sqrt(1+4*(bp-ba)/(25*10))-1)
H['first']=dict(bedP=bp,bedA=ba,d=dF*100,d_r=round(dF*100),total=(900+25*round(dF*100))/100)
nG=0.132*20/(2.67*(1+2.67/10)); H['gap_ref']=dict(n=nG,n_r=round(nG),recv=3*2.67,total=(15+round(nG))*2.67)
nL=0.53*21/(2*(1+2/10)); H['gap_lung']=dict(n=nL,n_r=round(nL))
H['gap_prost']={R:round(0.075*R/(2*(1+2/3)),4) for R in (22,23)}
bp2,ba2=bed(25,2,10),bed(5,3,10); nD=(bp2-ba2)/bed(1,2,10); H['dpf']=dict(n=nD,n_r=round(nD),total=(1500+round(nD)*200)/100)
b=bed(35,2,10)-0.9*(46-28); H['bed_rcr']=dict(bed=b,eqd2=b/1.2)
H['bed_plain']=dict(bed=bed(30,2,10),eqd2=bed(30,2,10)/1.2)
print('HAND',json.dumps(H,default=lambda x:round(x,4)))
R={}
def txt(pg,s): return pg.inner_text(s).replace('\n',' | ')
with sync_playwright() as p:
  br=p.chromium.launch(); ctx=br.new_context(accept_downloads=True); pg=ctx.new_page(); errs=[]
  pg.on('pageerror',lambda x:errs.append(str(x)))
  pg.route('**/fonts.*/**',lambda r:r.abort()); pg.goto('file://" + __import__("os").path.abspath("index.html") + "')
  for i,v in [('p-name','QA Patient'),('p-id','QA-001'),('p-dx','QA diagnosis'),('p-appr','Dr. QA Approver')]: pg.fill('#'+i,v)
  pg.dispatch_event('#p-appr','change')
  def dl(name):
    with pg.expect_download() as d: pg.click('#docx')
    d.value.save_as(f'out/{name}.docx')
  # 1 first
  pg.fill('#ab','10'); pg.fill('#k',''); pg.click('#t-first')
  R['first_app']=txt(pg,'#r-first')[:230]; R['first_rep']=txt(pg,'#page')[-520:-200]; dl('first')
  # 2 gap reference case (Breast from table)
  pg.select_option('#tissue',label='Breast'); pg.click('#t-gap')
  for i,v in [('g-r','20'),('g-d','267'),('g-np','15'),('g-na','3')]: pg.fill('#'+i,v)
  R['gap_ref_params']=[pg.input_value('#ab'),pg.input_value('#k'),pg.input_value('#src')[:40]]
  R['gap_ref_app']=txt(pg,'#r-gap')[:120]; R['gap_ref_rep']=re.search(r'Patient received.*?Gy\.',pg.inner_text('#page'),re.S).group(0).replace('\n',' ')[:400]; dl('gap')
  pg.select_option('#tissue',label='Lung'); pg.fill('#g-r','21'); pg.fill('#g-d','200'); R['gap_lung_app']=txt(pg,'#r-gap')[:80]
  pg.select_option('#tissue',label='Prostate adenocarcinoma')
  for r in ('22','23'): pg.fill('#g-r',r); R['gap_prost_'+r]=txt(pg,'#r-gap')[:60]
  pg.select_option('#tissue',label='Oral cavity'); R['gap_nok_app']=txt(pg,'#r-gap')[:80]; R['gap_nok_rep']=txt(pg,'#page')[:60]; R['docx_disabled_nok']=pg.is_disabled('#docx')
  # 3 dpf
  pg.select_option('#tissue',label='Manual entry'); pg.fill('#ab','10'); pg.click('#t-dpf')
  R['dpf_app']=txt(pg,'#r-dpf')[:200]; R['dpf_rep']=re.search(r'Patient received.*?Gy\.',pg.inner_text('#page'),re.S).group(0).replace('\n',' ')[:400]; dl('dpf')
  pg.fill('#ab','6'); pg.fill('#c-np','17'); pg.fill('#c-dp','300'); pg.fill('#c-na','29'); pg.fill('#c-da','200'); R['dpf_over_app']=txt(pg,'#r-dpf')[:160]
  # 4 bed
  pg.fill('#ab','10'); pg.fill('#k','0.9'); pg.click('#t-bed'); pg.fill('#b-n','35'); pg.fill('#b-d','200'); pg.fill('#b-t','46'); pg.fill('#b-tk','28')
  R['bed_rcr_app']=txt(pg,'#r-bed')[:200]; dl('bed')
  pg.fill('#b-n','30'); pg.fill('#b-t',''); pg.fill('#b-tk',''); R['bed_plain_app']=txt(pg,'#r-bed')[:60]
  pg.fill('#b-t','46'); R['bed_halfT']=txt(pg,'#r-bed')[:90]
  # library add + persistence; patient privacy on reload
  pg.click('details.fold summary'); pg.fill('#n-name','QA tissue'); pg.fill('#n-ab','5'); pg.fill('#n-src','QA ref'); pg.click('#n-add'); R['lib_msg']=pg.inner_text('#libmsg')
  pg.click('#t-gap'); pg.emulate_media(media='print'); pg.pdf(path='out/print.pdf',prefer_css_page_size=True,print_background=True); pg.emulate_media(media='screen')
  pg.reload(); pg.wait_for_timeout(300)
  R['after_reload']=dict(name=pg.input_value('#p-name'),id=pg.input_value('#p-id'),appr=pg.input_value('#p-appr'),tissue_saved='QA tissue' in pg.inner_html('#tissue'))
  R['errors']=errs; br.close()
for k,v in R.items(): print(k,'=>',v)
# docx checks
for n in ['first','gap','dpf','bed']:
  z=zipfile.ZipFile(f'out/{n}.docx'); bad=z.testzip(); xml=z.read('word/document.xml').decode()
  d=Document(f'out/{n}.docx'); body=' '.join(p.text for p in d.paragraphs)
  cells=[]; [cells.extend(c.text for r in t.rows for c in r.cells) for t in d.tables]
  def walk(t):
    out=[]
    for r in t.rows:
      for c in r.cells:
        out.append(c.text.strip())
        for tt in c.tables: out+=walk(tt)
    return out
  allc=[]; [allc.extend(walk(t)) for t in d.tables]
  print('DOCX',n,'zip_ok' if bad is None else bad,'placeholders' if '§' in xml else 'no_placeholders','QA Patient' in xml,'Dr. QA Approver' in xml,
        '| analysis:',re.search(r'Patient received.*?Gy\.|The schedule.*?Gy\.',body).group(0)[:60] if re.search(r'Patient received|The schedule',body) else 'NONE',
        '| figure cells:',[c for c in dict.fromkeys(allc) if c][:22])
