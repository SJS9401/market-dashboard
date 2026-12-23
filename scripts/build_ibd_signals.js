// 전체 그림(data/ibd_signals.json) · IBD 마켓 스쿨 탭(market_school/index.html의 DATA) 신호 생성 — 2026-12-22
// 신호 엔진은 dashboard.html 시장 사이클 카드의 ftdEng · msSig를 그대로 읽어 쓴다 (규칙 수정은 dashboard.html 한 곳에서만).
// 비중 · FTD 표 · 베이스는 기존 마켓 스쿨 탭(2026-12-15 생성본)을 100% 재현하는 것을 확인한 계산식.
// 실행: node scripts/build_ibd_signals.js
const fs=require('fs'),path=require('path'),ROOT=path.join(__dirname,'..'),P=f=>path.join(ROOT,f);
function load(){let s=fs.readFileSync(P('dashboard.html'),'utf8').replace(/\r\n/g,'\n');const i=s.indexOf(' const P=v=>'),j=s.indexOf("\n fetch('data/market_timing_ohlc.json'",i);s=s.slice(i,j);
 const r=(a,b,n=1)=>{if(s.split(a).length!==n+1)throw new Error('dashboard.html 구조 변경: '+a);s=s.split(a).join(b);};
 r("b8[i]='1st 베이스(하락장) 피벗 '","BS.push({n:1,kind:'하락장',st:bear.st,lo:bear.lo,e:i,hi:bear.pv,low:L[bear.lo]});b8[i]='1st 베이스(하락장) 피벗 '");
 r("b8[i]=lab+' 베이스 피벗 '","BS.push({n:cnt,kind:'',st:cur.st,lo:cur.lo,e:i,hi:H[cur.st],low:L[cur.lo]});b8[i]=lab+' 베이스 피벗 '");
 r("  // 분산일\n","  const OB=cur?{st:cur.st,lo:cur.lo,hi:H[cur.st],low:L[cur.lo],n:cnt+1}:bear?{st:bear.st,lo:bear.lo,hi:bear.pv,low:L[bear.lo],n:1}:null;\n");
 r("const b8={},","const BS=[];const b8={},");
 r("{pos,fat,sat,s2}=ftdEng(R,us)","{pos,fat,sat,s2,RD,RT}=ftdEng(R,us)");
 r("const FT=[],HOLD=[],fat={}","const RD=[],RT=[];const FT=[],HOLD=[],fat={}");
 r("d1=c>pc?i:-1;","d1=c>pc?i:-1;if(d1>=0)RD.push(i);");r("if(c>pc){d1=i;","if(c>pc){d1=i;RD.push(i);");r("{st='longw';","{RT.push(i);st='longw';");
 r("return {FT,HOLD,fat,sat,s2,pos};","return {FT,HOLD,fat,sat,s2,pos,RD,RT};");
 r("  return out;};","  return {out,BS,OB,dds:[...dds].sort((a,b)=>a-b),ddc,pos,fat,sat,RD,RT,rng,chg,vu};};");
 return new Function(s+';return {msSig,ema,sma,VNO};')();}
const E=load(),LV=[0,30,55,75,90,100,100,100],r2=v=>v==null?null:Math.round(v*100)/100;
function ema0(a,n){const k=2/(n+1);let e=null;return a.map(v=>e=e==null?v:v*k+e*(1-k));}
function ptOf(R,E21,S50){const L=R.map(x=>x[3]),C=R.map(x=>x[4]),PT=[];let on=false,cl=0,cx=0,s=0;for(let i=1;i<R.length;i++){if(E21[i]==null||S50[i]==null||S50[i-1]==null)continue;cl=L[i]>E21[i]?cl+1:0;cx=E21[i]>S50[i]?cx+1:0;if(!on&&cl>=10&&cx>=5&&S50[i]>S50[i-1]&&C[i]>C[i-1]){on=true;s=i;}else if(on&&E21[i]<S50[i]){on=false;PT.push([s,i-1]);}}if(on)PT.push([s,R.length-1]);return PT;}
function signals(R,us){const C=R.map(x=>x[4]),D=R.map(x=>x[0]),L=R.map(x=>x[3]);const m=E.msSig(R,us?E.ema(C,21):E.sma(C,20),us),out=m.out.slice();
 m.RD.forEach(i=>out.push([i,'RD','랠리 시도 1일차']));m.RT.forEach(i=>out.push([i,'RT','고점 −8% 재추적 시작']));
 for(let i=1;i<R.length;i++){if(m.chg[i]>=0.2&&m.vu[i]&&m.rng[i]>=0.75&&!(us&&E.VNO.IXIC[D[i]]))out.push([i,'B7','매집일 +'+m.chg[i].toFixed(2)+'%']);if(m.ddc[i]<m.ddc[i-1])out.push([i,'B10','분산일 소멸 → '+m.ddc[i]+'개']);}
 out.sort((a,b)=>a[0]-b[0]);return {out,m};}
function expo(R,sig,m,on){const C=R.map(x=>x[4]),by={},SK=new Set(['B7','B10','RD','RT']);sig.forEach(([i,c])=>{if(!SK.has(c))(by[i]=by[i]||[]).push(c);});let lv=0,res=true,fc=null;
 return R.map((_,i)=>{const cap0=on[i]?7:5;if(!m.pos[i]){lv=0;res=true;fc=null;return 0;}if(m.fat[i]){fc=C[i];res=true;}if(res&&fc!=null&&C[i]>=fc*1.0125)res=false;
  for(const c of by[i]||[]){if(c==='S1'||c==='S2'||c==='CB'){lv=0;res=true;}else if(c[0]==='B'){if(c==='B4')res=false;lv=Math.min(res?2:cap0,lv+1);}else{lv=Math.max(0,lv-1);if(!lv)res=true;}}
  lv=Math.min(lv,cap0);return LV[lv];});}
function ftab(R,sig,m,PT,E21){const C=R.map(x=>x[4]),D=R.map(x=>x[0]),n=R.length,F=Object.keys(m.fat).map(Number).sort((a,b)=>a-b);
 return F.map((f,k)=>{const nx=F[k+1]??n;let e=nx<n?nx:n-1,kind=nx<n?'roll':'open';for(let i=f+1;i<=e;i++)if(m.sat[i]&&m.sat[i].i===f){e=i;kind='stop';break;}
  const inn=x=>kind==='open'?x<=e:x<e,w=c=>{const h=sig.find(x=>x[1]===c&&x[0]>=f&&inn(x[0]));return h?h[0]-f+1:null;};
  let strong=null,cc=0;for(let i=f+1;i<=Math.min(e,f+15,n-1);i++){cc=C[i]>E21[i]&&C[i]>C[i-1]?cc+1:0;if(cc>=3){strong=i-f+1;break;}}
  const p=PT.find(x=>x[0]>=f&&inn(x[0]));return {d:D[f],day:m.fat[f].day,chg:+m.fat[f].ch.toFixed(2),b2:w('B2'),b3:w('B3'),strong,b4:w('B4'),b5:w('B5'),pt:p?p[0]-f+1:null,res:[kind,D[e],Math.round((C[e]/C[f]-1)*1000)/10]};});}
const src=JSON.parse(fs.readFileSync(P('data/market_timing_ohlc.json'),'utf8')).data,save=(f,t)=>{fs.writeFileSync(P(f)+'.tmp',t);fs.renameSync(P(f)+'.tmp',P(f));};
// 1) 전체 그림
const js=JSON.parse(fs.readFileSync(P('data/ibd_signals.json'),'utf8')),closed=process.env.KR_DROP;   // KR_DROP=YYYY-MM-DD : 장중 미완성 봉 제외
for(const [k,us,basis] of [['IXIC',1,'IBD 마켓 스쿨 탭과 같은 신호 (21EMA · 50SMA)'],['KS11',0,'나스닥과 같은 규칙 (21EMA → 20SMA · 50SMA → 60SMA)'],['GSPC',1,'나스닥과 같은 규칙 (21EMA · 50SMA) — 미국 주도주 탭용']]){const R=src[k].filter(x=>x[0]>='1999-06-01'&&!(k==='KS11'&&x[0]===closed));const {out}=signals(R,us);
 js[k]={gen:R[R.length-1][0],basis,sig:out.map(([i,c,t])=>[R[i][0],c,t]).filter(x=>x[0]>='2000-01-01')};}
save('data/ibd_signals.json',JSON.stringify(js));
// 2) 마켓 스쿨 탭
const f='market_school/index.html';let h=fs.readFileSync(P(f),'utf8');const a=h.indexOf('const DATA=')+11,b=h.indexOf(';\n',a),o=JSON.parse(h.slice(a,b));
{const R=src.IXIC.filter(x=>x[0]>='1999-06-01'),C=R.map(x=>x[4]),D=R.map(x=>x[0]),e21=E.ema(C,21),s50=E.sma(C,50),{out,m}=signals(R,1),PT=ptOf(R,e21,s50),on=new Array(R.length).fill(0);PT.forEach(([x,y])=>{for(let i=x;i<=y;i++)on[i]=1;});
 const bz=x=>({n:x.n,kind:x.kind,s:D[x.st],lo:D[x.lo],e:D[x.e],hi:x.hi,low:x.low,depth:+((x.low/x.hi-1)*100).toFixed(1),wk:Math.round((x.e-x.st)/5)});
 Object.assign(o,{gen:D[D.length-1],bars:R,e21:ema0(C,21).map(r2),s50:s50.map(r2),s200:E.sma(C,200).map(r2),sig:out.map(([i,c,t])=>[D[i],c,t]),dd:m.dds.map(i=>D[i]),ddc:m.ddc,expo:expo(R,out,m,on),pt:PT.map(p=>p.map(i=>D[i])),
  ftd:Object.values(m.fat).map(x=>({i:x.i,d:D[x.i],day:x.day,chg:+x.ch.toFixed(2),rally:D[x.d1],low:D[x.bot],half:!!x.hf})),ftab:ftab(R,out,m,PT,e21),bases:m.BS.map(bz),open_base:m.OB&&{s:D[m.OB.st],lo:D[m.OB.lo],hi:m.OB.hi,low:m.OB.low,n:m.OB.n}});
 h=h.slice(0,a)+JSON.stringify(o)+h.slice(b);h=h.replace(/데이터 \d{4}-\d\d-\d\d까지/,'데이터 '+o.gen+'까지');save(f,h);}
console.log('IXIC',js.IXIC.gen,js.IXIC.sig.length,'KS11',js.KS11.gen,js.KS11.sig.length,'GSPC',js.GSPC.gen,js.GSPC.sig.length);
