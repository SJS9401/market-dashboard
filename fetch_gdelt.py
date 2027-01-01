import json,gzip,time,urllib.request,urllib.parse,os,datetime as d
K=json.load(open('news_key.json'));os.makedirs('out_fin',exist_ok=True)
Q={'AMZN':'Amazon','MU':'Micron','NVDA':'Nvidia','MSFT':'Microsoft','NFLX':'Netflix','AMAT':'"Applied Materials"','TSLA':'Tesla','AMD':'AMD','MRNA':'Moderna','ZM':'"Zoom Video"','NIO':'Nio','SHOP':'Shopify','TSM':'TSMC','XOM':'Exxon','CVX':'Chevron','OXY':'Occidental','LLY':'"Eli Lilly"','AVGO':'Broadcom','SMCI':'"Super Micro"','COIN':'Coinbase','GEV':'"GE Vernova"','SNDK':'Sandisk','LITE':'Lumentum'}
O={};bad=0;t0=time.time()
J=[(v['tier'],-x[4],k,x[0]) for k,v in K.items() for x in v['key'] if x[0]>='2017-02-01' and k.split('|')[1] in Q];J.sort();print(len(J))
for _,_,k,day in J:
    if time.time()-t0>5*3600: break
    a=d.date.fromisoformat(day);q=Q[k.split('|')[1]]+' (stock OR shares) sourcelang:english'
    u='https://api.gdeltproject.org/api/v2/doc/doc?'+urllib.parse.urlencode(dict(query=q,mode='artlist',maxrecords=40,format='json',sort='hybridrel',startdatetime=(a-d.timedelta(1)).strftime('%Y%m%d')+'200000',enddatetime=(a+d.timedelta(1)).strftime('%Y%m%d')+'120000'))
    for i in range(4):
        try:
            s=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'market-study/1.0'}),timeout=40).read().decode('utf8','ignore')
            if s.lstrip()[:1]!='{': raise ValueError(s[:80])
            O.setdefault(k,{})[day]=[[x['title'],x['domain'],x['seendate'],x['url']] for x in json.loads(s).get('articles',[])];break
        except Exception as e:
            bad+=1
            if bad<12: print(k,day,repr(e)[:150],flush=True)
            time.sleep(15*(i+1))
    time.sleep(6)
    if sum(map(len,O.values()))%50==0: print(sum(map(len,O.values())),round(time.time()-t0),bad,flush=True)
gzip.open('out_fin/gdelt.json.gz','wt').write(json.dumps(O,ensure_ascii=False))
