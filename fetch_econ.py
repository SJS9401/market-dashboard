import json,gzip,os,re,time,urllib.request,urllib.parse
KEY=os.environ['FRED_API_KEY'];os.makedirs('out_fin',exist_ok=True)
def fred(p,**a):
    a.update(api_key=KEY,file_type='json')
    for i in range(5):
        try: time.sleep(.55);return json.loads(urllib.request.urlopen('https://api.stlouisfed.org/fred/'+p+'?'+urllib.parse.urlencode(a),timeout=60).read())
        except urllib.error.HTTPError as e:
            if e.code==400: return {}
            time.sleep(8*(i+1))
        except Exception as e: time.sleep(5*(i+1))
    return {}
O={}
for name,rid,ser in (('jobs',50,('PAYEMS','UNRATE')),('cpi',10,('CPIAUCSL','CPILFESL')),('ppi',46,('PPIFIS','PPIFGS')),('pce',54,('PCEPI','PCEPILFE')),('retail',9,('RSAFS',)),('gdp',53,('A191RL1Q225SBEA',))):
    D=[x['date'] for x in fred('release/dates',release_id=rid,limit=1000,sort_order='asc',realtime_start='1998-01-01',realtime_end='9999-12-31').get('release_dates',[]) if '1998-08-01'<=x['date']<='2026-12-31']
    O[name]=[]
    for d in D:
        r=dict(d=d)
        for s in ser:
            v=[(x['date'],x['value']) for x in fred('series/observations',series_id=s,realtime_start=d,realtime_end=d,sort_order='desc',limit=14,observation_start=str(int(d[:4])-2)+'-01-01').get('observations',[]) if x['value']!='.']
            if v: r[s]=v
        O[name].append(r)
    print(name,len(D),O[name][-1:] ,flush=True)
for s in ('DFEDTAR','DFEDTARU'): O[s]=[(x['date'],x['value']) for x in fred('series/observations',series_id=s,observation_start='1998-06-01').get('observations',[])]
M=[]
def page(u):
    try: time.sleep(1);return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 market-study'}),timeout=60).read().decode('utf8','ignore')
    except Exception as e: print(u,e);return ''
for y in range(1998,2021):
    s=page(f'https://www.federalreserve.gov/monetarypolicy/fomchistorical{y}.htm')
    M+=[(y,re.sub(r'<[^>]+>|\s+',' ',x).strip()) for x in re.findall(r'<h5[^>]*>(.*?)</h5>',s,re.S)]
O['fomc_hist']=M;O['fomc_cal']=re.sub(r'<[^>]+>',' ',page('https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm'))[:60000]
print(len(M),M[:3]);gzip.open('out_fin/econ.json.gz','wt').write(json.dumps(O))
