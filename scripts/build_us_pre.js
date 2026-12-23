// 미국 주도주 탭: 1999-06 이전 지수 봉과 2000년 이전 IBD 신호 → data/us_leaders/pre.json   실행: node scripts/build_us_pre.js <out_old/index.json>
// 신호 엔진은 build_ibd_signals.js(=dashboard.html)와 같은 것을 쓴다. 1995-06부터 계산하고 2000-01-01 전 신호만 저장.
const fs=require('fs'),path=require('path'),s=fs.readFileSync(path.join(__dirname,'build_ibd_signals.js'),'utf8');
const {signals}=new Function('require','__dirname','process',s.slice(0,s.indexOf('const src=JSON.parse'))+';return {signals};')(require,__dirname,process);
const I=JSON.parse(fs.readFileSync(process.argv[2])),D=JSON.parse(fs.readFileSync(path.join(__dirname,'../data/market_timing_ohlc.json'))).data,o={};
for(const k of ['IXIC','GSPC']){const pre=I[k].map(x=>[x[0].slice(0,4)+'-'+x[0].slice(4,6)+'-'+x[0].slice(6),...x.slice(1)]).filter(x=>x[0]<D[k][0][0]),R=pre.concat(D[k]);
 o[k]={bars:pre,sig:signals(R,1).out.map(([i,c,t])=>[R[i][0],c,t]).filter(x=>x[0]>='1996-06-01'&&x[0]<'2000-01-01')};console.log(k,pre.length,o[k].sig.length,o[k].sig.filter(x=>x[1]==='B1').map(x=>x[0]).join(' '));}
fs.writeFileSync(path.join(__dirname,'../data/us_leaders/pre.json'),JSON.stringify(o));
