exec(open('fetch_40f.py').read().split("os.makedirs('out_fin'")[0])
L=json.load(open('fin_list.json'));os.makedirs('out_fin',exist_ok=True);O={};F={}
T={v['ticker'].replace('.','-'):v['cik_str'] for v in get('https://www.sec.gov/files/company_tickers.json',1).values()}
X={'GOOGL':[1288776],'ICE':[1174746],'ORCL':[777676],'RIG':[1068144]}
for t in ('XOM','CVX','OXY'):
    j=get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{T[t]:010d}.json',1)['facts'].get('us-gaap',{});F[t]=[]
    for n in ('Revenues','SalesRevenueNet','RevenueFromContractWithCustomerExcludingAssessedTax','NetIncomeLoss','NetIncomeLossAvailableToCommonStockholdersBasic'):
        for u,a in j.get(n,{}).get('units',{}).items():
            F[t]+=[[n,u,z.get('start'),z['end'],z['val'],z.get('form'),z['filed']] for z in a if z['end']>='2017-01-01']
for t in L['old']:
    O[t]=[]
    for c in ([T[t]] if t in T else [])+X.get(t,[]):
        sub=get(f'https://data.sec.gov/submissions/CIK{c:010d}.json',1)
        if not sub: continue
        B=[sub['filings']['recent']]+[get('https://data.sec.gov/submissions/'+f['name'],1) for f in sub['filings'].get('files',[]) if f['filingFrom']<'2010-01-01']
        for b in B:
            if not b: continue
            for fm,fd,rp,ac in zip(b['form'],b['filingDate'],b['reportDate'],b['accessionNumber']):
                if fm not in('10-K','10-K405','10-KT') or not '1998-06-01'<=fd<='2009-12-31': continue
                s=get(f'https://www.sec.gov/Archives/edgar/data/{c}/{ac}.txt')
                if not s: continue
                m=re.search(r'<TYPE>EX-27.*?</DOCUMENT>',s,re.S);ex=m.group(0)[:4000] if m else ''
                if not rp:
                    q=re.search(r'CONFORMED PERIOD OF REPORT:\s*(\d{8})',s);rp=q.group(1) if q else ''
                docs=re.findall(r'<DOCUMENT>(.*?)</DOCUMENT>',s[:12000000],re.S) or [s];p='\n'.join(plain(d) for i,d in enumerate(docs) if i==0 or re.search(r'<TYPE>EX-13',d[:200]));w=[];last=-9999
                for h in re.finditer(r'(selected|summary)\s+(consolidated\s+|historical\s+|annual\s+)*financial\s+(data|information|highlights)|(five|ten|eleven)[\s-]*year\s+(summary|financial|selected|review|comparison)|financial\s+(highlights|summary)|consolidated\s+statements?\s+of\s+(consolidated\s+)?(operations|income|earnings)',p,re.I):
                    if h.start()<last+3000: continue
                    q=p[max(0,h.start()-100):h.start()+6000]
                    if len(re.findall(r'\d{1,3}(?:,\d{3})+',q))>=15 and re.search(r'revenue|sales',q,re.I) and len(re.findall(r'\b(?:19|20)\d\d\b',q))>=3: w.append(q);last=h.start()
                    if len(w)>=6: break
                O[t].append(dict(fm=fm,fd=fd,rp=rp,ex=ex,seg=w))
    print(t,len(O[t]),sum(bool(x['seg']) for x in O[t]),flush=True)
gzip.open('out_fin/k10.json.gz','wt').write(json.dumps(dict(O=O,F=F)))
