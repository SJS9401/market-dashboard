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
TAG=re.compile(r'<(?:br|/tr|/p|/div)[^>]*>',re.I)
def plain(s):
    s=TAG.sub('\n',s);s=re.sub(r'</t[dh]>',' | ',s,flags=re.I);s=re.sub(r'<[^>]+>','',s);s=html.unescape(s).replace('\xa0',' ');s=re.sub(r'[ \t]+',' ',s);s=re.sub(r'(\s*\|\s*)+',' | ',s);return re.sub(r'\n\s*\n+','\n',s)
os.makedirs('out_fin',exist_ok=True);O={}
for t,c in(('BB',1070235),('BIDU',1329099),('NOK',924613),('ERIC',717826),('CHKP',1015922)):
    sub=get(f'https://data.sec.gov/submissions/CIK{c:010d}.json',1);O[t]=[]
    B=[sub['filings']['recent']]+[get('https://data.sec.gov/submissions/'+f['name'],1) for f in sub['filings'].get('files',[]) if f['filingFrom']<'2012-01-01']
    for b in B:
        for fm,fd,rp,ac in zip(b['form'],b['filingDate'],b['reportDate'],b['accessionNumber']):
            if fm in('40-F','20-F','40-F/A') and '1999-01-01'<=fd<='2011-12-31':
                s=get(f'https://www.sec.gov/Archives/edgar/data/{c}/{ac}.txt')
                if not s: continue
                p='\n'.join(plain(d) for d in re.findall(r'<DOCUMENT>(.*?)</DOCUMENT>',s,re.S) if not re.search(r'<TYPE>(GRAPHIC|ZIP|EX-3[12])',d[:100]));w=[];n=0
                for h in re.finditer(r'consolidated statements? of (operations|income|earnings)|consolidated profit and loss|selected (consolidated )?financial data|income statements?|shares outstanding|outstanding shares',p,re.I):
                    if w and h.start()<w[-1][0]+3500: continue
                    q=p[max(0,h.start()-200):h.start()+3800]
                    if len(re.findall(r'\d{1,3}(?:,\d{3})+',q))>=8: w.append((h.start(),q))
                    if len(w)>=14: break
                O[t].append(dict(fm=fm,fd=fd,rp=rp,cov=p[:7000],seg=[q for _,q in w]))
    print(t,len(O[t]),flush=True)
gzip.open('out_fin/f40.json.gz','wt').write(json.dumps(O))
