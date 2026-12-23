#!/usr/bin/env python3
"""미국 주도주 탭 데이터 생성 (2026-12-23 신설) → data/us_leaders/index.json + {티커}.json
입력: us-leaders-data 브랜치 out/daily_*.json.gz (Yahoo 일봉, 분할 반영)을 푼 폴더.  실행: python scripts/build_us_leaders.py <out 폴더>
기준(뽑기 전에 고정): 200일선 위 · 60>120 정배열 · 200일선 20일 전보다 상승인 날만 셈. 그날들의 거래대금(20일 평균) 순위 중앙값 15위 이내 Tier 1, 16~80위 Tier 2
구간: 사이클 안에서 조건을 채우고 거래대금 80위 안에 처음 든 날 → 그 뒤 최고 종가 (최고점은 지나고 나서 아는 값)
종목 PT: 지수 PT와 같은 IBD 규칙을 종목 일봉에 적용"""
import json,gzip,glob,sys,os
import pandas as pd
SRC=sys.argv[1];ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');OUT=os.path.join(ROOT,'data','us_leaders');os.makedirs(OUT,exist_ok=True)
CY=[('c0','2008 하락장 속 마지막 랠리','원자재 · 태양광 · 스마트폰','2008-03-10','2008-06-05'),
('c1','2009~2011 금융위기 회복','아이폰 · 중국 소비 · 원자재','2009-03-09','2011-04-29'),
('c2','2011~2015 모바일 · SNS','SNS · 전기차 · 바이오','2011-10-03','2015-07-20'),
('c3','2016~2018 클라우드 · GPU','클라우드 · 데이터센터 · 스트리밍','2016-02-11','2018-08-29'),
('c4','2019~2020 반도체 회복','CPU 점유율 · 5G · 소프트웨어','2018-12-24','2020-02-19'),
('c5','2020~2021 코로나 유동성','전기차 · 비대면 · 백신','2020-03-23','2021-11-19'),
('c6','2023~2024 생성형 AI','GPU · AI 서버 · 비트코인','2022-12-28','2024-12-16'),
('c7','2025~2026 AI 인프라 · 메모리','AI 소프트웨어 · 메모리 · 광통신 · 전력','2025-04-08','2026-10-06')]
# (티커, 이름, 성격 E=실적 T=테마 ?=미확인, 재료)
L={'c0':[('BB','블랙베리(RIMM)','E','스마트폰 보급 초기'),('FSLR','퍼스트솔라','E','고유가 · 태양광 보조금'),('MOS','모자이크','E','비료 가격 급등')],
'c1':[('AAPL','애플','E','아이폰'),('AMZN','아마존','E','전자상거래 · 킨들'),('BIDU','바이두','E','중국 검색 독점(구글 철수)'),('NFLX','넷플릭스','E','DVD에서 스트리밍으로'),('BKNG','프라이스라인(부킹)','E','온라인 여행'),('LVS','라스베이거스 샌즈','E','마카오 카지노'),('FCX','프리포트맥모란','E','구리 가격'),('F','포드','E','구조조정 뒤 실적 회복')],
'c2':[('AAPL','애플','E','아이폰 4S · 5'),('META','페이스북(메타)','E','모바일 광고 전환'),('TSLA','테슬라','E','모델 S · 첫 흑자'),('NFLX','넷플릭스','E','오리지널 콘텐츠 · 구독자'),('GILD','길리어드','E','C형 간염 치료제'),('MU','마이크론','E','메모리 업계 통합 · D램 가격'),('BIDU','바이두','E','모바일 검색'),('AMZN','아마존','E','AWS 실적 첫 공개(2015)')],
'c3':[('NVDA','엔비디아','E','게임 · 데이터센터 GPU'),('AMZN','아마존','E','AWS'),('NFLX','넷플릭스','E','해외 구독자'),('BABA','알리바바','E','중국 전자상거래 · 클라우드'),('MU','마이크론','E','서버 D램 호황'),('AMD','AMD','E','라이젠 · 에픽 점유율'),('XYZ','스퀘어(블록)','E','결제 · 캐시앱'),('PYPL','페이팔','E','모바일 결제'),('BA','보잉','E','항공기 수주')],
'c4':[('AMD','AMD','E','7나노 CPU'),('AAPL','애플','E','서비스 · 에어팟'),('NVDA','엔비디아','E','데이터센터 회복'),('TSLA','테슬라','E','상하이 공장 · 흑자 전환'),('SHOP','쇼피파이','E','온라인 쇼핑몰 구축'),('TWLO','트윌리오','E','클라우드 소프트웨어')],
'c5':[('TSLA','테슬라','E','전기차 보급 · S&P500 편입'),('NVDA','엔비디아','E','게임 · 데이터센터'),('AMD','AMD','E','CPU 점유율'),('AAPL','애플','E','5G 아이폰'),('ZM','줌','E','재택근무'),('MRNA','모더나','E','코로나 백신'),('SHOP','쇼피파이','E','온라인 전환'),('XYZ','스퀘어(블록)','E','캐시앱 · 비트코인'),('PYPL','페이팔','E','온라인 결제'),('SNAP','스냅','E','디지털 광고'),('NIO','니오','T','중국 전기차'),('UPST','업스타트','E','AI 대출 심사'),('AFRM','어펌','T','후불 결제'),('GME','게임스톱','T','밈 주식'),('AMC','AMC','T','밈 주식')],
'c6':[('NVDA','엔비디아','E','AI GPU'),('META','메타','E','비용 절감 · 광고 회복'),('AVGO','브로드컴','E','AI 맞춤형 칩'),('SMCI','슈퍼마이크로','E','AI 서버'),('PLTR','팔란티어','E','AI 플랫폼'),('AMD','AMD','E','AI GPU 기대'),('TSLA','테슬라','T','트럼프 당선 · 자율주행'),('COIN','코인베이스','E','비트코인 ETF'),('MSTR','스트래티지','T','비트코인 보유'),('ARM','ARM','E','AI 설계 · 신규 상장'),('CRWD','크라우드스트라이크','E','보안'),('LLY','일라이릴리','E','비만 치료제')],
'c7':[('PLTR','팔란티어','E','AI 플랫폼 · 정부 계약'),('MU','마이크론','E','HBM · 메모리 가격'),('SNDK','샌디스크','E','낸드 가격 · 분사 상장'),('INTC','인텔','E','정부 지분 · 파운드리 회복'),('AMD','AMD','E','AI GPU 대형 계약'),('GOOGL','알파벳','E','제미나이 · 자체 칩'),('AVGO','브로드컴','E','AI 맞춤형 칩'),('NVDA','엔비디아','E','AI GPU'),('HOOD','로빈후드','E','개인 거래 · 가상자산'),('APP','앱러빈','E','AI 광고'),('TSLA','테슬라','T','로보택시'),('MRVL','마벨','E','AI 네트워크 칩'),('LRCX','램리서치','E','메모리 장비'),('WDC','웨스턴디지털','E','데이터센터 저장장치'),('GEV','GE버노바','E','전력 설비'),('LITE','루멘텀','E','광통신'),('BE','블룸에너지','E','데이터센터 전력'),('OKLO','오클로','T','소형 원전'),('RKLB','로켓랩','T','우주'),('MRNA','모더나','?','재료 미확인')]}
D={}
for f in sorted(glob.glob(SRC+'/daily_*.json.gz')): D.update(json.load(gzip.open(f)))
for x in('GOOG','NWS','FOX'): D.pop(x,None)
ix=lambda r:pd.to_datetime([x[0] for x in r])
C=pd.DataFrame({t:pd.Series([x[4] for x in r],ix(r)) for t,r in D.items()});V=pd.DataFrame({t:pd.Series([x[4]*x[5]/1e6 for x in r],ix(r)) for t,r in D.items()})
R=V.rolling(20,min_periods=10).mean().rank(axis=1,ascending=False);S200=C.rolling(200,min_periods=100).mean()
OK=(C>S200)&(C.rolling(60,min_periods=50).mean()>C.rolling(120,min_periods=90).mean())&(S200>S200.shift(20))
NQ={x[0]:x[4] for x in json.load(open(os.path.join(ROOT,'data','market_timing_ohlc.json')))['data']['IXIC']}
ds=lambda t:t.strftime('%Y-%m-%d')
def pt(r):
    c=pd.Series([x[4] for x in r]);lo=[x[3] for x in r];e=c.ewm(span=21,adjust=False).mean();s=c.rolling(50).mean();out=[];on=False;a=b=0
    for i in range(50,len(r)):
        a=a+1 if lo[i]>e[i] else 0;b=b+1 if e[i]>s[i] else 0
        if not on and a>=10 and b>=5 and s[i]>s[i-1] and c[i]>c[i-1]: on=True;st=i
        elif on and e[i]<s[i]: on=False;out.append((st,i))
    if on: out.append((st,len(r)-1))
    return out
used={};cyc=[]
for cid,nm,sub,a,b in CY:
    end=pd.Timestamp(b)+pd.Timedelta(days=60);row=[]
    for t,name,kind,why in L[cid]:
        c=C[t].dropna();w=c[(c.index>=a)&(c.index<=end)];o=(OK[t]&(R[t]<=80)).reindex(w.index);o=o[o.astype(bool)]
        # 신규 상장주는 200일선이 없으므로 100일선이 생기는 날부터
        if len(o)<10: print('제외',cid,t,len(o));continue
        st=o.index[0];pk=w[w.index>=st].idxmax();seg=OK[t].reindex(w[(w.index>=st)&(w.index<=pk)].index);d=seg[seg.astype(bool)].index
        rk=float(R[t].reindex(d).median());low=w[w.index<=st].idxmin()
        if rk>80: print('순위 밖',cid,t,rk);continue
        r=D[t];used[t]=r;D8=[x[0] for x in r];P=[]
        for i,j in pt(r):
            if D8[j]>=ds(st).replace('-','') and D8[i]<=ds(pk).replace('-',''): P.append([D8[i],D8[j],round((r[j][4]/r[i][4]-1)*100,1),round((max(x[4] for x in r[i:j+1])/r[i][4]-1)*100,1),j-i+1])
        fmt=lambda s:s[:4]+'-'+s[4:6]+'-'+s[6:]
        row.append(dict(t=t,n=name,k=kind,w=why,tier=1 if rk<=15 else 2,rank=round(rk),s=ds(st),p=ds(pk),low=ds(low),g=round((c[pk]/c[st]-1)*100),gl=round((c[pk]/c[low]-1)*100),nq=round((NQ[ds(pk)]/NQ[ds(st)]-1)*100),d=int(((c.index>=st)&(c.index<=pk)).sum()),pt=[[fmt(x[0]),fmt(x[1])]+x[2:] for x in P]))
    row.sort(key=lambda x:(x['tier'],x['s']));cyc.append(dict(id=cid,name=nm,sub=sub,a=a,b=b,nq=round((NQ[b]/NQ[a]-1)*100),L=row))
q=lambda v:round(v,4 if v<20 else 2)
for t,r in used.items():
    f=min(c['a'] for c in cyc for l in c['L'] if l['t']==t);f=ds(pd.Timestamp(f)-pd.Timedelta(days=420)).replace('-','')
    json.dump([[x[0][:4]+'-'+x[0][4:6]+'-'+x[0][6:]]+[q(v) for v in x[1:5]]+[x[5]] for x in r if x[0]>=f],open(f'{OUT}/{t}.json','w'),separators=(',',':'))
json.dump(dict(gen=ds(C.index[-1]),n=C.shape[1],cycles=cyc),open(OUT+'/index.json','w'),ensure_ascii=False,separators=(',',':'))
for c in cyc:
    print('##',c['name'],'나스닥',c['nq'])
    for l in c['L']: print(f"  T{l['tier']} {l['t']:5} #{l['rank']:3} {l['s']}~{l['p']} +{l['g']}% (저점부터 +{l['gl']}%) 나스닥 {l['nq']}% {l['d']}일 PT {[(p[0],p[2],p[3]) for p in l['pt']]}")
