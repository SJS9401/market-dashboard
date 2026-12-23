import json,gzip,os,re,time,requests,html
S=requests.Session();S.headers={'User-Agent':'SJS9401 market-dashboard '+os.environ['SEC_CONTACT'],'Accept-Encoding':'gzip, deflate'}
last=0
def get(u,js=False):
    global last
    for k in range(4):
        w=.25-(time.time()-last)
        if w>0: time.sleep(w)
        last=time.time()
        try: r=S.get(u,timeout=60)
        except Exception as e: time.sleep(3);continue
        if r.status_code==200: return r.json() if js else r.text
        if r.status_code==404: return None
        print(r.status_code,u)
        if r.status_code==403: raise SystemExit('SEC refused: '+re.sub(r'<[^>]+>',' ',r.text)[:300])
        time.sleep(15*(k+1))
L=json.load(open('fin_list.json'));os.makedirs('out_fin',exist_ok=True)
T={v['ticker'].replace('.','-'):v['cik_str'] for v in get('https://www.sec.gov/files/company_tickers.json',1).values()}
X={'GOOGL':[1288776],'AVGO':[1649338,1441634],'DIS':[1001039],'ICE':[1174746],'ORCL':[777676],'RIG':[1068144]}
KEEP=re.compile(r'^(Revenues|SalesRevenueNet|SalesRevenueGoodsNet|RevenueFromContractWithCustomer(Ex|In)cludingAssessedTax|RevenuesNetOfInterestExpense|Revenue|OperatingIncomeLoss|ProfitLossFromOperatingActivities|NetIncomeLoss|ProfitLoss|IncomeLossFromContinuingOperationsBefore.*|EntityCommonStockSharesOutstanding|CommonStockSharesOutstanding|WeightedAverageNumberOf(Diluted)?SharesOutstanding(Basic|BasicAndDiluted)?|WeightedAverageNumberOfDilutedSharesOutstanding|EarningsPerShareDiluted|OperatingExpenses|CostsAndExpenses)$')
F={};log={}
for t in L['all']:
    ck=([T[t]] if t in T else [])+X.get(t,[]);F[t]={'cik':ck,'f':[],'nm':[]}
    for c in ck:
        j=get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json',1)
        if not j: log[f'{t}/{c}']='no facts';continue
        F[t]['nm'].append(j.get('entityName'))
        for ns,d in j['facts'].items():
            for n,o in d.items():
                if KEEP.match(n):
                    for u,a in o['units'].items():
                        for z in a: F[t]['f'].append([n,u,z.get('start'),z['end'],z['val'],z.get('form'),z['filed']])
json.dump(log,open('out_fin/log.json','w'));gzip.open('out_fin/facts.json.gz','wt').write(json.dumps(F,separators=(',',':')))
print('facts',sum(bool(v['f']) for v in F.values()),log)
TAG=re.compile(r'<(?:br|/tr|/p|/div)[^>]*>',re.I)
def plain(s):
    if '<html' in s[:200000].lower() or '<table' in s[:200000].lower(): s=TAG.sub('\n',s);s=re.sub(r'</t[dh]>',' | ',s,flags=re.I);s=re.sub(r'<[^>]+>','',s);s=html.unescape(s)
    s=s.replace('\xa0',' ');s=re.sub(r'[ \t]+',' ',s);s=re.sub(r'(\s*\|\s*)+',' | ',s) if '|' in s else s;return re.sub(r'\n\s*\n+','\n',s)
O={}
for t in L['old']:
    O[t]=[]
    for c in F[t]['cik']:
        sub=get(f'https://data.sec.gov/submissions/CIK{c:010d}.json',1)
        if not sub: continue
        F[t]['nm'].append([c,sub.get('name'),[n['name'] for n in sub.get('formerNames',[])]])
        B=[sub['filings']['recent']]+[get('https://data.sec.gov/submissions/'+f['name'],1) for f in sub['filings'].get('files',[]) if f['filingFrom']<'2010-01-01']
        for b in B:
            if not b: continue
            for fm,fd,rp,ac in zip(b['form'],b['filingDate'],b['reportDate'],b['accessionNumber']):
                if fm in('10-Q','10-Q405','10-K','10-K405','20-F') and '1997-01-01'<=fd<='2010-03-31':
                    s=get(f'https://www.sec.gov/Archives/edgar/data/{c}/{ac}.txt')
                    if not s: continue
                    m=re.search(r'<TYPE>EX-27.*?</DOCUMENT>',s,re.S);ex=m.group(0)[:4000] if m else ''
                    if not rp:
                        q=re.search(r'CONFORMED PERIOD OF REPORT:\s*(\d{8})',s);rp=q.group(1) if q else ''
                    docs=re.findall(r'<DOCUMENT>(.*?)</DOCUMENT>',s[:6000000],re.S);p=plain(docs[0]) if docs else plain(s[:3000000])
                    if fm.startswith('10-K') and len(docs)>1:
                        for d in docs[1:]:
                            if re.search(r'<TYPE>EX-13',d[:200]): p+='\n#EX13\n'+plain(d)
                    cov=p[:9000];w=[]
                    for h in re.finditer(r'(three|3) months ended|quarter(s|ly)? ended|thirteen weeks|thirteen-week',p,re.I):
                        if w and h.start()<w[-1]+5000: continue
                        seg=p[max(0,h.start()-300):h.start()+5000]
                        if re.search(r'revenue|sales',seg,re.I) and re.search(r'operating income|income from operations|net income|operating (profit|loss)|loss from operations|income \(loss\)',seg,re.I): w.append(h.start())
                        if len(w)>=3: break
                    O[t].append(dict(fm=fm,fd=fd,rp=rp,ac=ac,ex=ex,cov=cov,seg=[p[max(0,a-300):a+5000] for a in w]))
    print(t,len(O[t]),flush=True)
    gzip.open('out_fin/old.json.gz','wt').write(json.dumps(O))
gzip.open('out_fin/old.json.gz','wt').write(json.dumps(O))
gzip.open('out_fin/facts.json.gz','wt').write(json.dumps(F,separators=(',',':')))
