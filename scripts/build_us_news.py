#!/usr/bin/env python3
"""미국 주도주 날짜별 뉴스 → data/us_leaders/news/<사이클>_<티커|IDX>.json  (2027-01-02 신설)
실행: python3 scripts/build_us_news.py <조사 폴더(key.json · ikey.json · out/)> <수집 폴더(news8k · econ .json.gz)>"""
import json,gzip,sys,os,re
from bisect import bisect_left,bisect_right
from datetime import datetime,timezone,date,timedelta
from zoneinfo import ZoneInfo
W,B=sys.argv[1:3];H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');O=H+'/data/us_leaders/news';os.makedirs(O,exist_ok=True)
K=json.load(open(W+'/key.json'));IK=json.load(open(W+'/ikey.json'));F=json.load(gzip.open(B+'/news8k.json.gz')) if os.path.exists(B+'/news8k.json.gz') else {};E=json.load(gzip.open(B+'/econ.json.gz')) if os.path.exists(B+'/econ.json.gz') else None
for f_ in('news8k_b','news8k_ph'):     # 나중에 더한 종목 · 기간
    for k_,v_ in (json.load(gzip.open(f'{B}/{f_}.json.gz')) if os.path.exists(f'{B}/{f_}.json.gz') else {}).items(): s_={x['u'] for x in F.get(k_,[])};F[k_]=F.get(k_,[])+[x for x in v_ if x['u'] not in s_]
IT={'1.01':'중요 계약','1.02':'계약 종료','1.03':'파산','2.01':'인수 · 매각 완료','2.02':'실적 발표','2.03':'차입','2.05':'구조조정','2.06':'손상차손','3.02':'주식 발행','4.02':'회계 정정','5.02':'임원 변경','5.03':'정관 변경','5.07':'주주총회 결과','7.01':'회사 발표','8.01':'회사 발표','12':'실적 발표','9':'회사 발표','5':'회사 발표','2':'인수 · 매각 완료'}
FM={'10-Q':'분기보고서','10-K':'연간보고서','10-K405':'연간보고서','20-F':'연간보고서','40-F':'연간보고서','6-K':'회사 발표'}
def name(r):
    if r['fm'] in FM: return FM[r['fm']]
    L=[];[L.append(IT[i]) for i in re.split(r'[,\s]+',r['it'] or '') if i in IT and IT[i] not in L];return ' · '.join(L) or '회사 발표'
KS={'실적','가이던스','제품','수주·계약','업황','등급','인수','규제·법','경영','수급','거시','지정학','금리','물가','고용','기타'};bad=[];st={}
def ev(k,key,days):
    p=f'{W}/out/{k}.json'
    if not os.path.exists(p): return None
    o=[];S=set(days);kd={x[0] for x in key}
    for x in json.load(open(p)):
        if x['d'] not in S:
            i=bisect_left(days,x['d'])
            if i<len(days) and x['d']>days[0] and (date.fromisoformat(days[i])-date.fromisoformat(x['d'])).days<=3: bad.append((k,x['d'],'휴장일→',days[i]));x['d']=days[i]
            else: bad.append((k,x['d'],'범위 밖'));continue
        c=x.get('c') if x.get('c') in('확인','추정','지식') and x.get('x') else '미확인'
        k2=(x.get('k') or '기타').split('|')[0].strip();k2=k2 if k2 in KS else {'수주':'수주·계약','계약':'수주·계약','규제':'규제·법'}.get(k2,'기타')
        u=[a for a in (x.get('u') or []) if isinstance(a,str) and a.startswith('http')]
        if c in('확인','추정') and not u: c='지식'
        if c=='확인' and all('sec.gov/' in z for z in u): c='추정'   # 공시만 있고 주가의 이유를 쓴 기사는 없음
        o.append({a:b for a,b in dict(d=x['d'],x=x['x'].strip() if c!='미확인' else '',k=k2,s=int(x.get('s') or 0),c=c,u=u[:3],t=(x.get('t') or '')[:160],m=x.get('m') or '',g=1 if x.get('g') and x.get('x') else 0,gx=(x.get('gx') or '') if x.get('g') else '',key=1 if x['d'] in kd else 0).items() if b not in('',0,[])})
    miss=kd-{x['d'] for x in o};o+=[dict(d=d,k='기타',c='미확인',key=1) for d in miss if d in S]
    o.sort(key=lambda x:x['d']);b={}
    for x in o:
        if x.get('key'): b[x['d']]=b.get(x['d'],0) or bool(x.get('x'))
    st[k]=(len(kd),sum(b.values()),sum(1 for x in o if x.get('x')));return o
I=json.load(open(H+'/data/market_timing_ohlc.json'))['data']['IXIC'];P=json.load(open(H+'/data/us_leaders/pre.json'))['IXIC']['bars'];ND=sorted({r[0] for r in P+I})
ET=ZoneInfo('America/New_York')
for k,v in K.items():
    c,t=k.split('|');D=[r[0] for r in json.load(open(f'{H}/data/us_leaders/{t}.json'))];D=[d for d in D if v['a']<=d<=v['b']];o=ev(f'{c}_{t}',v['key'],D)
    if o is None: continue
    f=[]
    for r in F.get(t,[]):
        a=datetime.fromisoformat(r['at'][:19]).replace(tzinfo=timezone.utc).astimezone(ET);d=str(a.date());i=bisect_left(D,d)
        if i<len(D) and D[i]==d and a.hour>=16: i+=1
        if d>=v['a'] and i<len(D): f.append([D[i],name(r),r['u']])
    u=[];[u.append(x) for x in sorted(f) if not any(y[0]==x[0] and y[1]==x[1] for y in u)]
    json.dump(dict(a=v['a'],b=v['b'],ev=o,f=u),open(f'{O}/{c}_{t}.json','w'),ensure_ascii=False,separators=(',',':'))
# ---------- 경제지표 ----------
def econ():
    R=[]
    if not E: return R
    g=lambda r,s,i=0:float(r[s][i][1]) if s in r and len(r[s])>i else None
    mn=lambda r,s:f"{int(r[s][0][0][5:7])}월"
    sg=lambda v,n=1:f'{round(v,n)+0.0:+.{n}f}%'.replace('+0.0%','0.0%')
    p=B+'/gdp_old.json.gz'   # 2014년 이전 GDP: 실질 GDP 당시 값으로 연율 계산
    if os.path.exists(p):
        old=[dict(d=d,A191RL1Q225SBEA=[[v[0][0],str(round(((float(v[0][1])/float(v[1][1]))**4-1)*100,1))],['','0']]) for d,v in json.load(gzip.open(p)) if len(v)>1]
        n0=next((r['d'] for r in E['gdp'] if 'A191RL1Q225SBEA' in r),'9999');E['gdp']=[r for r in old if r['d']<n0]+[r for r in E['gdp'] if r['d']>=n0]
    last={}
    for n,L in E.items():
        if n not in('jobs','cpi','ppi','pce','retail','gdp'): continue
        for r in L:
            s={'jobs':'PAYEMS','cpi':'CPIAUCSL','ppi':'PPIFIS' if 'PPIFIS' in r else 'PPIFGS','pce':'PCEPI','retail':'RSAFS','gdp':'A191RL1Q225SBEA'}[n]
            if s not in r or len(r[s])<2: continue
            m=r[s][0][0]
            if n!='gdp' and last.get(n)==m: continue   # 수정치만 나온 날
            last[n]=m;y=lambda q:next(((g(r,q)/float(v)-1)*100 for d0,v in r.get(q,[])[1:] if d0==str(int(r[q][0][0][:4])-1)+r[q][0][0][4:]),None);mm=lambda q:(g(r,q)/g(r,q,1)-1)*100
            if n=='jobs': x='고용';z=f"{mn(r,s)} 취업자 {(g(r,s)-g(r,s,1))/10:+.1f}만 명"+(f", 실업률 {g(r,'UNRATE'):.1f}%" if 'UNRATE' in r else '')
            elif n in('cpi','pce'):
                q={'cpi':'CPILFESL','pce':'PCEPILFE'}[n];x={'cpi':'소비자물가(CPI)','pce':'개인소비지출 물가(PCE)'}[n];z=f"{mn(r,s)} 전월비 {sg(mm(s))}"+(f", 전년비 {sg(y(s))}" if y(s) is not None else '')+(f" · 근원 전월비 {sg(mm(q))}"+(f", 전년비 {sg(y(q))}" if y(q) is not None else '') if q in r and len(r[q])>1 else '')
            elif n=='ppi': x='생산자물가(PPI)';z=f"{mn(r,s)} 전월비 {sg(mm(s))}"+(f", 전년비 {sg(y(s))}" if y(s) is not None else '')
            elif n=='retail': x='소매판매';z=f"{mn(r,s)} 전월비 {sg(mm(s))}"
            else:
                gap=(date.fromisoformat(r['d'])-date.fromisoformat(last['gd'])).days if last.get('ga')==m else 99
                if gap<15 or r['d'] in ('2020-09-16','2021-08-20'): continue   # 두 날은 발표일이 아닌데 목록에 잡힌 것   # 같은 발표가 하루 이틀 뒤 다시 잡힌 것
                last['gd']=r['d'];last['gv']=g(r,s);a=m;qn=(int(a[5:7])+2)//3;kk=(a,);last['gn']=last.get('gn',0)+1 if last.get('ga')==a else 1;last['ga']=a
                if last['gn']>3: continue
                x='GDP';z=f"{a[:4]}년 {qn}분기 {['속보치','2차 추정','3차 추정'][last['gn']-1]}: 연율 {sg(g(r,s))}"
            R.append([r['d'],x,z])
    # 금리: 목표금리가 바뀐 날(적용일 → 발표일)
    prev=None
    for d,v in [(a,b) for a,b in E.get('DFEDTAR',[]) if b!='.']+[(a,b) for a,b in E.get('DFEDTARU',[]) if b!='.']:
        v=float(v)
        if prev is not None and v!=prev and d!='2008-12-16':
            a=date.fromisoformat(d);z=str(a-timedelta(1)) if d>='2009-01-01' else d
            R.append([z,'연준 금리',f"기준금리 {'인상' if v>prev else '인하'} {abs(v-prev):.2f}%p → {'상단 ' if d>'2008-12-15' else ''}{v:.2f}%"])
        prev=v
    M=json.load(open(H+'/data/macro_indicators.json'))['ism']['mfg_pmi']['data']
    for i,(d,v) in enumerate(M):
        if d<'1998-08-01' or not i: continue
        a=date.fromisoformat(d);b=str(date(a.year+(a.month==12),a.month%12+1,1));j=bisect_left(ND,b)
        if j<len(ND): R.append([ND[j],'ISM 제조업',f"{a.month}월 {v} (전월 {M[i-1][1]})"])
    return sorted(R)
ER=econ();print('경제지표',len(ER))
for c,v in IK.items():
    D=[d for d in ND if v['a']<=d<=v['b']];o=ev(c+'_IDX',v['key'],D)
    if o is None and not ER: continue
    e=[]
    for d,n,z in ER:
        if not v['a']<=d<=v['b']: continue
        i=bisect_left(D,d)
        if i<len(D): e.append([D[i],n,z])
    json.dump(dict(a=v['a'],b=v['b'],ev=o or [],f=[],e=e),open(f'{O}/{c}_IDX.json','w'),ensure_ascii=False,separators=(',',':'))
print('고친 날짜 · 뺀 항목',len(bad),*bad[:30],sep='\n ')
for k,(a,b,n) in st.items(): print(f'{k}: 큰 날 {a} 중 {b} 설명 ({b/max(1,a)*100:.0f}%), 전체 {n}건')
