exec(open('fetch_40f.py').read().split("os.makedirs('out_fin'")[0]);os.makedirs('out_fin',exist_ok=True)
K=json.load(open('news_key2.json'));W={}
for k,v in K.items(): W.setdefault(k.split('|')[1],[]).append((v['a'],v['b']))
T={v['ticker'].replace('.','-'):v['cik_str'] for v in get('https://www.sec.gov/files/company_tickers.json',1).values()}
X={'GOOGL':[1288776],'ORCL':[777676],'XOM':[34088]};O={};n=0
for t,ws in W.items():
    O[t]=[]
    for c in ([T[t]] if t in T else [])+X.get(t,[]):
        sub=get(f'https://data.sec.gov/submissions/CIK{c:010d}.json',1)
        if not sub: continue
        for b in [sub['filings']['recent']]+[get('https://data.sec.gov/submissions/'+f['name'],1) for f in sub['filings'].get('files',[]) if any(f['filingFrom']<=z and f['filingTo']>=a for a,z in ws)]:
            if not b: continue
            for fm,fd,rp,ac,at,it,doc in zip(b['form'],b['filingDate'],b['reportDate'],b['accessionNumber'],b['acceptanceDateTime'],b.get('items') or ['']*9**6,b['primaryDocument']):
                if fm not in('8-K','8-K/A','6-K','10-Q','10-K','10-K405','20-F','40-F') or not any(a<=fd<=z for a,z in ws): continue
                r=dict(fm=fm,fd=fd,rp=rp,at=at,it=it,u=f'https://www.sec.gov/Archives/edgar/data/{c}/{ac.replace("-","")}/{doc or ac+".txt"}',tx='')
                if fm[0] in '86':
                    s=get(f'https://www.sec.gov/Archives/edgar/data/{c}/{ac}.txt');n+=1
                    if s:
                        D=re.findall(r'<DOCUMENT>(.*?)</DOCUMENT>',s[:6000000],re.S) or [s]
                        e=next((d for d in D if re.search(r'<TYPE>EX-99',d[:200])),None)
                        r['tx']=re.sub(r'\s+',' ',plain(e or D[0]))[:900 if e else 1800];r['ex']=bool(e)
                O[t].append(r)
    print(t,len(O[t]),n,flush=True)
gzip.open('out_fin/news8k_b.json.gz','wt').write(json.dumps(O,ensure_ascii=False))
# 재실행
