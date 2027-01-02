#!/usr/bin/env python3
"""미국 주도주 차트의 연간 · 분기 실적 표 → data/us_leaders/qfin.json  (2027-01-02 신설, 한국 주도주 사이클 탭과 같은 모양)
실행: python3 scripts/build_us_qfin.py <폴더>   폴더 = us-leaders-data 브랜치 out_fin (facts · old · f40 · k10)
{티커: {cur:통화, k:'O' 영업이익 | 'N' 순이익, q:[[분기말, 매출, 이익, 전년 매출, 전년 이익, 종류]], y:[같은 모양]}}  금액은 백만 단위"""
import json,gzip,sys,os,re
from math import log
from collections import Counter
from datetime import date
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import us_sec_quarters as U
from us_sec_quarters import Sec
A=sys.argv[1];O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data','us_leaders');D=date.fromisoformat
E=Sec(A);X=json.load(open(O+'/index.json'));K=json.load(gzip.open(A+'/k10.json.gz'));K2=json.load(gzip.open(A+'/k10b.json.gz'));K['O']={**K['O'],**K2['O']};Z=json.load(open(A+'/yf2.json'))['d']
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'build_us_fin.py'),encoding='utf-8').read()
FA=eval(re.search(r'^FA=(\{.*?\}\})$',src,re.S|re.M)[1])
RQ,RY=(eval(re.search(r'^'+k+r'=(\{.*?\]\})$',src,re.S|re.M)[1]) for k in('RQ','RY'))
BAD=[]
FU={'BB':(1e3,'USD'),'BIDU':(1e3,'CNY'),'CHKP':(1e3,'USD'),'NOK':(1,'EUR'),'ERIC':(1,'SEK')}
mil=lambda v:None if v is None else round(v/1e6,1)
RV=re.compile(r'^(Revenues|SalesRevenue(Net|GoodsNet)|RevenueFromContract.*|RevenuesNetOfInterestExpense|Revenue)$')
def cur(t):
    c=Counter(u for n,u,*_ in E.F[t]['f'] if RV.match(n) and u.isalpha() and len(u)==3);return c.most_common(1)[0][0] if c else 'USD'
def pick(m,e): return E.prior(m,e)
def xb(t,j):
    """XBRL 분기(j=0) · 연간(j=1)"""
    x=E.x[t];R=x['R'][j];o=x['O'][j];n=x['N'][j];k='O' if len(o)>=max(3,len(R)*.4) or (j==1 and len(o)>=max(1,len(R)*.4)) else 'N';p=x[k][j];out={}
    for e in sorted(set(R)|set(p)): out[e]=[mil(R.get(e)),mil(p.get(e)),mil(pick(R,e)),mil(pick(p,e)),k]
    return out
def fix4(q,y):
    """4분기 매출에 연간 값이나 다시 쓴 값이 들어간 경우 = 연간 - 앞 세 분기"""
    for e,v in y.items():
        if not v[0] or e not in q or not q[e][0]: continue
        s=[q[z][0] for z in q if 80<=(D(e)-D(z)).days<=290 and q[z][0]]
        if len(s)!=3 or min(s)<=0 or q[e][0]<=0: continue
        w=v[0]-sum(s);m=sum(s)/3
        if w>0 and abs(q[e][0]/w-1)>.03 and abs(log(w/m))<abs(log(q[e][0]/m)): q[e][0]=round(w,1)
    for e in q:
        z=next((k for k in q if 355<=(D(e)-D(k)).days<=376),None)
        if z: q[e][2]=q[z][0]
def unit(prev,v):
    """앞뒤 값과 가장 가까운 단위(1=백만, 1e-3=천, 1e-6=달러)"""
    return min((1,1e-3,1e-6),key=lambda k:abs(log(v*k/prev)))
def old(t,q):
    o=E.old.get(t,{});ref=next((v[0] for e,v in sorted(q.items()) if v[0]),None)
    for e,(c,p,a,b,k,_) in sorted(o.items(),reverse=True):
        if c<=0 or ref is None: continue
        u=unit(ref,c);ref=c*u
        h=next((z for z in q if abs((D(z)-D(e)).days)<20),None)
        v=[round(c*u,1),round(a*u,1),round(p*u,1) if p>0 else None,round(b*u,1),k]
        if h is None: q[e]=v
        elif q[h][2] is None and v[2] and q[h][0] and abs(v[0]/q[h][0]-1)<.03 and q[h][4]==k: q[h][2:4]=v[2:4]
    return q
OPI=U.OPI;NI=U.NI;REV=[U.REV[0],U.REV[2],U.REV[3],U.REV[1]]+U.REV[4:]
def k10(t):
    """사업보고서의 여러 해 실적표: {연도: [(매출, 이익, 종류, 단위 미정, 점수)]}"""
    C={}
    for f in K['O'].get(t,[]):
        fy=int((f['rp'] or f['fd'])[:4])
        for s in f['seg']:
            for m in re.finditer(r'(?:\b(?:19|20)\d\d\b[^A-Za-z0-9]{0,12}(?:\(\d\)\s*)?(?:\|\s*)?){3,}|(?:(?:19|20)\d\d\D{1,40}){3,}',s):
                ys=[int(y) for y in re.findall(r'\b(?:19|20)\d\d\b',m[0])]
                ys=list(dict.fromkeys(ys))
                if len(ys)<3 or len(ys)>11 or abs(ys[0]-ys[1])!=1 or max(ys) not in(fy,fy-1): continue
                b=s[m.end():m.end()+4500];r=o=None
                for P in REV:
                    for g in re.finditer(r'(?<![a-z])(?:'+P+')'+U.TAIL,b[:2600],re.I):
                        if re.search(r'(cost|percent\w*|%)\s+(?:of|and)[^|\d]{0,60}$',b[max(0,g.start()-70):g.start()],re.I): continue
                        v=U.nums(b[g.end():],11)
                        if len(v)>=len(ys) and min(v[:len(ys)])>0: r=v[:len(ys)];at=g.start();break
                    if r: break
                if not r: continue
                for k,Q in(('O',OPI),('N',NI)):
                    for P in Q:
                        for g in re.finditer(r'(?<![a-z])(?:'+P+')'+U.TAIL,b[at:at+3600],re.I):
                            v=U.nums(b[at+g.end():],11)
                            if len(v)>=len(ys) and all(abs(a)<=c*3 for a,c in zip(v,r)) and any(abs(a)>20 for a in v[:len(ys)]): o=(k,v[:len(ys)]);break
                        if o: break
                    if o: break
                for i,y in enumerate(ys): C.setdefault(y,[]).append((r[i],o[1][i] if o else None,o[0] if o else None,fy))
    return C
def ann(t,y,q):
    C=k10(t)
    if not C: return y,0
    e0=min((e for e in y if y[e][0]),default=None)
    md=(e0 or max((f['rp'] for f in K['O'][t] if '-' in (f['rp'] or '')),default='2000-12-31'))[5:]
    ref=y[e0][0] if e0 else None;k0=Counter(v[4] for v in y.values()).most_common(1)[0][0] if y else 'O';Y={}
    for yr in sorted(C,reverse=True):
        L=C[yr];kk=[z for z in L if z[2]==k0] or [z for z in L if z[2]] or L
        if ref is None: ref=max(z[0] for z in kk) and (kk[0][0] if kk[0][0]<1e5 else kk[0][0]/1e3)
        # 단위를 맞춘 뒤 여러 보고서가 가장 많이 말하는 값
        V=[(round(z[0]*(u:=unit(ref,z[0])),1),None if z[1] is None else round(z[1]*u,1),z[2],z[3]) for z in kk];n=Counter(v[:3] for v in V);b=max(V,key=lambda v:(n[v[:3]],v[3]));nr=len({v[3] for v in V if abs(v[0]/b[0]-1)<.01})
        if abs(log(b[0]/ref))>log(4): continue
        # 확인: 보고서 두 건 이상이 같은 매출을 말하거나, 세 분기 합이 그해 매출의 55~90%
        s=[q[z][0] for z in q if 0<=(D(f'{yr}-{md}')-D(z)).days<345 and q[z][0]];ok3=len(s)==3 and .55<sum(s)/b[0]<.9
        if nr<2 and not ok3: BAD.append((t,yr,b[0]));continue
        if len(s)==3 and not ok3:
            for z in [z for z in q if 0<=(D(f'{yr}-{md}')-D(z)).days<345]: BAD.append((t,z,'분기 뺌',q[z][0]));q[z][0]=q[z][2]=None;q[z][1]=q[z][3]=None
        if len({v[1] for v in V})>1 and n[b[:3]]<2: b=(b[0],None,b[2],b[3])
        Y[yr]=b;ref=b[0]
    add=0
    for yr,b in sorted(Y.items()):
        e=f'{yr}-{md}'
        h=next((z for z in y if abs((D(z)-D(e)).days)<40),None)
        if h:
            if y[h][0] is None and y[h][4]==(b[2] or k0): y[h][0]=b[0]
            continue
        p=Y.get(yr-1);y[e]=[b[0],b[1],None,None,b[2] or k0];add+=1
    for e in y:
        v=y[e];pe=next((z for z in y if 340<=(D(e)-D(z)).days<=390),None)
        if pe and v[2] is None: v[2]=y[pe][0]
        if pe and v[3] is None and y[pe][4]==v[4]: v[3]=y[pe][1]
    return y,add
def extra(t):
    """2022 에너지 3종목: k10 의 F (달러)"""
    R={};N={};RY={};NY={}
    for n,u,a,e,v,fm,fd in sorted(K['F'][t],key=lambda z:z[6]):
        if not a: continue
        d=(D(e)-D(a)).days
        if n=='Revenues' or (n!='NetIncomeLoss' and not n.startswith('NetIncomeLossAv')):
            b=R if 80<=d<=100 else RY if 350<=d<=380 else None
            if b is not None and (n=='Revenues' or e not in b): b[e]=v
        elif n=='NetIncomeLoss':
            b=N if 80<=d<=100 else NY if 350<=d<=380 else None
            if b is not None: b[e]=v
    for S,Y in((R,RY),(N,NY)):
        for e in Y:
            if e not in S:
                z=[S.get(e[:4]+m) for m in('-03-31','-06-30','-09-30')]
                if None not in z: S[e]=Y[e]-sum(z)
    f=lambda A,B:{e:[mil(A.get(e)),mil(B.get(e)),mil(pick(A,e)),mil(pick(B,e)),'N'] for e in sorted(A)}
    return f(R,N),f(RY,NY)
out={};chk=[]
for t in sorted({l['t'] for c in X['cycles'] for l in c['L']}):
    b=json.load(open(f'{O}/{t}.json'));lo=str(int(b[0][0][:4])-1)+b[0][0][4:];hi=str(int(b[-1][0][:4])+1)+b[-1][0][4:]
    if t in('CVX','OXY'): q,y=extra(t);c='USD'
    else:
        c=cur(t);q=xb(t,0);y=xb(t,1);fix4(q,y);q=old(t,q);y,n=ann(t,y,q)
        if t in FA:
            u,c2=FU[t]
            a={k:v for k,v in FA[t].items()};z={}
            for k in sorted(a):
                p=E.prior(a,k) if False else next((a[j] for j in a if 340<=(D(k)-D(j)).days<=390),(None,None))
                z[k]=[a[k][0]/u,a[k][1]/u,p[0] and p[0]/u,p[1] if p[1] is None else p[1]/u,'O']
            mx=max(z);y={**{k:v for k,v in y.items() if k>mx and c==c2},**z};c=c2
    # 4분기가 없으면 연간 - 앞 세 분기 (세 분기 합이 연간의 55~88%일 때만)
    for e,v in y.items():
        if v[0] and not any(abs((D(z)-D(e)).days)<20 for z in q):
            s=[z for z in q if 80<=(D(e)-D(z)).days<=290 and q[z][0]]
            if len(s)==3 and .55<sum(q[z][0] for z in s)/v[0]<.88:
                o=None if v[1] is None or any(q[z][1] is None or q[z][4]!=v[4] for z in s) else round(v[1]-sum(q[z][1] for z in s),1);q[e]=[round(v[0]-sum(q[z][0] for z in s),1),o,None,None,v[4]]
    for e,v in q.items():
        z=next((k for k in q if 355<=(D(e)-D(k)).days<=376),None)
        if z and v[2] is None: v[2]=q[z][0]
        if z and v[3] is None and q[z][4]==v[4]: v[3]=q[z][1]
    for k,v in Z.get(t,{}).get('an',{}).items():      # 공시 묶음에 아직 없는 최근 해는 야후 연간
        if v.get('Total Revenue') and c==Z[t].get('cur') and y and k>max(y) and (D(k)-D(max(y))).days<400:
            p=y[max(y)];y[k]=[mil(v['Total Revenue']),mil(v.get('Operating Income')) if p[4]=='O' else mil(v.get('Net Income')),p[0],p[1],p[4]]
    Q=[[e]+v for e,v in sorted(q.items()) if lo<=e<=hi and (v[0] is not None or v[1] is not None)]
    # 같은 분기가 두 번 잡히면 뒤 것 버림
    Q=[v for i,v in enumerate(Q) if not i or (D(v[0])-D(Q[i-1][0])).days>20]
    Yr=[[e]+v for e,v in sorted(y.items()) if str(int(lo[:4])-1)<=e[:4] and e<=hi and v[0]]
    out[t]=dict(cur=c,q=Q,y=Yr)
    for v in Yr:
        s=[z[1] for z in Q if 0<=(D(v[0])-D(z[0])).days<345 and z[1]]
        if len(s)==4 and abs(sum(s)/v[1]-1)>.05: chk.append((t,v[0],v[1],round(sum(s))))
        # 세 분기만 있으면 나머지 한 분기가 말이 되는지
        if len(s)==3 and not .1<(v[1]-sum(s))/v[1]<.5: chk.append((t,v[0],v[1],'3Q',round(sum(s))))
for t,R in RQ.items():      # 그때 발표한 값으로 바꾼다 (build_us_fin.py 의 RQ · RY)
    if t in out:
        for k,w in(('q',R),('y',RY[t])): m={e:[e,r,n,r0,n0,'N'] for e,r,n,r0,n0 in w};out[t][k]=[m.get(v[0],v) for v in out[t][k]]
from datetime import date as _d
for v in out.values():     # 같은 기간이 끝 날짜만 며칠 다르게 두 번 들어온 줄 빼기
    for k,g in(('y',200),('q',45)):
        r=[]
        for x in v.get(k) or []:
            if not(r and (_d.fromisoformat(x[0])-_d.fromisoformat(r[-1][0])).days<g): r.append(x)
        v[k]=r
json.dump(out,open(O+'/qfin.json','w'),separators=(',',':'))
print('뺀 값',len(BAD),*BAD,sep='\n ');print('종목',len(out),'크기',os.path.getsize(O+'/qfin.json')//1024,'KB');print('연간-분기 합 불일치',len(chk),*chk,sep='\n ')
for c in X['cycles']:
    for l in c['L']:
        o=out[l['t']];y=[v[0][:4] for v in o['y']];need=[str(a) for a in range(int(l['s'][:4])-1,min(2025,int(l['p'][:4]))+1)];m=[a for a in need if a not in y];q=[v for v in o['q'] if l['s']<=v[0]<=l['p']]
        if m or not q: print(c['id'],l['t'],'연간 빠짐',m,'구간 분기',len(q))
