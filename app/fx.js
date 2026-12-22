/* Several bank accounts and currencies in one set of AED books.
   AED amounts are in fils (1/100). Foreign amounts and balances are in thousandths, because BHD, KWD and OMR use three decimals.
   S.acc = [{id,name,cur,open}], S.fx = {EUR:{d:{'2026-10-01':4.147374}, m:{'2026-10':4.15}}, USD:{all:3.6725}}, t.acc, t.fa = foreign amount */
(function(root){
const Q=root.Qaid,DAY=864e5,ms=d=>Date.parse(d+'T00:00:00Z');
const NAME={USD:'US Dollar',EUR:'Euro',GBP:'GB Pound',SAR:'Saudi Riyal',QAR:'Qatari Riyal',OMR:'Omani Rial',BHD:'Bahrani Dinar',KWD:'Kuwaiti Dinar',INR:'Indian Rupee',PKR:'Pakistan Rupee',CNY:'Chinese Yuan',JPY:'Japanese Yen',CHF:'Swiss Franc',CAD:'Canadian Dollar',AUD:'Australian Dollar',SGD:'Singapore Dollar',HKD:'Hongkong Dollar',TRY:'Turkish Lira',EGP:'Egypt Pound',JOD:'Jordan Dinar',LKR:'Sri Lanka Rupee',BDT:'Bangladesh Taka',PHP:'Philippine Piso',NPR:'Nepalese rupee',ZAR:'South Africa Rand',SEK:'Swedish Krona',NOK:'Norwegian Krone',DKK:'Danish Krone',MYR:'Malaysia Ringgit',THB:'Thai Baht',NZD:'NewZealand Dollar',RUB:'Russia Rouble',KES:'Kenya Shilling',PLN:'Polish Zloty'};
const LABEL={BHD:'Bahraini Dinar',PKR:'Pakistani Rupee',HKD:'Hong Kong Dollar',GBP:'British Pound',EGP:'Egyptian Pound',NZD:'New Zealand Dollar'};
const codes=['AED',...Object.keys(NAME)],label=c=>c==='AED'?'UAE Dirham':LABEL[c]||NAME[c],scale=c=>c==='AED'?100:1000;
const byName=Object.fromEntries(Object.entries(NAME).map(([k,v])=>[v.toLowerCase(),k]));byName['bahraini dinar']='BHD';byName['pound sterling']='GBP';
// Central Bank file: "01-Oct-2026 US Dollar 3.6725", one per line
function parseRates(text){const o={};let n=0;for(const x of text.matchAll(/(\d{2}-[A-Za-z]{3}-\d{4})[ \t|]+([A-Za-z][A-Za-z \-]*?)[ \t|]+(\d+\.\d+)/g)){const c=byName[x[2].replace(/\s+/g,' ').trim().toLowerCase()],d=Q.date(x[1]),r=+x[3];if(c&&d&&r>0){(o[c]=o[c]||{})[d]=r;n++}}return{rates:o,n}}
// Exact day, else the last published day within a week (weekends, holidays), else the month's rate, else a fixed rate
function rate(fx,c,d){if(c==='AED')return 1;const f=fx[c];if(!f)return null;if(f.d)for(let i=0;i<8;i++){const r=f.d[new Date(ms(d)-i*DAY).toISOString().slice(0,10)];if(r)return r}return f.m&&f.m[d.slice(0,7)]||f.all||null}
const toAED=(f,r)=>Math.round(f/10*r),acc=(S,id)=>S.acc.find(a=>a.id===id)||S.acc[0];
function pairs(S){ // money leaving one of your accounts and reaching another within four days
  const M=new Map(),free=S.tx.filter(t=>!t.cat&&!t.nx),I=free.filter(t=>t.amt>0),C=[];
  for(const a of free)if(a.amt<0)for(const b of I){if((a.acc||'a1')===(b.acc||'a1'))continue;const dd=Math.abs(ms(a.date)-ms(b.date))/DAY;if(dd>4)continue;
    const ca=acc(S,a.acc).cur,cb=acc(S,b.acc).cur,g=ca===cb?((a.fa||a.amt)===-(b.fa||b.amt)?0:1):Math.abs(a.amt+b.amt)/Math.abs(a.amt);if(g<=(ca===cb?0:.025))C.push([g+dd/1000,a,b])}
  C.sort((x,y)=>x[0]-y[0]);for(const[,a,b]of C)if(!M.has(a.id)&&!M.has(b.id)){M.set(a.id,b.id);M.set(b.id,a.id)}return M}
function prep(S){
  S.xopen=0;S.auto=[];const last=S.tx.length?S.tx[S.tx.length-1].date:null,by={};
  for(const t of S.tx)(by[t.acc||'a1']=by[t.acc||'a1']||[]).push(t);
  for(const a of S.acc){const L=by[a.id]||[];if(a.cur==='AED'){if(a.id!=='a1')S.xopen+=a.open||0;continue}
    if(!L.length)continue;const r0=rate(S.fx,a.cur,L[0].date)||0,o=toAED(a.open||0,r0);S.xopen+=o;let f=a.open||0,k=o;
    for(const t of L){t.amt=toAED(t.fa,rate(S.fx,a.cur,t.date)||0)||Math.sign(t.fa);f+=t.fa;k+=t.amt}
    const d=toAED(f,rate(S.fx,a.cur,L[L.length-1].date)||0)-k;if(d)S.auto.push({date:L[L.length-1].date,memo:'Exchange difference on '+a.name,L:[['BANK',d],['fx',-d]]})}
  const id=new Map(S.tx.map(t=>[t.id,t]));
  for(const t of S.tx)if(t.amt<0&&t.pair&&t.cat==='transfer'){const q=id.get(t.pair);if(q&&q.cat==='transfer'&&q.pair===t.id){const d=t.amt+q.amt;if(d)S.auto.push({date:t.date>q.date?t.date:q.date,memo:'Exchange difference on a transfer between your accounts',L:[['transfer',d],['fx',-d]]})}}
  S.pairs=S.acc.length>1?pairs(S):null}
function recon(S){return S.acc.map(a=>{const L=S.tx.filter(t=>(t.acc||'a1')===a.id),open=a.id==='a1'?S.opening:a.open||0,close=L.reduce((s,t)=>s+(a.cur==='AED'?t.amt:t.fa),open);let st=null;for(const t of L)if(t.bal!=null)st=t.bal;
  const r=L.length?rate(S.fx,a.cur,L[L.length-1].date):null;return{a,n:L.length,open,close,st,diff:st==null?null:close-st,r,aed:a.cur==='AED'?close:toAED(close,r||0)}}).filter(x=>x.n||x.open)}
function guess(g,file){ // currency named near the top of the statement, in its headings or in the file name
  const d=Q.detect(g),top=((g.meta||'')+'\n'+g.slice(0,Math.max(0,d.row)+1).map(r=>r.join(' ')).join('\n')).slice(0,4000),ok=c=>codes.includes(c)?c:null;
  const m=top.match(/(?:currency|ccy)[^A-Za-z]{0,12}([A-Za-z]{3})\b/i);if(m&&ok(m[1].toUpperCase()))return m[1].toUpperCase();
  for(const t of[top,String(file||'').toUpperCase().replace(/[^A-Z]+/g,' ')]){const f=[...new Set((t.match(/\b[A-Z]{3}\b/g)||[]).filter(ok))];if(f.length===1)return f[0]}return null}
const fmt=(c,v)=>c+' '+new Intl.NumberFormat('en-US',{minimumFractionDigits:2,maximumFractionDigits:3}).format(v/scale(c));
root.FX={codes,label,scale,parseRates,rate,prep,recon,guess,fmt,acc,toAED};
})(window);
