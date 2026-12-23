import json,time,os,yfinance as yf
os.makedirs('out_fin',exist_ok=True);o={};er={}
def tr(f,k):
    for i in range(3):
        try: return f()
        except Exception as e: er[k]=repr(e)[:160];time.sleep(8*(i+1))
for t in json.load(open('fin_list.json'))['all']:
    y=yf.Ticker(t);r={}
    s=tr(lambda:y.get_shares_full(start='1996-01-01'),t+'/sh')
    if s is not None and len(s):
        s=s[~s.index.duplicated(keep='last')];r['sh']=[[i.strftime('%Y-%m-%d'),int(v)] for i,v in s.items()]
    e=tr(lambda:y.get_earnings_dates(limit=100),t+'/eps')
    if e is not None and len(e):
        r['eps']=[[i.strftime('%Y-%m-%d')]+[None if v!=v else float(v) for v in (a,b)] for i,a,b in zip(e.index,e['EPS Estimate'],e['Reported EPS'])]
    a=tr(lambda:y.income_stmt,t+'/an')
    if a is not None and a.size: r['an']={str(c.date()):{k:float(a.loc[k,c]) for k in('Total Revenue','Operating Income','Net Income') if k in a.index and a.loc[k,c]==a.loc[k,c]} for c in a.columns}
    r['cur']=(tr(lambda:y.info,t+'/inf') or {}).get('financialCurrency');o[t]=r;time.sleep(1.2)
json.dump({'d':o,'err':er},open('out_fin/yf2.json','w'));print(len(o),len(er))
