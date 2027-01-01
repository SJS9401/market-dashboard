src=open('fetch_10k.py').read();exec(open('fetch_40f.py').read().split("os.makedirs('out_fin'")[0]);os.makedirs('out_fin',exist_ok=True)
PAT=re.search(r"re\.finditer\((r'\(selected.*?'),p,re\.I\)",src,re.S)[1];PAT=eval(PAT)
O={};F={};Q={}
for t,c,z in(('XOM',34088,'2009-12-31'),('FCX',831259,'2013-03-31'),('VLO',1035002,'2017-03-31')):
    j=get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json',1)['facts'].get('us-gaap',{});F[t]=[]
    for n,o in j.items():
        if re.search(r'Revenue|^Sales|^(NetIncomeLoss|ProfitLoss|OperatingIncomeLoss)$',n) and not re.search(r'Tax(es)?$|Percent|Deferred|Cost|Increase|Other|Proceeds|Interest|Related|Maturit|Excise',n.replace('ExcludingAssessedTax','').replace('IncludingAssessedTax','')):
            for u,a in o['units'].items(): F[t]+=[[n,u,x.get('start'),x['end'],x['val'],x.get('form'),x['filed']] for x in a if x.get('start')]
    O[t]=[];Q[t]=[];sub=get(f'https://data.sec.gov/submissions/CIK{c:010d}.json',1)
    for b in [sub['filings']['recent']]+[get('https://data.sec.gov/submissions/'+f['name'],1) for f in sub['filings'].get('files',[]) if f['filingFrom']<'2017-06-01']:
        for fm,fd,rp,ac in zip(b['form'],b['filingDate'],b['reportDate'],b['accessionNumber']):
            k10=fm in('10-K','10-K405') and '2003-01-01'<=fd<=z;q10=t=='XOM' and fm=='10-Q' and '2003-01-01'<=fd<='2010-03-31'
            if not(k10 or q10): continue
            s=get(f'https://www.sec.gov/Archives/edgar/data/{c}/{ac}.txt')
            if not s: continue
            docs=re.findall(r'<DOCUMENT>(.*?)</DOCUMENT>',s[:15000000],re.S) or [s];p='\n'.join(plain(d) for i,d in enumerate(docs) if i==0 or re.search(r'<TYPE>EX-13',d[:200]));w=[];last=-9999
            if k10:
                for h in re.finditer(PAT,p,re.I):
                    if h.start()<last+3000: continue
                    q=p[max(0,h.start()-100):h.start()+6000]
                    if len(re.findall(r'\d{1,3}(?:,\d{3})+',q))>=15 and re.search(r'revenue|sales',q,re.I) and len(re.findall(r'\b(?:19|20)\d\d\b',q))>=3: w.append(q);last=h.start()
                    if len(w)>=8: break
                O[t].append(dict(fm=fm,fd=fd,rp=rp,ex='',seg=w))
            else:
                for h in re.finditer(r'(three|3) months ended',p,re.I):
                    if w and h.start()<last+5000: continue
                    g=p[max(0,h.start()-300):h.start()+5000]
                    if re.search(r'revenue',g,re.I) and re.search(r'net income',g,re.I): w.append(g);last=h.start()
                    if len(w)>=3: break
                Q[t].append(dict(fm=fm,fd=fd,rp=rp,ex='',cov=p[:9000],seg=w))
    print(t,len(O[t]),len(Q[t]),len(F[t]),flush=True)
gzip.open('out_fin/k10b.json.gz','wt').write(json.dumps(dict(O=O,F=F,Q=Q)))
