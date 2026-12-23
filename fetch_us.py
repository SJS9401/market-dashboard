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

for t in """VIAV CSCO QCOM INTC MSFT ORCL AMAT AMZN EBAY CIEN NTAP MSTR VRSN AKAM TXN MU NOK ERIC INTU ADBE AMGN BIIB RMBS WOLF GLW CHKP BKNG JNPR GE IBM HPQ MOT MSI T VZ LRCX KLAC TER ADI MCHP SWKS QRVO VSAT COMM INSG GSAT SIRI EXTR FFIV RHT CTSH INFY WIT ASML STM TSM UMC NVDA AMD ATVI EA TTWO SNPS CDNS PTC ADSK PAYX FISV GILD REGN VRTX INCY ILMN HUM UNH AET WMT HD LOW TGT KSS BBY GPS LULU SBUX NKE COH TPR DECK CROX MNST HANS GRMN SNDK NTES SOHU SINA CTRP TCOM BIDU NVR TOL DHI LEN PHM KBH RYL CX TIE PKX RIO BHP VALE PBR FWLT MDR JEC FLR CBI ICE NYX CME NDAQ SCHW ET ETFC LEH MER BSC GS MS C AIG FCX NUE X STLD AKS CLF BTU CNX ACI ARLP VLO TSO SUN HES XOM CVX COP OXY EOG APA DVN CHK SWN XTO NOV HAL SLB BHI RIG DO NE ESV POT MOS MON AGU CF DE CAT CMI JOYG BUCY PCP BA LMT AXON ISRG HOLX CELG GENZ MEDI IMCL SEPR ELAN BSX STJ GDT MDT DNA SGP WYE SUNW JAVA WCOM MCI LU ALU NT YHOO EMC DELL AOL TWX EXDS CMGI ICGE BRCM BRCD PMCS AMCC XLNX ALTR LLTC MXIM NVLS JDSU SEBL VRTS PSFT NXTL GMST PALM RIMM BB COMS NOVL CPWR CA TLAB ADCT GBLX LVLT Q WIN SUNE STP FSLR WFR TASR TIVO NFLX TZOO GRPN AAPL GOOGL MA V CMG WYNN LVS MGM""".split(): add(t,'old')
tick=sorted(t for t,v in U.items() if v!={'SP400'} and v!={'SP400_chg'});print(len(tick));os.makedirs('out_old',exist_ok=True);keep={};mon={}
row=lambda x,n=4:[[i.strftime('%Y%m%d')]+[round(float(v),n) for v in (r.Open,r.High,r.Low,r.Close)]+[int(r.Volume)] for i,r in zip(x.index,x.itertuples())]
I={}
for k,q in (('IXIC','^IXIC'),('GSPC','^GSPC')):
    for z in range(5):
        try: x=yf.Ticker(q).history(start='1995-06-01',end='1999-12-31',auto_adjust=False);I[k]=row(x[x.Close.notna()],2);break
        except Exception as e: print(k,e);time.sleep(60)
json.dump(I,open('out_old/index.json','w'))
def take(b):
    try: d=yf.download(b,start='1995-06-01',end='2010-01-01',auto_adjust=False,actions=False,group_by='ticker',threads=4,progress=False)
    except Exception as e: print(e);return
    for t in b:
        try: x=d[t].dropna(subset=['Close'])
        except Exception: continue
        x=x[(x.Volume>0)]
        if len(x)<60: continue
        dv=x.Close*x.Volume/1e6;mon[t]={m:round(float(v),2) for m,v in dv.groupby(x.index.strftime('%Y-%m')).mean().items()};keep[t]=x
for i in range(0,len(tick),40): take(tick[i:i+40]);time.sleep(5)
for w in (60,90):
    left=[t for t in tick if t not in keep];print('left',len(left));time.sleep(w)
    for i in range(0,len(left),40): take(left[i:i+40]);time.sleep(5)
fail=[t for t in tick if t not in keep]
rank={};best={}
for t,v in mon.items():
    for m,a in v.items():
        if m<'2008-07': rank.setdefault(m,[]).append((a,t))
for m,l in rank.items():
    for r,(a,t) in enumerate(sorted(l,reverse=True),1): best[t]=min(best.get(t,9999),r)
sel=sorted(t for t in keep if best.get(t,9999)<=100);print(len(keep),'ok',len(sel),'sel',len(fail),'fail')
row=lambda x,n=4:[[i.strftime('%Y%m%d')]+[round(float(v),n) for v in (r.Open,r.High,r.Low,r.Close)]+[int(r.Volume)] for i,r in zip(x.index,x.itertuples())]
for n in range(0,len(sel),100):
    with gzip.open(f'out_old/daily_{n//100}.json.gz','wt') as f: json.dump({t:row(keep[t]) for t in sel[n:n+100]},f,separators=(',',':'))
json.dump({'fail':fail,'best':best},open('out_old/meta.json','w'))
