#!/usr/bin/env python3
"""미국 주도주: 시가총액 · 거래대금 · 실적 → data/us_leaders/fin.json  (실행: python3 scripts/build_us_fin.py <yf.json, yf2.json 폴더>)
종합 Tier 1 (결과를 보기 전에 고정): ① 거래대금 순위 중앙값 15위 이내 ② 상승률이 같은 기간 나스닥의 1.5배 이상 ③ 매출 +15% 이상 · 영업이익 +25% 이상 · 흑자전환 중 하나
지금은 야후 연간 실적이 있는 2023년 이후 사이클만 ③을 판정. 시가총액은 발행주식수 이력이 있는 2015-10 이후만(분할 반영). 은행 등 영업이익이 없으면 순이익"""
import json,sys,os,statistics as S
from datetime import date,timedelta as TD
A=sys.argv[1];O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data','us_leaders')
Y=json.load(open(A+'/yf.json'));Z=json.load(open(A+'/yf2.json'))['d'];X=json.load(open(O+'/index.json'));D=date.fromisoformat;out={}
def cap(t,d,px):
    d=D(d);adj=[]
    for a,n in Z[t]['sh']:
        k=1
        for s,r in Y[t]['sp']:
            if s>a: k*=r
        adj.append((abs((D(a)-d).days),n*k))
    near=[n for g,n in adj if g<=60] or [n for g,n in adj if g<=200]
    return round(px*S.median(near)/1e8) if near else None
def fin(t,s,p):
    a={k:v for k,v in Z[t].get('an',{}).items() if v};ks=sorted(a);r=[]
    for i in range(1,len(ks)):
        x,y=a[ks[i-1]],a[ks[i]];m='Operating Income' if 'Operating Income' in x and 'Operating Income' in y else 'Net Income'
        R=lambda k:(y[k]/x[k]-1)*100 if x.get(k,0)>0 and k in y else None
        if D(s)-TD(60)<=D(ks[i])<=D(p)+TD(100): r.append(dict(e=ks[i][:7],r=R('Total Revenue'),o=R(m),t=x.get(m,1)<=0<y.get(m,-1),neg=y.get(m,1)<=0,m=m[0]))
    return r
for c in X['cycles']:
    for l in c['L']:
        B={r[0]:r for r in json.load(open(f"{O}/{l['t']}.json"))};f=dict(v=round(S.median(r[4]*r[5] for k,r in B.items() if l['s']<=k<=l['p'])/1e8,1))
        f['m0'],f['m1']=(cap(l['t'],l[k],B[l[k]][4]) if l[k] in B else None for k in('low','p'))
        if c['a']>='2022-10':
            F=fin(l['t'],l['s'],l['p']);md=lambda k:(lambda q:round(S.median(q)) if q else None)([x[k] for x in F if x[k] is not None])
            if F:
                f.update(fy=[x['e'] for x in F],r=md('r'),o=md('o'),tn=any(x['t'] for x in F),ng=F[-1]['neg'])
                g=(f['r'] or -9)>=15 or (f['o'] or -9)>=25 or f['tn'];f['c']=[l['rank']<=15,l['g']>=1.5*l['nq'],g];f['T']=1 if all(f['c']) else 2
        out[c['id']+'|'+l['t']]=f
json.dump(out,open(O+'/fin.json','w'),separators=(',',':'))
for c in X['cycles']:
    print('##',c['name'])
    for l in c['L']:
        f=out[c['id']+'|'+l['t']]
        if c['a']>='2015' or l['tier']==1: print(' ',l['t'],l['rank'],f"+{l['g']} nq{l['nq']}",{k:v for k,v in f.items()})
