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
O=[]
D=[x['date'] for x in fred('release/dates',release_id=53,limit=1000,sort_order='asc',realtime_start='1998-01-01',realtime_end='9999-12-31').get('release_dates',[]) if '1998-08-01'<=x['date']<='2014-12-31']
for d in D:
    v=[(x['date'],x['value']) for x in fred('series/observations',series_id='GDPC1',realtime_start=d,realtime_end=d,sort_order='desc',limit=3,observation_start=str(int(d[:4])-2)+'-01-01').get('observations',[]) if x['value']!='.']
    O.append([d,v])
print(len(O),O[:3],O[-2:]);gzip.open('out_fin/gdp_old.json.gz','wt').write(json.dumps(O))
