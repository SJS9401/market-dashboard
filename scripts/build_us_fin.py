#!/usr/bin/env python3
"""미국 주도주: 시가총액 · 거래대금 · 분기 실적 → data/us_leaders/fin.json
실행: python3 scripts/build_us_fin.py <폴더>  (yf.json · yf2.json = 야후, facts.json.gz · old.json.gz = SEC. us-leaders-data 브랜치 out_fin)
Tier 1 = BT가 직접 지정한 핵심(CORE)만. Tier 2 = 아래 숫자 기준 통과 + NEXT. Tier 3 = 나머지 (2027-01-02 BT 확정)
숫자 기준 (결과를 보기 전에 고정, 셋 다): ① 거래대금 순위 중앙값 15위 이내 ② 상승률이 같은 기간 나스닥의 1.5배 이상
③ 실적: 조건 충족일 90일 전 ~ 최고 종가일에 끝난 분기들의 매출 전년비 중앙값 +15% 이상 · 영업이익 전년비 중앙값 +25% 이상 · 흑자전환 분기 있음 중 하나
흑자전환만으로 ③을 통과한 종목은 '기대 선반영형'(EXP): ⓐ 성장 전망 상향이 당시 뉴스로 확인 ⓑ 구간 거래대금 상위 30위 안에서 상승률 10위 이내, 둘 다일 때만 통과 (2026-12-24 BT 확정, 결과를 본 뒤 만든 분류용 기준)
핵심을 바꿀 때는 CORE 목록만 고친다. NEXT = 핵심 바로 다음 순위로 BT가 정한 종목
분기 공시가 없는 해외기업은 연간(회계연도 말이 충족일 60일 전 ~ 최고 종가 100일 뒤). 영업이익이 없으면 순이익"""
import json,gzip,sys,os,statistics as S
from math import log
from datetime import date,timedelta as TD
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from us_sec_quarters import Sec,shares_cover
A=sys.argv[1];O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data','us_leaders')
Y=json.load(open(A+'/yf.json'));Z=json.load(open(A+'/yf2.json'))['d'];X=json.load(open(O+'/index.json'));E=Sec(A);D=date.fromisoformat;out={}
CORE={'d1|QCOM','d2|INTC','d3|AAPL','c0|FSLR','c1|AAPL','c2|NFLX','c3|MU','c3|AMZN','c4|TSLA','c5|TSLA','x1|XOM','c6|NVDA','c7|MU'}   # 2026-12-24 BT 확정 · 2027-01-02 수정(클라우드=마이크론·아마존, 2025~26=마이크론)
NEXT={'x1|CVX','c7|SNDK'}
# 2022 에너지: SEC 공시 (백만 달러) 분기말: (매출, 지배주주 순이익). 12월 분기 = 연간 - 앞 세 분기
XQ={'XOM':{'2020-09-30':(46199,-680),'2020-12-31':(46540,-20070),'2021-03-31':(59147,2730),'2021-06-30':(67742,4690),'2021-09-30':(73786,6750),'2021-12-31':(84965,8870),'2022-03-31':(90500,5480),'2022-06-30':(115681,17850),'2022-09-30':(112070,19660),'2022-12-31':(95429,12750)},
'CVX':{'2020-09-30':(24451,-207),'2020-12-31':(25246,-665),'2021-03-31':(32029,1377),'2021-06-30':(37597,3082),'2021-09-30':(44710,6111),'2021-12-31':(48129,5030),'2022-03-31':(54373,6259),'2022-06-30':(68762,11622),'2022-09-30':(66644,11231),'2022-12-31':(56473,6388)},
'OXY':{'2020-12-31':(4160,None),'2021-03-31':(5293,None),'2021-06-30':(5958,103),'2021-09-30':(6792,828),'2021-12-31':(7913,None),'2022-03-31':(8349,4876),'2022-06-30':(10676,3755),'2022-09-30':(9390,2746),'2022-12-31':(8219,1927)}}
XS={'XOM':[('2021-09-30',4234),('2022-01-31',4234),('2022-03-31',4213),('2022-06-30',4168),('2022-09-30',4118),('2023-01-31',4071)],'CVX':[('2021-09-30',1928),('2022-02-10',1948),('2022-03-31',1965),('2022-06-30',1957),('2022-09-30',1934),('2023-02-10',1907)],'OXY':[('2021-09-30',934),('2022-01-31',934),('2022-03-31',937),('2022-06-30',931),('2022-09-30',909),('2023-01-31',900)]}
EXP={   # (거래대금 30위 안 상승률 순위, 당시 뉴스와 이후 실적)
'c4|AMD':(2,'2019년 1분기 매출은 -23%였지만 시장은 7나노 제품이 나오는 하반기를 봤고, 연말 월가는 2020년 매출을 +26% 이상으로 전망. 실제 2020년 분기 매출 +26~56%'),
'c6|AMD':(6,'2023년 5월 마이크로소프트 협력 보도, 2024년 1월 바클레이즈가 AI 칩 매출 40억 달러를 근거로 목표가 120→200달러. 실제 2024년 분기 매출은 +2 → +9 → +18 → +24%로 늦게 따라왔고 주가 고점은 3월'),
'c7|INTC':(4,'2025년 9월은 정부 · 엔비디아 투자에 따른 회생 기대, 2026년 1월부터 AI 서버 CPU 공급 부족으로 성장 기대. 실제 매출은 2026년 2분기 +25%, 3분기 +21%, 주가 고점은 6월')}
def adj(t,a,n):
    for s,q in Y[t]['sp']:
        if s>a: n*=q
    return n
# 분기 공시가 없는 해외기업의 연간 매출 · 영업이익 (SEC 40-F · 20-F 원문에서 옮김, 자국 통화)
FA={'BB':{'2002-03-02':(294053,-58487),'2003-03-01':(306732,-128535),'2004-02-28':(594616,37023),'2005-02-26':(1350447,29065),'2006-03-04':(2065845,415301),'2007-03-03':(3037103,806828),'2008-03-01':(6009395,1731159),'2009-02-28':(11065186,2722096)},
'BIDU':{'2004-12-31':(106854,11004),'2005-12-31':(307363,35843),'2006-12-31':(828484,262878),'2007-12-31':(1741021,547154),'2008-12-31':(3194461,1096735)},   # 매출은 온라인 광고
'CHKP':{'1997-12-31':(86352,38031),'1998-12-31':(141941,66837),'1999-12-31':(219567,96923),'2000-12-31':(425283,229297)},
'NOK':{'1997-12-31':(8849,1422),'1998-12-31':(13326,2489),'1999-12-31':(19772,3908),'2000-12-31':(30376,5776)},
'ERIC':{'1998-12-31':(184438,19163),'1999-12-31':(215403,17469),'2000-12-31':(273569,30828)}}
for t,R in json.load(gzip.open(A+'/f40.json.gz')).items(): E.cov[t]=E.cov.get(t,[])+[(x['fd'],n) for x in R if (n:=shares_cover(x))]
SH={}
def series(t):
    """분할 반영 주식수 [(날짜, 주식수)]: 야후(2015-10~) → XBRL 가중평균 → 표지. 표지는 뒤 시점 값에 가장 가까운 후보만 고르고 2.5배 넘게 튀면 버림"""
    if t in SH: return SH[t]
    if t in XS: SH[t]=[(a,n*1e6) for a,n in XS[t]];return SH[t]
    y=[(a,adj(t,a,n)) for a,n in Z[t]['sh']];y0=y[0][0];x=sorted((a,adj(t,a,n)) for a,n in E.x[t]['W'] if a<y0 and n>1e6)
    m=S.median(v for _,v in y[:3]);g=[]
    for a,v in reversed(x):
        k=min((1,1e3,1e6),key=lambda k:abs(log(v*k/m)))
        if abs(log(v*k/m))<log(2.5): m=v*k;g.append((a,m))
    x0=min([a for a,_ in g]+[y0])
    for a,c in sorted(E.cov.get(t,[]),reverse=True):
        if a>=x0 or not c: continue
        v=min((adj(t,a,n) for n in c),key=lambda v:abs(log(v/m)))
        if abs(log(v/m))<log(2.5): m=v;g.append((a,m))
    SH[t]=sorted(g+y);return SH[t]
def cap(t,d,px):
    L=[(abs((D(a)-D(d)).days),n) for a,n in series(t)]
    for w in(60,130,200):
        v=[n for g,n in L if g<=w]
        if v: v=px*S.median(v)/1e8;return round(v) if v>=100 else round(v,1)
def yoy(o,p): return None if o is None or p is None else 1e9 if p<=0<o else -1e9 if o<=0 else (o/p-1)*100
def fin(t,s,p):
    b='q'
    if t in XQ: a=XQ[t];q=[(k,(a[k][0]/a[j][0]-1)*100,a[k][1],a[j][1],'N') for k in sorted(a) if str(D(s)-TD(90))<=k<=p and (j:=str(int(k[:4])-1)+k[4:]) in a]
    else: q=E.quarters(t,str(D(s)-TD(90)),p)
    if len(q)<2:
        u=E.years(t,str(D(s)-TD(60)),str(D(p)+TD(100)))
        a=FA.get(t,{});ks=sorted(a);u=u or [(k,(a[k][0]/a[j][0]-1)*100,a[k][1],a[j][1],'O') for j,k in zip(ks,ks[1:]) if D(s)-TD(60)<=D(k)<=D(p)+TD(100)]
        if not u:      # 야후 연간
            a={k:v for k,v in Z[t].get('an',{}).items() if v.get('Total Revenue')};ks=sorted(a)
            u=[(k,(a[k]['Total Revenue']/a[j]['Total Revenue']-1)*100,a[k].get('Operating Income'),a[j].get('Operating Income'),'O') for j,k in zip(ks,ks[1:]) if D(s)-TD(60)<=D(k)<=D(p)+TD(100)]
        if u and not q: q,b=u,'y'
    if not q: return {}
    R=[x[1] for x in q if x[1] is not None];r=S.median(R) if R else None;g=[v for v in(yoy(x[2],x[3]) for x in q) if v is not None];o=S.median(g) if g else None
    return dict(b=b,q=[[x[0][:7],None if x[1] is None else round(x[1]),(None if (v:=yoy(x[2],x[3])) is None else 'T' if v>1e8 else 'L' if v<-1e8 else round(v))] for x in q],r=None if r is None else round(r),o=None if o is None else 'T' if o>1e8 else 'L' if o<-1e8 else round(o),k=q[-1][4],
        w=['매출']*bool(r is not None and r>=15)+['이익']*bool(o is not None and 25<=o)+['흑자전환']*bool(any(v>1e8 for v in g)),
        ok=bool((r is not None and r>=15) or (o is not None and o>=25) or any(v>1e8 for v in g)))
for c in X['cycles']:
    for l in c['L']:
        t=l['t'];B={r[0]:r for r in json.load(open(f"{O}/{t}.json"))};f=dict(v=round(S.median(r[4]*r[5] for k,r in B.items() if l['s']<=k<=l['p'])/1e8,1))
        f['m0'],f['m1']=(cap(t,l[k],B[l[k]][4]) if l[k] in B else None for k in('low','p'))
        F=fin(t,l['s'],l['p']);ok=F.pop('ok',None);f.update(F);f['c']=[l['rank']<=15,l['g']>=1.5*l['nq'],ok]
        f['T']=1 if all(f['c']) else None if ok is None and f['c'][0] and f['c'][1] else 2
        K=c['id']+'|'+t
        if f['T']==1 and f.get('w')==['흑자전환']:
            if K in EXP and EXP[K][0]<=10: f['x']=list(EXP[K])
            else: f['T']=2
        f['T']=2 if f['T']==1 or K in NEXT else 3
        if K in NEXT: f['h2']=1
        if K in CORE: f['T']=1;f['h']=1
        out[K]=f
json.dump(out,open(O+'/fin.json','w'),separators=(',',':'))
print('시총 없음',[k for k,v in out.items() if v['m0'] is None or v['m1'] is None]);print('실적 없음',[k for k,v in out.items() if v['c'][2] is None])
for c in X['cycles']:
    print('##',c['name'])
    for l in c['L']:
        f=out[c['id']+'|'+l['t']]
        if f['T']<3 or '-a' in sys.argv: print(f"T{f['T']}",l['t'],l['rank'],f"+{l['g']}/{l['nq']}",f['v'],f['m0'],f['m1'],f['c'],f.get('b'),f.get('k'),'R',f.get('r'),'O',f.get('o'),' '.join(f"{a[2:]}:{b}/{d}" for a,b,d in f.get('q',[])))
print('검산: 시총 배율이 주가 배율과 40% 넘게 다른 종목')
for c in X['cycles']:
    for l in c['L']:
        f=out[c['id']+'|'+l['t']]
        if f['m0'] and f['m1'] and not .7<(f['m1']/f['m0'])/(1+l['gl']/100)<1.4: print(' ',c['id'],l['t'],f['m0'],f['m1'],'배율',round(f['m1']/f['m0'],2),'주가',1+l['gl']/100)
