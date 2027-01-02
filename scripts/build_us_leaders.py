#!/usr/bin/env python3
"""미국 주도주 탭 데이터 생성 (2026-12-23 신설) → data/us_leaders/index.json + {티커}.json
입력: us-leaders-data 브랜치 out · out_old (Yahoo 일봉, 분할 반영)을 푼 폴더.  실행: python scripts/build_us_leaders.py <푼 폴더>
기준(뽑기 전에 고정): 200일선 위 · 60>120 정배열 · 200일선 20일 전보다 상승인 날만 셈. 그날들의 거래대금(20일 평균) 순위 중앙값 15위 이내 Tier 1, 16~80위 Tier 2
구간: 사이클 안에서 조건을 채우고 거래대금 80위 안에 처음 든 날 → 그 뒤 최고 종가 (최고점은 지나고 나서 아는 값)
종목 PT: 지수 PT와 같은 IBD 규칙을 종목 일봉에 적용"""
import json,gzip,glob,sys,os
import pandas as pd
SRC=sys.argv[1];ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');OUT=os.path.join(ROOT,'data','us_leaders');os.makedirs(OUT,exist_ok=True)
CY=[('d1','1998~2000 닷컴 버블','인터넷 · 통신장비 · 반도체','1998-10-08','2000-03-10'),
('d2','2003~2004 버블 붕괴 뒤 회복','인터넷 생존 기업 · 반도체','2003-03-11','2004-01-26'),
('d3','2004~2007 실적장세','애플 · 구글 · 원자재 · 거래소','2004-08-12','2007-10-31'),
('c0','2008 하락장 속 마지막 랠리','원자재 · 태양광 · 스마트폰','2008-03-10','2008-06-05'),
('c1','2009~2011 금융위기 회복','아이폰 · 중국 소비 · 원자재','2009-03-09','2011-04-29'),
('c2','2011~2015 모바일 · SNS','SNS · 전기차 · 바이오','2011-10-03','2015-07-20'),
('c3','2016~2018 클라우드 · 메모리','클라우드 · 데이터센터 · 스트리밍','2016-02-11','2018-08-29'),
('c4','2019~2020 반도체 회복','CPU 점유율 · 5G · 소프트웨어','2018-12-24','2020-02-19'),
('c5','2020~2021 코로나 유동성','전기차 · 비대면 · 백신','2020-03-23','2021-11-19'),
('x1','2022 하락장 속 에너지','석유 · 가스 (전쟁과 정제설비 부족)','2021-11-19','2022-12-28'),
('c6','2023~2024 생성형 AI','GPU · AI 서버 · 비트코인','2022-12-28','2024-12-16'),
('c7','2025~2026 AI 인프라 · 메모리','AI 소프트웨어 · 메모리 · 광통신 · 전력','2025-04-08','2026-10-06')]
# (티커, 이름, 성격 E=실적 T=테마 ?=미확인, 재료)
MISS={'d1':'야후 · 선마이크로시스템즈 · EMC · 델 · 월드컴 · 루슨트 · 노텔 · 브로드컴(구) · 시벨 · 베리타스 · CMGI · AOL','d2':'야후 · 샌디스크(구)','d3':'세엘진 · 포타쉬 · 몬산토 · 샌디스크(구)','c0':'포타쉬 · 몬산토','c1':'그린마운틴커피 · 리버베드 · 세엘진','c2':'세엘진 · 링크드인 · 알렉시온','c5':'트위터 · 로쿠(티커 변경)'}
L={'d1':[('QCOM','퀄컴','E','CDMA 휴대폰 특허'),('VIAV','JDS유니페이즈(VIAV)','E','광통신 부품'),('ORCL','오라클','E','인터넷용 데이터베이스'),('VRSN','베리사인','E','인터넷 도메인 · 인증'),('NTAP','넷앱','E','인터넷 저장장치'),('RMBS','램버스','T','차세대 D램 규격 기대'),('AMZN','아마존','T','전자상거래 (적자)'),('NOK','노키아','E','휴대폰 세계 1위'),('CSCO','시스코','E','인터넷 장비'),('AMAT','어플라이드머티리얼즈','E','반도체 장비'),('CIEN','시에나','E','광통신 장비'),('TXN','텍사스인스트루먼트','E','휴대폰 DSP 칩'),('AAPL','애플','E','아이맥'),('MU','마이크론','E','D램 가격 회복'),('CHKP','체크포인트','E','인터넷 보안'),('AMGN','암젠','E','바이오 대표주'),('INTC','인텔','E','PC · 서버 CPU'),('MSFT','마이크로소프트','E','윈도우 · 오피스'),('SCHW','찰스슈왑','E','온라인 주식거래'),('ERIC','에릭슨','E','이동통신 장비')],
'd2':[('AMZN','아마존','E','첫 연간 흑자'),('EBAY','이베이','E','온라인 경매'),('BB','블랙베리(RIMM)','E','이메일폰'),('GEN','시만텍(GEN)','E','바이러스 백신'),('NTAP','넷앱','E','저장장치 회복'),('INTC','인텔','E','노트북 센트리노'),('AMAT','어플라이드머티리얼즈','E','반도체 설비투자 회복'),('QCOM','퀄컴','E','3G 전환'),('BSX','보스턴사이언티픽','E','약물 코팅 스텐트'),('AXON','테이저(액손)','E','전기충격기 경찰 보급')],
'd3':[('AAPL','애플','E','아이팟 → 아이폰'),('GOOGL','구글(알파벳)','E','검색 광고'),('BB','블랙베리(RIMM)','E','스마트폰'),('BIDU','바이두','E','중국 검색'),('NVDA','엔비디아','E','그래픽카드'),('VLO','발레로','E','정제마진'),('RIG','트랜스오션','E','심해 시추'),('SLB','슐럼버거','E','유전 서비스'),('CME','시카고상품거래소','E','전자 거래'),('ICE','인터콘티넨털익스체인지','E','원유 선물 거래'),('GS','골드만삭스','E','투자은행 호황'),('MA','마스터카드','E','상장 · 카드 결제'),('GILD','길리어드','E','에이즈 치료제'),('FCX','프리포트맥모란','E','구리 가격'),('NUE','뉴코어','E','철강 가격'),('CAT','캐터필러','E','건설 · 광산 장비'),('AMZN','아마존','E','이익률 회복(2007)'),('FSLR','퍼스트솔라','E','태양광'),('AXON','테이저(액손)','E','전기충격기 보급'),('CROX','크록스','E','신발 유행')],
'c0':[('BB','블랙베리(RIMM)','E','스마트폰 보급 초기'),('FSLR','퍼스트솔라','E','고유가 · 태양광 보조금'),('MOS','모자이크','E','비료 가격 급등')],
'c1':[('AAPL','애플','E','아이폰'),('AMZN','아마존','E','전자상거래 · 킨들'),('BIDU','바이두','E','중국 검색 독점(구글 철수)'),('NFLX','넷플릭스','E','DVD에서 스트리밍으로'),('BKNG','프라이스라인(부킹)','E','온라인 여행'),('LVS','라스베이거스 샌즈','E','마카오 카지노'),('FCX','프리포트맥모란','E','구리 가격'),('F','포드','E','구조조정 뒤 실적 회복'),('CAT','캐터필러','E','중국 · 신흥국 인프라'),('HAL','핼리버턴','E','셰일 시추')],
'c2':[('AAPL','애플','E','아이폰 4S · 5'),('META','페이스북(메타)','E','모바일 광고 전환'),('TSLA','테슬라','E','모델 S · 첫 흑자'),('NFLX','넷플릭스','E','오리지널 콘텐츠 · 구독자'),('GILD','길리어드','E','C형 간염 치료제'),('MU','마이크론','E','메모리 업계 통합 · D램 가격'),('BIDU','바이두','E','모바일 검색'),('AMZN','아마존','E','AWS 실적 첫 공개(2015)'),('V','비자','E','카드 결제'),('SBUX','스타벅스','E','중국 · 모바일 주문'),('BIIB','바이오젠','E','다발성경화증 치료제'),('AMGN','암젠','E','바이오 랠리'),('DAL','델타항공','E','항공사 통합 · 유가 하락'),('VLO','발레로','E','셰일 원유 정제마진'),('HD','홈디포','E','주택 경기 회복'),('DIS','디즈니','E','마블 · 스타워즈')],
'c3':[('NVDA','엔비디아','E','게임 GPU (반도체 안의 다른 테마)'),('AMZN','아마존','E','AWS'),('NFLX','넷플릭스','E','해외 구독자'),('BABA','알리바바','E','중국 전자상거래 · 클라우드'),('MU','마이크론','E','서버 D램 호황'),('AMD','AMD','E','라이젠 · 에픽 점유율'),('XYZ','스퀘어(블록)','E','결제 · 캐시앱'),('PYPL','페이팔','E','모바일 결제'),('BA','보잉','E','항공기 수주'),('AMAT','어플라이드머티리얼즈','E','메모리 설비투자'),('AVGO','브로드컴','E','통신칩 인수합병'),('CAT','캐터필러','E','세계 경기 회복'),('MSFT','마이크로소프트','E','애저 클라우드'),('CRM','세일즈포스','E','구독형 소프트웨어')],
'c4':[('AMD','AMD','E','7나노 CPU'),('AAPL','애플','E','서비스 · 에어팟'),('NVDA','엔비디아','E','데이터센터 회복'),('TSLA','테슬라','E','상하이 공장 · 흑자 전환'),('SHOP','쇼피파이','E','온라인 쇼핑몰 구축'),('TWLO','트윌리오','E','클라우드 소프트웨어'),('MSFT','마이크로소프트','E','애저 클라우드')],
'c5':[('TSLA','테슬라','E','전기차 보급 · S&P500 편입'),('NVDA','엔비디아','E','게임 · 데이터센터'),('AMD','AMD','E','CPU 점유율'),('AAPL','애플','E','5G 아이폰'),('ZM','줌','E','재택근무'),('MRNA','모더나','E','코로나 백신'),('SHOP','쇼피파이','E','온라인 전환'),('XYZ','스퀘어(블록)','E','캐시앱 · 비트코인'),('PYPL','페이팔','E','온라인 결제'),('SNAP','스냅','E','디지털 광고'),('NIO','니오','T','중국 전기차'),('UPST','업스타트','E','AI 대출 심사'),('AFRM','어펌','T','후불 결제'),('GME','게임스톱','T','밈 주식'),('AMC','AMC','T','밈 주식'),('PTON','펠로톤','E','홈트레이닝'),('SE','씨(SEA)','E','동남아 게임 · 쇼핑'),('PDD','핀둬둬','E','중국 공동구매'),('CRWD','크라우드스트라이크','E','원격근무 보안'),('PINS','핀터레스트','E','디지털 광고'),('DOCU','도큐사인','E','전자서명'),('PLUG','플러그파워','T','수소 · 바이든 친환경'),('FCEL','퓨얼셀에너지','T','수소 · 바이든 친환경'),('DKNG','드래프트킹스','T','온라인 스포츠베팅'),('TSM','TSMC','E','반도체 공급 부족'),('F','포드','E','전기차 전환 · 신차 가격')],
'x1':[('XOM','엑슨모빌','E','고유가 · 정제마진, 최대 이익'),('CVX','셰브런','E','고유가'),('OXY','옥시덴탈','E','고유가 · 버핏 지분 매입')],
'c6':[('NVDA','엔비디아','E','AI GPU'),('META','메타','E','비용 절감 · 광고 회복'),('AVGO','브로드컴','E','AI 맞춤형 칩'),('SMCI','슈퍼마이크로','E','AI 서버'),('PLTR','팔란티어','E','AI 플랫폼'),('AMD','AMD','E','AI GPU 기대'),('TSLA','테슬라','T','트럼프 당선 · 자율주행'),('COIN','코인베이스','E','비트코인 ETF'),('MSTR','스트래티지','T','비트코인 보유'),('ARM','ARM','E','AI 설계 · 신규 상장'),('CRWD','크라우드스트라이크','E','보안'),('LLY','일라이릴리','E','비만 치료제'),('SHOP','쇼피파이','E','이익률 회복'),('GE','GE에어로스페이스','E','분사 · 항공 엔진'),('NFLX','넷플릭스','E','계정 공유 단속 · 광고'),('MU','마이크론','E','HBM'),('TSM','TSMC','E','AI 칩 위탁생산'),('ORCL','오라클','E','AI 클라우드'),('UBER','우버','E','첫 연간 흑자'),('NOW','서비스나우','E','기업용 AI'),('PANW','팔로알토','E','보안'),('LRCX','램리서치','E','메모리 장비'),('VRT','버티브','E','데이터센터 냉각 · 전력')],
'c7':[('PLTR','팔란티어','E','AI 플랫폼 · 정부 계약'),('MU','마이크론','E','HBM · 메모리 가격'),('SNDK','샌디스크','E','낸드 가격 · 분사 상장'),('INTC','인텔','E','정부 지분 · 파운드리 회복'),('AMD','AMD','E','AI GPU 대형 계약'),('GOOGL','알파벳','E','제미나이 · 자체 칩'),('AVGO','브로드컴','E','AI 맞춤형 칩'),('NVDA','엔비디아','E','AI GPU'),('HOOD','로빈후드','E','개인 거래 · 가상자산'),('APP','앱러빈','E','AI 광고'),('TSLA','테슬라','T','로보택시'),('MRVL','마벨','E','AI 네트워크 칩'),('LRCX','램리서치','E','메모리 장비'),('WDC','웨스턴디지털','E','데이터센터 저장장치'),('GEV','GE버노바','E','전력 설비'),('LITE','루멘텀','E','광통신'),('BE','블룸에너지','E','데이터센터 전력'),('OKLO','오클로','T','소형 원전'),('RKLB','로켓랩','T','우주'),('MRNA','모더나','?','재료 미확인'),('STX','시게이트','E','데이터센터 저장장치'),('DELL','델','E','AI 서버'),('AMAT','어플라이드머티리얼즈','E','메모리 설비투자'),('KLAC','KLA','E','반도체 검사장비'),('TSM','TSMC','E','AI 칩 위탁생산'),('ASML','ASML','E','EUV 장비'),('ARM','ARM','E','AI 설계'),('ALAB','아스테라랩스','E','AI 연결 칩'),('NBIS','네비우스','E','AI 클라우드'),('CRWD','크라우드스트라이크','E','보안'),('PANW','팔로알토','E','보안'),('VRT','버티브','E','데이터센터 냉각 · 전력'),('CAT','캐터필러','E','데이터센터 발전기'),('CSCO','시스코','E','AI 네트워크'),('BABA','알리바바','E','AI 클라우드'),('AAOI','어플라이드옵토','E','광통신'),('GLW','코닝','E','광섬유'),('IREN','아이렌','T','비트코인 채굴 → AI 데이터센터'),('RGTI','리게티','T','양자컴퓨터')]}
D={}
for f in sorted(glob.glob(SRC+'/out_old/daily_*.json.gz')): D.update({t:[x for x in r if x[0]<'20061201'] for t,r in json.load(gzip.open(f)).items()})
for f in sorted(glob.glob(SRC+'/out/daily_*.json.gz')):
    for t,r in json.load(gzip.open(f)).items(): D[t]=D.get(t,[])+r
for x in('GOOG','NWS','FOX'): D.pop(x,None)
ix=lambda r:pd.to_datetime([x[0] for x in r])
C=pd.DataFrame({t:pd.Series([x[4] for x in r],ix(r)) for t,r in D.items()});V=pd.DataFrame({t:pd.Series([x[4]*x[5]/1e6 for x in r],ix(r)) for t,r in D.items()})
R=V.rolling(20,min_periods=10).mean().rank(axis=1,ascending=False);S200=C.rolling(200,min_periods=100).mean()
OK=(C>S200)&(C.rolling(60,min_periods=50).mean()>C.rolling(120,min_periods=90).mean())&(S200>S200.shift(20))
NQ={x[0]:x[4] for x in json.load(open(os.path.join(ROOT,'data','market_timing_ohlc.json')))['data']['IXIC']}
PRE=json.load(open(SRC+'/out_old/index.json'))['IXIC'];NQ.update({x[0][:4]+'-'+x[0][4:6]+'-'+x[0][6:]:x[4] for x in PRE if x[0]<'19990601'})
ds=lambda t:t.strftime('%Y-%m-%d')
def pt(r):
    c=pd.Series([x[4] for x in r]);lo=[x[3] for x in r];e=c.ewm(span=21,adjust=False).mean();s=c.rolling(50).mean();out=[];on=False;a=b=0
    for i in range(50,len(r)):
        a=a+1 if lo[i]>e[i] else 0;b=b+1 if e[i]>s[i] else 0
        if not on and a>=10 and b>=5 and s[i]>s[i-1] and c[i]>c[i-1]: on=True;st=i
        elif on and e[i]<s[i]: on=False;out.append((st,i))
    if on: out.append((st,len(r)-1))
    return out
# 2027-01-02 BT: 그 사이클의 핵심 포지션(Tier 1)과 파생 종목 중 매매할 만했던 것(Tier 2)만. 목록과 이유는 data/us_leaders/tier.json 이 원본
L['c5']+=[('PFE','화이자','E','코로나 백신 · 먹는 치료제')]   # 2027-01-02 BT. 바이오엔테크(115위) · 리제네론(86위)은 거래대금 80위 밖이라 뺌
TR=json.load(open(OUT+'/tier.json'));L['d3'].append(('XOM','엑슨모빌','E','고유가'))
NM={t:(n,k) for v in L.values() for t,n,k,_ in v}
L={c:[(t,*NM[t],w) for T in('T1','T2','S') for t,w in v.get(T,{}).items()] for c,v in TR.items()}
used={};cyc=[]
S50=C.rolling(50,min_periods=50).mean();HI=C.shift().rolling(252,min_periods=60).max()
def start(t,a,end):
    # 시세가 시작된 순서(2027-01-02 BT): 사이클 안에서 50일선>200일선이 된 첫날. 시작 전부터면 가장 앞(0), 그 안에서는 첫 52주 신고가 순
    c=C[t].dropna();al=(S50[t]>S200[t]).reindex(c.index);q=al[al.index>=a]
    w=c[(c.index>=a)&(c>HI[t].reindex(c.index))];h=ds(w.index[0]) if len(w) else '9999'
    v=q.fillna(False).astype(bool).values;n=len(v)
    for i in range(n):     # 뒤 60거래일 중 20일 넘게 깨져 있으면 이번 시세의 시작으로 보지 않는다
        if v[i] and (i==0 or not v[i-1]) and (~v[i:i+60]).sum()<=20: return ['0' if i==0 and c.index[0]<pd.Timestamp(a) else ds(q.index[i]),h]
    return ['9999',h]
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
        row.append(dict(t=t,n=name,k=kind,w=why,tier=1 if t in TR[cid]['T1'] else 2 if t in TR[cid]['T2'] else 3,rank=round(rk),s=ds(st),p=ds(pk),low=ds(low),g=round((c[pk]/c[st]-1)*100),gl=round((c[pk]/c[low]-1)*100),nq=round((NQ[ds(pk)]/NQ[ds(st)]-1)*100),d=int(((c.index>=st)&(c.index<=pk)).sum()),pt=[[fmt(x[0]),fmt(x[1])]+x[2:] for x in P]))
    od=TR[cid].get('ord')      # BT 가 순서를 정하면 tier.json 의 ord 가 우선
    for x in row: x['o']=start(x['t'],a,end)
    row.sort(key=lambda x:(x['tier'],od.index(x['t']) if od and x['t'] in od else 99,x['o']));cyc.append(dict(id=cid,name=nm,sub=sub,a=a,b=b,ax=TR[cid]['ax'],miss=TR[cid]['miss'],nq=round((NQ[b]/NQ[a]-1)*100),L=row))
q=lambda v:round(v,4 if v<20 else 2)
for t,r in used.items():
    f=min(c['a'] for c in cyc for l in c['L'] if l['t']==t);f=ds(pd.Timestamp(f)-pd.Timedelta(days=420)).replace('-','');z=max(c['b'] for c in cyc for l in c['L'] if l['t']==t);z=ds(pd.Timestamp(z)+pd.Timedelta(days=400)).replace('-','')
    json.dump([[x[0][:4]+'-'+x[0][4:6]+'-'+x[0][6:]]+[q(v) for v in x[1:5]]+[x[5]] for x in r if f<=x[0]<=z],open(f'{OUT}/{t}.json','w'),separators=(',',':'))
json.dump(dict(gen=ds(C.index[-1]),n=C.shape[1],cycles=cyc),open(OUT+'/index.json','w'),ensure_ascii=False,separators=(',',':'))
for c in cyc:
    print('##',c['name'],'나스닥',c['nq'])
    for l in c['L']: print(f"  T{l['tier']} {l['t']:5} #{l['rank']:3} {l['s']}~{l['p']} +{l['g']}% (저점부터 +{l['gl']}%) 나스닥 {l['nq']}% {l['d']}일 PT {[(p[0],p[2],p[3]) for p in l['pt']]}")
