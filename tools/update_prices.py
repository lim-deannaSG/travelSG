"""Six-monthly price update for Travel SG.
Usage:  pip install openpyxl
        python tools/update_prices.py Travel_Shopping_Price_Database.xlsx index.html
Reads the SG Catalogue and Overseas Prices sheets and rewrites the SHEET and ABROAD data in index.html.
Rows are only used when Baseline status = Price captured and Price basis = Displayed or Was price.
Overseas rows are used when Price status = Price captured; a row whose source link doesn't match its retailer is skipped."""
"""Read the Travel Shopping Price Database workbook -> sheet_items.json + overseas.json"""
import openpyxl,json,re,sys
from urllib.parse import urlparse
src=sys.argv[1]
wb=openpyxl.load_workbook(src,data_only=True)
H=lambda ws:[c.value for c in ws[1]]
def rows(name):
    ws=wb[name];h=H(ws)
    return [dict(zip(h,r)) for r in ws.iter_rows(min_row=2,values_only=True) if r[0]]
CAT={'Grocery & snacks':'snacks','Sunscreen':'beauty','Makeup & fragrance':'beauty','Shoes & sportswear':'fashion','Apparel & bags':'fashion','Electronics':'tech','Travel & home':'daily'}
MK=lambda s:[('GB' if m.strip()=='UK' else m.strip()) for m in (s or '').split(',') if m.strip()]
def qtytxt(q,u,p):
    if u in (None,'item','pair','set','pc') or not q: base=''
    else: base=f"{q:g}{u.replace('mL','ml')}" if isinstance(q,(int,float)) else f"{q}{u}"
    if p and p>1: base=(f"{p} x {base}" if base else f"{p}-pack")
    return base
items=[];skipped=[]
for r in rows('SG Catalogue'):
    cat=CAT.get(r['Category'])
    if not cat:
        n=r['Product and variant'] or ''
        cat='hair' if re.search(r'shampoo|conditioner|hair|treatment oil',n,re.I) else 'body' if re.search(r'body|hand cream|deodor|toothpaste|lotion',n,re.I) and not re.search(r'face|facial',n,re.I) else 'beauty'
    ok=r['Regular SGD'] is not None and r['Baseline status']=='Price captured' and r['Price basis'] in ('Displayed','Was price')
    if not ok:
        skipped.append((r['Product ID'],r['Brand'],r['Product and variant'],r['Baseline status'],r['Price basis']));continue
    pv=r['Product and variant'];qt=qtytxt(r['Qty per unit'],r['Unit'],r['Pack count'])
    if qt and qt.lower() in pv.lower(): qt=''
    name=' '.join(x for x in [r['Brand'],pv,qt] if x)
    code=r['Model or shade code']
    if code and re.sub(r'\W','',str(code).lower()) not in re.sub(r'\W','',name.lower()): name+=f" ({code})"
    items.append({'id':'x-'+str(r['Product ID']),'n':name,'cat':cat,'sg':round(float(r['Regular SGD']),2),'store':r['SG retailer'],
      'url':r['SG source URL'] or '','mk':MK(r['Markets to check']),'note':r['Matching or sourcing note'] or '','basis':r['Price basis'],
      'qty':r['Qty per unit'],'unit':r['Unit'],'pack':r['Pack count'] or 1,'brand':r['Brand'],'gtin':r['GTIN / barcode']})
ids={i['id'] for i in items}
# overseas
RET_DOM={'Watsons':'watsons','Coles':'coles','Jaya Grocer':'jayagrocer','Nike':'nike','Apple':'apple','adidas':'adidas','UNIQLO':'uniqlo','H&M':'hm.com','Sephora':'sephora','LEGO':'lego'}
ov={};flag=[]
for r in rows('Overseas Prices'):
    if r['Regular local price'] is None or r['Price status']!='Price captured': continue
    pid='x-'+str(r['Product ID']);mkt='GB' if r['Market']=='UK' else r['Market']
    url=r['Overseas source URL'] or ''
    dom=urlparse(url).netloc
    key=RET_DOM.get(r['Overseas retailer'],(r['Overseas retailer'] or '').split()[0].lower())
    if key and key.lower() not in dom.lower():
        flag.append((r['Product ID'],r['Market'],r['Overseas retailer'],url));continue
    if pid not in ids: flag.append((r['Product ID'],r['Market'],'no SG baseline in app',''));continue
    ov.setdefault(pid,{}).setdefault(mkt,[]).append({'p':float(r['Regular local price']),'basis':r['Price basis'],'m':r['Match status'],
      'q':qtytxt(r['Local qty per unit'],r['Local unit'],r['Local pack count']),'r':r['Overseas retailer'],'u':url,'note':r['Evidence or next check'] or '',
      'tax':r['Tax basis'] or ''})

html=sys.argv[2]
sheet=[{k:v for k,v in i.items() if k in ('id','n','cat','sg','store','url','mk','note','basis')} for i in items]
h=open(html,encoding='utf-8').read()
def put(name,val):
    global h
    s=h.index('const '+name+'=');e=h.index(';\n',s)
    h=h[:s]+'const '+name+'='+json.dumps(val,ensure_ascii=False).replace('</','<\\/')+h[e:]
put('SHEET',sheet);put('ABROAD',ov)
sd=wb['Start here']
for r in sd.iter_rows(values_only=True):
    if r[0]=='Research pass' and r[1] and r[3]:
        h=re.sub(r"const CHECKED='[^']*', NEXT_CHECK='[^']*'",f"const CHECKED='{r[1].day} {r[1]:%b %Y}', NEXT_CHECK='{r[3]:%b %Y}'",h)
open(html,'w',encoding='utf-8').write(h)
print('SG items',len(items),'| skipped',len(skipped),'| overseas prices',sum(len(v) for m in ov.values() for v in m.values()),'| flagged',len(flag))
for f in flag: print('  check row:',f)
