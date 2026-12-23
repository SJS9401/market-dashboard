import io,json,gzip,os,re,time,requests,pandas as pd,yfinance as yf
H={'User-Agent':'Mozilla/5.0 (research; github actions)'}
U={};former={}
def tab(u): return pd.read_html(io.StringIO(requests.get(u,headers=H,timeout=30).text))
def add(t,src):
    t=str(t).strip().upper().replace('.','-')
    if re.fullmatch(r'[A-Z]{1,5}(-[A-Z])?',t): U.setdefault(t,set()).add(src)
for name,u in {'SP500':'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies','NDX':'https://en.wikipedia.org/wiki/Nasdaq-100','SP400':'https://en.wikipedia.org/wiki/List_of_S%26P_400_companies'}.items():
    try:
        for d in tab(u):
            d.columns=['_'.join(map(str,c)) if isinstance(c,tuple) else str(c) for c in d.columns]
            for c in d.columns:
                if re.search(r'Symbol|Ticker',c):
                    for t in d[c].dropna(): add(t,name+('_chg' if re.search('Added|Removed',c) else ''))
    except Exception as e: print('ERR',name,e)
M='''AAPL MSFT GOOGL AMZN META NFLX NVDA AVGO AMD MU TSLA INTC CSCO QCOM TXN ORCL CRM ADBE NOW IBM BB BIDU BABA JD PDD NTES SINA SOHU WYNN LVS MGM FSLR ENPH SEDG SPWR SUNE JKS TSL STP YGE ISRG GILD BIIB CELG REGN VRTX ALXN AMGN ILMN MRNA BNTX NVAX PFE LLY NVO VKTX CMG LULU DECK CROX UA GMCR KORS FOSL TPX ULTA PCLN BKNG EXPE TRIP PRLB DDD SSYS FFIV RVBD APKT ARUN NTAP VMW RHT CTXS SNDK STX WDC OCZ LNKD TWTR YELP Z ZG P PANW FEYE SPLK DATA WDAY SHOP SQ XYZ PYPL ROKU TTD TWLO OKTA CRWD ZS NET DDOG SNOW MDB ZM DOCU PTON TDOC ETSY FVRR SE MELI UBER LYFT ABNB DASH COIN HOOD RIVN LCID NIO XPEV LI PLUG FCEL BE BLNK QS SPCE DKNG PENN AFRM UPST SOFI PLTR U RBLX AI PATH GME AMC BBBY MSTR MARA RIOT CLSK HUT IREN CORZ CIFR WULF APLD CRWV NBIS SMCI VRT DELL HPE ANET ARM ASML TSM LRCX AMAT KLAC MRVL COHR LITE CIEN AAOI CRDO ALAB AXON APP CVNA CAVA RDDT DUOL HIMS IONQ RGTI QBTS QUBT RKLB ASTS LUNR ACHR JOBY OKLO SMR NNE LEU CCJ CEG VST TLN GEV GE ETN PWR BWXT FCX X CLF NUE AA MOS POT CF AGU MON FLR JOYG BUCY CAT DE RIG DO SLB HAL HOS CHK EOG PXD OXY XOM CVX DVN APA MRO ANR WLT BTU ACI ICE CME NYX MA V GS MS JPM BAC C WFC AIG LEH BSC MER FNM FRE ETFC NOK MOT ERIC PALM RIMM GRMN CROX HANS MNST DNDN HGSI VVUS ARNA AMRN AVXL SAVA SNAP PINS SPOT GPRO FIT MBLY AMBA SWKS QRVO CRUS OCLR ACIA NTNX PSTG TWLO SGML ALB SQM MP LAC CELH ELF ONON BIRK SKX NKE SBUX HD LOW COST WMT TGT DIS CMCSA PYPL FISV INTU ADSK TEAM VEEV HUBS MNDY DT ESTC GTLB CFLT S CYBR FTNT CHKP TENB RBRK SNX KLIC UCTT AEHR ACLS ONTO CAMT NVTS WOLF CREE ON STM MPWR MCHP ADI TER ENTG FORM ASTR TEM CRCL FIG BMNR SBET CRML USAR UUUU NVMI SNDK SPCX SKHY ANT CBRS KLAR OUST SERV RGC TTWO EA ATVI ZNGA YHOO EBAY GRPN DANG YOKU QIHU VIPS ATHM MOMO WB HTZ CAR AAL UAL DAL LUV BA CCL RCL NCLH LMT RTX NOC GD HWM RCAT KTOS AVAV ONDS UNH HUM CVS JNJ MRK ABBV BMY AZN GSK SNY VRTX EXAS TMO DHR DXCM PODD ALGN IDXX'''.split()
for t in M: add(t,'manual')
tick=sorted(U);print(len(tick),'tickers')
os.makedirs('out',exist_ok=True);mon={};fail=[];keep={}
for i in range(0,len(tick),60):
    b=tick[i:i+60]
    for k in range(3):
        try:
            d=yf.download(b,start='2006-12-01',auto_adjust=False,actions=False,group_by='ticker',threads=True,progress=False);break
        except Exception as e: print(e);time.sleep(20)
    for t in b:
        try: x=d[t].dropna(subset=['Close'])
        except Exception: fail.append(t);continue
        if len(x)<20: fail.append(t);continue
        dv=(x['Close']*x['Volume'])/1e6
        g=dv.groupby(x.index.strftime('%Y-%m'))
        mon[t]={m:round(float(v),1) for m,v in g.mean().items()}
        keep[t]=x
    time.sleep(2)
rank={}
for t,v in mon.items():
    for m,a in v.items(): rank.setdefault(m,[]).append((a,t))
best={}
for m,l in rank.items():
    for r,(a,t) in enumerate(sorted(l,reverse=True),1): best[t]=min(best.get(t,9999),r)
sel=[t for t in keep if best[t]<=90 or 'manual' in U[t] and best[t]<=200]
print(len(keep),'ok',len(sel),'daily',len(fail),'fail')
P={}
for t in sel:
    x=keep[t];P[t]=[[i.strftime('%Y%m%d')]+[round(float(v),4 if v<20 else 2) for v in (r.Open,r.High,r.Low,r.Close)]+[int(r.Volume)] for i,r in zip(x.index,x.itertuples())]
ks=sorted(P);n=0
for i in range(0,len(ks),100):
    with gzip.open(f'out/daily_{n}.json.gz','wt') as f: json.dump({t:P[t] for t in ks[i:i+100]},f,separators=(',',':'))
    n+=1
with gzip.open('out/monthly_dv.json.gz','wt') as f: json.dump(mon,f)
json.dump({'src':{t:sorted(s) for t,s in U.items()},'fail':fail,'best':best},open('out/meta.json','w'))
# rerun 1
