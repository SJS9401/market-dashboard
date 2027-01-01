#!/usr/bin/env python3
"""SEC 공시 → 분기 매출·영업이익·발행주식수 (build_us_fin.py 가 씀). facts.json.gz(XBRL 2009~) + old.json.gz(1997~2010 10-Q 본문)"""
import json,gzip,re,os
from collections import Counter
from math import log
from datetime import date,timedelta as TD
D=date.fromisoformat
NUM=r'(?:\(?\s*\$?\s*\(?\s*\d[\d,]*(?:\.\d+)?(?:\s*\|?\s*\))?|--+|—|–)'
def nums(s,n=6):
    """라벨 바로 뒤의 숫자들. 글자가 나오면 끝"""
    out=[];i=0;s=re.sub(r'[|$]',' ',s)
    while len(out)<n:
        m=re.match(r'[\s.…_·:*]*(\(\s*)?(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?|--+|—|–|-)(\s*\))?',s[i:])
        if not m: break
        t=m.group(2)
        if re.match(r'\s*%',s[i+m.end():]): i+=m.end();i+=re.match(r'\s*%',s[i:]).end();continue
        if m.group(1) and m.group(3) and re.fullmatch(r'\d{1,2}',t) and not out: i+=m.end();continue   # (1) 각주
        v=0. if t[0] in '-—–' else float(t.replace(',',''));out.append(-v if m.group(1) else v);i+=m.end()
    return out
REV=[r'total\s+(?:net\s+)?(?:operating\s+)?(?:revenues?|sales)(?:\s+and\s+other\s+income)?',r'(?:net\s+)?operating\s+revenues?',r'net\s+(?:revenues?|sales)',r'revenues?,?\s+net(?:\s+of\s+interest\s+expense)?',r'(?:sales\s+and\s+)?revenues?',r'sales']
ROY=[r'licensing\s+and\s+royalty\s+fees']
OPI=[r'(?:total\s+)?(?:operating\s+(?:income|profit|earnings)|(?:income|earnings|profit)\s*(?:\(loss\))?\s*from\s+operations|\(loss\)\s*(?:income|profit)?\s*from\s+operations|loss\s+from\s+operations|(?:income|profit)\s*\(loss\)\s*from\s+operations|operating\s+\(?loss\)?|income\s+from\s+operations)(?:\s*\(loss\))?(?:\s*from\s+operations)?']
NI=[r'net\s+(?:income|earnings|\(?loss\)?)(?:\s*\((?:loss|income)\))?']
TAIL=r'(?:\s*\((?:\d|[a-z])\))*[\s.…_:|$-]*'
def pick(body,pats):
    for p in pats:
        for m in re.finditer(r'(?<![a-z])(?:'+p+')'+TAIL,body,re.I):
            if re.search(r'cost\s+(?:of|and)[^|\d]{0,60}$',body[max(0,m.start()-70):m.start()],re.I): continue
            v=nums(body[m.end():],8 if 'royalty' in p else 6)
            if 'royalty' in p: v=v[4:] if len(v)==8 else v[2:4] if len(v)==4 else []
            if not v and body[m.end():m.end()+1]=='(' : v=nums(body[m.end():])
            if len(v)>=2 and any(v[:2]): return v,m.start()
    return None,None
FEAT=[r'cost\s+of',r'operating\s+(?:costs\s+and\s+)?expenses|costs\s+and\s+expenses|expenses:',r'income\s+tax',r'net\s+(?:income|\(?loss|earnings)',r'per\s+(?:common\s+)?(?:share|ads)|per-share',r'diluted|dilution']
def runs(t):
    """머리글의 연도 묶음 가운데 숫자에 가장 가까운 것"""
    R=[];last=-99
    for m in re.finditer(r'\b(19[89]\d|200\d|2010)\b',t):
        if m.start()-last<=45 and not re.search(r'[a-z]{4,}',re.sub(r'(?i)january|february|march|april|may|june|july|august|september|october|november|december|sept|unaudited|restated',' ',t[last:m.start()]).lower()): R[-1].append(int(m.group(1)))
        else: R.append([int(m.group(1))])
        last=m.end()
    R=[r for r in R if len(r)>=2];return R[-1] if R else []
def parse(x):
    """10-Q 한 건 → 후보들 [(점수, 매출 올해,작년, 이익 올해,작년, 이익종류)]"""
    C=[];Y=int(x['rp'][:4])
    for seg in x['seg']+[x['cov']]:
        for a in re.finditer(r'(three|3)\s*months?\s*(?:\|[^|]{0,20}\|\s*)?(?:periods?\s*)?ended|(?:fiscal\s+)?quarters?(?:ly)?\s*(?:periods?\s*)?ended|(thirteen|13)[\s-]*weeks?',seg,re.I):
            body=seg[a.start():a.start()+4600]
            for P in (REV[:1],ROY,REV[1:4],REV[4:]):
                r,at=pick(body[:2400],P)
                if not r: continue
                rest=body[at:];o,oa=pick(rest,OPI);k='O'
                if not o or oa>3000: o,_=pick(rest,NI);k='N'
                if not o: continue
                ys=runs(body[:at]);i,j=0,1
                if ys:
                    if ys[0]<ys[1]: i,j=(1,0)
                    elif ys[0]==ys[1] and len(ys)>=4: i,j=(0,2) if ys[2]<ys[0] else (2,0)
                if max(i,j)>=min(len(r),len(o)) or r[i]<=0 or abs(o[i])>r[i]*3: continue
                sc=sum(bool(re.search(f,rest[:3300],re.I)) for f in FEAT)+(1 if ys and max(ys) in(Y,Y+1) else 0)-(.5 if re.search(r'pro\s*forma|segment',body[:at],re.I) else 0)+(.3 if at is not None and (P is ROY or P==REV[:1]) else 0)
                C.append((sc,r[i],r[j],o[i],o[j],k))
                # 순서를 잘못 읽었을 때를 위한 다른 배열
                for i2,j2 in((0,1),(1,0),(0,2)):
                    if (i2,j2)!=(i,j) and max(i2,j2)<min(len(r),len(o)) and r[i2]>0: C.append((sc-2.6,r[i2],r[j2],o[i2],o[j2],k))
    return C
def choose(Q):
    """분기별 후보 가운데 앞뒤 해 보고서와 숫자가 맞물리는 것을 고른다"""
    eq=lambda a,b:a>0 and b>0 and any(abs(a*k/b-1)<.012 for k in(1,1e3,1e6,1e-3,1e-6));out={}
    nb={e:([f for f in Q if 355<=(D(f)-D(e)).days<=376],[f for f in Q if 355<=(D(e)-D(f)).days<=376]) for e in Q}
    for e,C in Q.items():
        if not C: continue
        best=None
        for c in C:
            n=c[0];top=max(x[0] for x in C);v=0
            if c[0]<top-3.2: continue
            for f in nb[e][0]: v+=any(eq(c[1],d[2]) and d[0]>=3 for d in Q[f])
            for f in nb[e][1]: v+=any(eq(c[2],d[1]) and d[0]>=3 for d in Q[f])
            z=(n+3*v,c[1])
            if best is None or z>best[0]: best=(z,c,v)
        if best and best[1][0]>=2: out[e]=best[1][1:]+(best[2],)
    return out
def shares_cover(x):
    """표지의 발행주식수 후보들 (여러 종류주는 합계도 후보)"""
    c=x['cov'];out=set()
    for m in re.finditer(r'outstanding',c,re.I):
        w=c[max(0,m.start()-350):m.start()+450];v=[int(n.group(1).replace(',','')) for n in re.finditer(r'(\d{1,3}(?:,\d{3}){2,3})(?!\s*(?:million|billion))',w)]
        v+=[int(float(n.group(1).replace(',',''))*1e6) for n in re.finditer(r'(\d{1,2},\d{3}(?:\.\d+)?|\d{2,3}(?:\.\d+)?)\s*million',w)]
        v=[a for a in dict.fromkeys(v) if 5e6<=a<=2e10];out|=set(v)|{a+b for a,b in zip(v,v[1:])}
    return sorted(out)
class Sec:
    def __init__(s,path):
        s.F=json.load(gzip.open(path+'/facts.json.gz'));O=json.load(gzip.open(path+'/old.json.gz'));s.old={};s.cov={}
        k=path+'/k10b.json.gz'
        if os.path.exists(k):      # 엑슨(옛 등록번호) · 프리포트 · 발레로 보충
            k=json.load(gzip.open(k));RN={'RevenueMineralSales':'SalesRevenueNet','RefiningAndMarketingRevenue':'SalesRevenueNet'};OK={'Revenues','SalesRevenueNet','NetIncomeLoss','ProfitLoss','OperatingIncomeLoss','RevenueFromContractWithCustomerExcludingAssessedTax'}
            for t,f in k['F'].items(): s.F.setdefault(t,{'cik':[],'f':[]})['f']+=[[RN.get(z[0],z[0])]+z[1:] for z in f if RN.get(z[0],z[0]) in OK]
            O={**O,**{t:q for t,q in k['Q'].items() if q}}
        for t,R in O.items():
            q={};c=[]
            for x in R:
                n=shares_cover(x)
                if n: c.append((x['fd'],n))
                if x['fm'][:4]=='10-Q' and x['rp']:
                    rp=x['rp'] if '-' in x['rp'] else f"{x['rp'][:4]}-{x['rp'][4:6]}-{x['rp'][6:]}";x['rp']=rp;q[rp]=q.get(rp,[])+parse(x)
            s.old[t]=choose(q);s.cov[t]=c
        s.x={t:s.xb(v['f']) for t,v in s.F.items()}
    def xb(s,f):
        R=re.compile(r'^(Revenues|SalesRevenue(Net|GoodsNet)|RevenueFromContract.*|RevenuesNetOfInterestExpense|Revenue)$');cu={}
        for n,u,a,e,v,fm,fd in f:
            if R.match(n) and u.isalpha() and len(u)==3: cu[u]=cu.get(u,0)+1
        U=max(cu,key=cu.get) if cu else 'USD';G={'R':{},'O':{},'N':{}};W=[];
        for n,u,a,e,v,fm,fd in f:
            if n in('WeightedAverageNumberOfSharesOutstandingBasic','WeightedAverageNumberOfSharesOutstandingBasicAndDiluted') and a and (D(e)-D(a)).days<105: W.append((e,fd,v))
            if u!=U or not a: continue
            k='R' if R.match(n) else 'O' if n in('OperatingIncomeLoss','ProfitLossFromOperatingActivities') else 'N' if n in('NetIncomeLoss','ProfitLoss') else None
            if not k: continue
            G[k].setdefault((n,a,e),[]).append((fd,v))
        out={}
        for k,g in G.items():
            by={}
            for (n,a,e),l in g.items():
                cn=Counter(v for _,v in l);v=max(l,key=lambda z:(cn[z[1]],z[0]))[1];d=(D(e)-D(a)).days
                b='Q' if 80<=d<=100 else 'T' if 260<=d<=285 else 'Y' if 350<=d<=380 else None
                if b: by.setdefault(n,{})[(a,e,b)]=v
            q={};y={}
            for n,z in sorted(by.items(),key=lambda i:i[0]=='ProfitLoss'):
                qq={e:v for (a,e,b),v in z.items() if b=='Q'};yy={e:v for (a,e,b),v in z.items() if b=='Y'}
                for (a,e,b),v in z.items():
                    if b=='Y' and e not in qq:
                        t=[w for (a2,e2,b2),w in z.items() if b2=='T' and a2==a and 80<=(D(e)-D(e2)).days<=100]
                        if t: qq[e]=v-t[0]
                for A_,B_ in((q,qq),(y,yy)):
                    for e,v in B_.items(): A_[e]=v if e not in A_ else max(v,A_[e]) if k=='R' else A_[e]
            out[k]=(q,y)
        W.sort();first={}
        for e,fd,v in W: first.setdefault(e,(fd,v))
        out['W']=[(fd,v) for fd,v in first.values()];return out
    @staticmethod
    def prior(m,e):
        for k in m:
            if 355<=(D(e)-D(k)).days<=376: return m[k]
    def quarters(s,t,a,b):
        """[(분기말, 매출YoY%, 이익 올해, 이익 작년, 종류)]"""
        r=[];x=s.x[t];seen=set();q=x['R'][0];k='O' if len(x['O'][0])>=max(3,len(q)*.4) else 'N';o=x[k][0]
        for e in sorted(q):
            if a<=e<=b:
                p=s.prior(q,e);oo=o.get(e);op=s.prior(o,e)
                if p and p>0: r.append((e,(q[e]/p-1)*100,oo,op,k));seen.add(e)
        if not r:      # 매출 항목이 없으면 이익만
            r=[(e,None,o[e],s.prior(o,e),k) for e in sorted(o) if a<=e<=b and s.prior(o,e) is not None];seen={z[0] for z in r}
        for e,(c,p,oo,op,kk,vv) in sorted(s.old.get(t,{}).items()):
            if a<=e<=b and p>0 and not any(abs((D(e)-D(z)).days)<20 for z in seen): r.append((e,(c/p-1)*100,oo,op,kk))
        r.sort();return [z for i,z in enumerate(r) if not i or (D(z[0])-D(r[i-1][0])).days>20]
    def years(s,t,a,b):
        x=s.x[t];y=x['R'][1];k='O' if x['O'][1] else 'N';o=x[k][1];r=[]
        for e in sorted(y):
            if a<=e<=b:
                p=s.prior(y,e)
                if p and p>0: r.append((e,(y[e]/p-1)*100,o.get(e),s.prior(o,e),k))
        return r
if __name__=='__main__':
    import sys
    S=Sec(sys.argv[1]);ok=bad=0;B=[]
    for t,q in S.old.items():
        n10=0
        for e,v in q.items():
            for e2,v2 in q.items():
                if 355<=(D(e2)-D(e)).days<=376 and v[0]:
                    d=v2[1]/v[0]-1
                    if min(abs(v2[1]*k/v[0]-1) for k in(1,1e3,1e6,1e-3,1e-6))<.03: ok+=1
                    else: bad+=1;B.append((t,e2,v[:2],v2[:2]))
    print('보고서끼리 대조: 일치',ok,'불일치',bad);print(*B,sep='\n')
    z=[]
    for t,q in S.old.items():
        for e,v in q.items():
            for e2,w in S.x[t]['R'][0].items():
                if abs((D(e)-D(e2)).days)<5: z.append((t,e,v[0],w))
    print('XBRL 겹침',len(z),'불일치',[a for a in z if a[3] and min(abs(a[2]*k/a[3]-1) for k in(1,1e3,1e6))>.03][:20])
    print({t:len(q) for t,q in S.old.items()});print('주식수',{t:len(c) for t,c in S.cov.items()})
