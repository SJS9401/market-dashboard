// FTD 규칙을 고친 뒤 실행: 대시보드 시장 사이클 · 마켓 타이밍(차트 · 전략 케이스) · PT별 주도주 흐름 · 전체 그림 [BT] 음영 · 마켓 스쿨 · 박스 전략이
// 같은 FTD 날짜를 내는지 비교한다. 다르면 종료 코드 1.   node scripts/check_ftd_sync.js
const fs=require('fs'),path=require('path'),P=f=>path.join(__dirname,'..',f),rd=f=>fs.readFileSync(P(f),'utf8').replace(/\r\n/g,'\n');
const data=JSON.parse(rd('data/market_timing_ohlc.json')).data;
const cut=(s,a,b)=>{const i=s.indexOf(a);if(i<0)throw new Error('찾을 수 없음: '+a);const j=s.indexOf(b,i+a.length);return s.slice(i,j);};
const D=rd('dashboard.html'),M=rd('Market_timing.html'),T=rd('Test_study.html'),G=rd('Regime_map.html');
const dash=new Function(cut(D,' const P=v=>',"\n fetch('data/market_timing_ohlc.json'")+';return (R,us)=>ftdEng(R,us).FT;')();
const mt=new Function(cut(M,'function thanksgivingFri','let KEY=')+";return (R,us)=>calc(R,us,{thr:1.25,dd:8,re:'dd',stop:'close'}).ftd.map(f=>f.i);")();
const ts=new Function('const PEND={};'+cut(T,'function sma(','function load(code)')+';return R=>calc(R).ftd;')();
const rm=new Function(cut(G,'function calc(R, us)','function regimes(').replace('return { E21','return { FT: trades.map(t => t.fi), E21')+cut(M,'function ema(','function calc(')+';return (R,us)=>calc(R,us).FT;')();
let bad=0;const cmp=(n,a,b)=>{const x=b.filter(d=>!a.includes(d)),y=a.filter(d=>!b.includes(d));if(x.length||y.length)bad++;console.log((x.length||y.length?'✗ ':'✓ ')+n,b.length+'개',x.length||y.length?'추가 '+x.slice(0,5)+' / 빠짐 '+y.slice(0,5):'');};
const F={};for(const [k,us] of [['KS11',0],['IXIC',1]]){const R=data[k].filter(r=>r[0]>='1999-06-01'),d=a=>a.map(i=>R[i][0]);F[k]=d(dash(R,us));console.log(k,'시장 사이클 카드 기준',F[k].length+'개');
 cmp('마켓 타이밍',F[k],d(mt(R,us)));if(!us)cmp('PT별 주도주 흐름',F[k],d(ts(R)));const R2=R.filter(r=>r[0]>='2000-01-01'),base=dash(R2,us).map(i=>R2[i][0]);cmp('전체 그림 [BT] 음영',base,rm(R2,us).map(i=>R2[i][0]));}
{const h=rd('market_school/index.html'),a=h.indexOf('const DATA=')+11,o=JSON.parse(h.slice(a,h.indexOf(';\n',a)));cmp('마켓 스쿨(~'+o.gen+')',F.IXIC.filter(d=>d<=o.gen),o.ftab.map(x=>x.d));
 const g=JSON.parse(rd('data/ibd_signals.json'));for(const k of ['KS11','IXIC'])cmp('전체 그림 B1 '+k+'(~'+g[k].gen+')',F[k].filter(d=>d>='2000-01-01'&&d<=g[k].gen),g[k].sig.filter(x=>x[1]==='B1').map(x=>x[0]));}
{const h=rd('box_strategy/index.html'),l=cut(h,'const FTDD=','\n').replace(/^const FTDD=/,'').replace(/;\s*$/,''),o=JSON.parse(l);for(const k of ['KS11','IXIC']){const L=o.F[k];cmp('박스 전략 '+k,F[k].filter(d=>d>='2026-03-01'&&d<=(o.to||L[L.length-1])),L);}}
process.exit(bad?1:0);
