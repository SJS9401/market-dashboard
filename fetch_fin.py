import requests,re,time,os
os.makedirs('out_fin',exist_ok=True)
H={'User-Agent':'SJS9401 market-dashboard research github-actions@users.noreply.github.com'}
o=''
for u in ('https://www.sec.gov/files/company_tickers.json','https://data.sec.gov/api/xbrl/companyfacts/CIK0000320193.json'):
    r=requests.get(u,headers=H,timeout=60)
    b=re.sub(r'\s+',' ',re.sub(r'<style.*?</style>|<[^>]+>',' ',r.text,flags=re.S))
    o+=f'{u} {r.status_code} {len(r.text)} {b[:1500] if r.status_code!=200 else "ok"}\n\n';time.sleep(2)
open('out_fin/diag.txt','w').write(o);print(o)
# run 2
