/* Dates dashboard: licence and ID expiries, VAT and Corporate Tax deadlines.
   Only names and dates are kept, never ID or passport numbers. Saved in this browser, apart from the books. */
window.DdDates=function({$,esc,toast,give,today,pl}){
const KEY='dd-dates-v1',DAY=864e5,p2=n=>String(n).padStart(2,'0');
// warn = days before the date when it moves to "Act now"; a passport gets six months because visa work often needs that much validity
const KIND={
  licence:{t:'Trade licence',w:'Company',warn:60,done:'Renewed'},vat:{t:'VAT return',w:'Company',warn:28,done:'Filed'},ct:{t:'Corporate Tax return',w:'Company',warn:90,done:'Filed'},
  eid:{t:'Emirates ID',w:'Person',warn:60,done:'Renewed'},passport:{t:'Passport',w:'Person',warn:180,done:'Renewed'},visa:{t:'Residence visa',w:'Person',warn:60,done:'Renewed'},
  estab:{t:'Establishment card',w:'Company',warn:60,done:'Renewed'},lease:{t:'Office lease (Ejari)',w:'Company',warn:90,done:'Renewed'},other:{t:'Something else',w:'Name',warn:30,done:'Done'}};
const isD=d=>/^\d{4}-\d\d-\d\d$/.test(d)&&!isNaN(Date.parse(d)),ms=d=>Date.parse(d+'T00:00:00Z'),iso=n=>new Date(n).toISOString().slice(0,10);
const nice=d=>new Date(ms(d)).toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'});
function addM(d,n){const[y,m,x]=d.split('-').map(Number),last=(a,b)=>new Date(Date.UTC(a,b,0)).getUTCDate(),k=y*12+m-1+n,Y=Math.floor(k/12),M=k%12+1,end=x===last(y,m);return Y+'-'+p2(M)+'-'+p2(end?last(Y,M):Math.min(x,last(Y,M)))}
// VAT: 28th day after the period ends. Corporate Tax: nine months after the period ends.
const due=(x,n=0)=>x.kind==='vat'?iso(ms(addM(x.date,n*x.every))+28*DAY):x.kind==='ct'?addM(addM(x.date,12*n),9):x.date;
const left=x=>Math.round((ms(due(x))-ms(today()))/DAY),state=x=>{const d=left(x);return d<0?'late':d<=KIND[x.kind].warn?'soon':'ok'};
let L=[],old=null,ok=true;
const clean=a=>(Array.isArray(a)?a:[]).filter(x=>x&&KIND[x.kind]&&isD(x.date)).slice(0,500).map((x,i)=>({id:/^[\w-]{1,40}$/.test(x.id)?x.id:'d'+i+Date.now(),kind:x.kind,who:String(x.who||'').slice(0,80),label:String(x.label||'').slice(0,80),date:x.date,every:x.every===1?1:3}));
try{L=clean(JSON.parse(localStorage.getItem(KEY)))}catch(e){}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(L));ok=true}catch(e){ok=false}};
const change=(f,msg)=>{old=JSON.stringify(L);f();save();draw();toast(msg,()=>{L=JSON.parse(old);save();draw()})};
const title=x=>x.kind==='other'&&x.label?x.label:KIND[x.kind].t;
const away=n=>n<0?pl(-n,'day')+' late':n===0?'Today':pl(n,'day')+' left';
const sorted=()=>[...L].sort((a,b)=>left(a)-left(b));
const sub=x=>(x.kind==='vat'?'For the period ending ':x.kind==='ct'?'For the year ending ':'')+(x.kind==='vat'||x.kind==='ct'?nice(x.date)+'. Due ':'Expires ')+nice(due(x));
const subO=x=>x.kind==='other'?'Due '+nice(due(x)):sub(x);
function draw(){
  const s=sorted(),late=s.filter(x=>state(x)==='late').length,soon=s.filter(x=>state(x)==='soon').length;
  $('dh').textContent=!L.length?'Never miss a renewal or tax date':late?pl(late,'date')+' already passed':soon?pl(soon,'date')+' coming up soon':'Nothing urgent. You are on track';
  $('ds').textContent=!L.length?'Tap what you want to track. It takes a few seconds each.':'Next: '+title(s[0])+(s[0].who?', '+s[0].who:'')+', '+nice(due(s[0]))+'.';
  $('dfig').innerHTML=L.length?[['Overdue',late],['Act now',soon],['On track',L.length-late-soon],['Total dates',L.length]].map(([t,n],i)=>`<div${i<2&&n?' class="hot"':''}><b>${n}</b>${t}</div>`).join(''):'';
  $('dcal').hidden=!L.length;
  $('dl').innerHTML=s.map(x=>{const n=left(x),st=state(x),pc=Math.max(3,Math.min(100,100-n/365*100));return `<div class="dt ${st}"><div class="dn"><b>${Math.abs(n)}</b>${n<0?'days late':n===1?'day left':'days left'}</div><div><span class="tg">${st==='late'?'Overdue':st==='soon'?'Act now':'On track'}</span><h3>${esc(title(x))}</h3>${x.who?`<p>${esc(x.who)}</p>`:''}<p class="mut">${esc(subO(x))}</p><div class="dbar"><i style="width:${pc}%"></i></div></div><div class="row"><button class="${st==='ok'?'':'pri'}" data-done="${x.id}">${KIND[x.kind].done}</button><button data-ed="${x.id}">Edit</button></div></div>`}).join('');
  $('dmsg').textContent=ok?'':'This browser is not saving data. Add these dates to your calendar before you leave.';
  // Home strip
  const h=s.filter(x=>state(x)!=='ok').slice(0,3),b=h.length?h:s.slice(0,1);
  $('dhome').innerHTML=`<h2>Coming up</h2>`+(b.length?b.map(x=>`<a href="#dates" class="up ${state(x)}"><span><b>${esc(title(x))}</b>${x.who?'<br>'+esc(x.who):''}</span><span class="num">${nice(due(x))}<br><b>${away(left(x))}</b></span></a>`).join(''):`<a href="#dates" class="up"><span><b>Track your important dates</b><br>Trade licence, VAT, Corporate Tax, Emirates ID, passport</span><span><b>Set up</b></span></a>`);
}
const D=$('dlg');
function form(kind,x,renew){
  const k=KIND[kind],y=+today().slice(0,4),names=[...new Set(L.filter(q=>KIND[q.kind].w===k.w&&q.who).map(q=>q.who))];
  const lab=kind==='vat'?'Last day of the VAT period not yet filed':kind==='ct'?'Last day of the financial year not yet filed':kind==='other'?'Date':'Expiry date';
  D.innerHTML=`<h2>${renew?'New expiry date':x?'Edit '+esc(k.t):'Add '+esc(k.t==='Something else'?'a date':k.t)}</h2><div style="display:grid;gap:14px;margin-top:16px">
  ${kind==='other'?`<label class="f" for="dlab">What is it?<input id="dlab" maxlength="80" value="${esc(x?x.label:'')}" placeholder="Insurance, car registration"></label>`:''}
  <label class="f" for="dwho">${k.w==='Person'?'Whose is it?':k.w==='Company'?'Company name':'For whom? (optional)'}<input id="dwho" maxlength="80" list="dnames" value="${esc(x?x.who:k.w==='Company'&&names.length===1?names[0]:'')}"><datalist id="dnames">${names.map(n=>`<option value="${esc(n)}">`).join('')}</datalist></label>
  ${kind==='vat'?`<label class="f" for="dev">How often do you file?<select id="dev"><option value="3">Every 3 months</option><option value="1"${x&&x.every===1?' selected':''}>Every month</option></select></label>`:''}
  <label class="f" for="dd">${lab}<input type="date" id="dd" value="${x&&!renew?x.date:kind==='ct'&&!x?y+'-12-31':''}"></label></div>
  <p id="dcalc" style="font-weight:700;min-height:24px;margin-top:12px"></p>${k.w==='Person'?'<p class="mut">Do not enter ID or passport numbers. Only the date is needed.</p>':''}
  ${kind==='passport'?'<p class="mut">You get an early warning six months before, because visa renewals and travel often need that much validity.</p>':''}
  <p class="bad" id="derr" role="alert" style="min-height:24px"></p><div class="row"><button class="pri" id="dsv">Save</button><button id="dx">Cancel</button>${x&&!renew?'<button id="drm">Delete</button>':''}</div>`;
  const get=()=>({kind,date:$('dd').value,every:kind==='vat'?+$('dev').value:3}),calc=()=>{const v=get();$('dcalc').textContent=isD(v.date)&&(kind==='vat'||kind==='ct')?'Return and payment due by '+nice(due(v)):''};
  D.oninput=calc;calc();$('dx').onclick=()=>D.close();
  $('dsv').onclick=()=>{const v=get();v.who=$('dwho').value.trim();v.label=kind==='other'?$('dlab').value.trim():'';
    if(!isD(v.date)||+v.date.slice(0,4)<2000||+v.date.slice(0,4)>2100){$('derr').textContent='Choose a date.';return}
    if(renew&&v.date<=x.date){$('derr').textContent='The new date should be after '+nice(x.date)+'.';return}
    D.close();change(()=>{if(x)Object.assign(L.find(q=>q.id===x.id),v);else L.push({id:'d'+Date.now()+Math.random().toString(36).slice(2,7),...v})},title(v)+' saved')};
  if($('drm'))$('drm').onclick=()=>{D.close();change(()=>{L=L.filter(q=>q.id!==x.id)},title(x)+' deleted')};
  D.showModal()}
D.addEventListener('close',()=>{D.oninput=null});
$('dadd').innerHTML=Object.entries(KIND).map(([k,v])=>`<button data-add="${k}">${v.t}</button>`).join('');
$('dadd').addEventListener('click',e=>{if(e.target.dataset.add)form(e.target.dataset.add)});
$('dl').addEventListener('click',e=>{const a=e.target.dataset,x=L.find(q=>q.id===(a.done||a.ed));if(!x)return;if(a.ed)return form(x.kind,x);
  if(x.kind==='vat'||x.kind==='ct'){const nx=addM(x.date,x.kind==='vat'?x.every:12);change(()=>{L.find(q=>q.id===x.id).date=nx},'Filed. Next one is due '+nice(due({...x,date:nx})))}
  else if(x.kind==='other')change(()=>{L=L.filter(q=>q.id!==x.id)},title(x)+' done');else form(x.kind,x,true)});
// Calendar file: repeating returns get several future dates; every event has alerts
const T=s=>String(s).replace(/\\/g,'\\\\').replace(/[;,]/g,'\\$&').replace(/\r?\n/g,' ');
const fold=s=>{let o='',n=0;for(const c of s){const b=new TextEncoder().encode(c).length;if(n+b>73){o+='\r\n ';n=1}o+=c;n+=b}return o};
function ics(){const st=new Date().toISOString().replace(/[-:]|\.\d+/g,''),o=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Dirham Desk//Dates//EN','CALSCALE:GREGORIAN'];
  for(const x of L)for(let i=0;i<(x.kind==='vat'?(x.every===1?12:4):x.kind==='ct'?2:1);i++){const d=due(x,i);
    o.push('BEGIN:VEVENT','UID:'+x.id+'-'+d+'@dirhamdesk','DTSTAMP:'+st,'DTSTART;VALUE=DATE:'+d.replace(/-/g,''),'DTEND;VALUE=DATE:'+iso(ms(d)+DAY).replace(/-/g,''),'SUMMARY:'+T(title(x)+(x.kind==='vat'||x.kind==='ct'||x.kind==='other'?' due':' expires')+(x.who?': '+x.who:'')),'TRANSP:TRANSPARENT');
    for(const a of [KIND[x.kind].warn,7,1])o.push('BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:'+T(title(x)),'TRIGGER:-P'+a+'D','END:VALARM');o.push('END:VEVENT')}
  o.push('END:VCALENDAR');return o.map(fold).join('\r\n')+'\r\n'}
$('dcal').onclick=()=>give('Dirham Desk dates.ics',new Blob([ics()],{type:'text/calendar'}),'dmsg');
document.addEventListener('visibilitychange',()=>{if(!document.hidden)draw()});
draw();
// Documents read by the upload screen: same kind and name replaces the old date
const add=a=>{old=JSON.stringify(L);for(const v of a){const x=clean([v])[0];if(!x)continue;const q=L.find(q=>q.kind===x.kind&&q.kind!=='other'&&q.who.toLowerCase()===x.who.toLowerCase());if(q)Object.assign(q,{date:x.date,every:x.every});else L.push({...x,id:'d'+Date.now()+Math.random().toString(36).slice(2,7)})}save();draw()};
return{KIND,add,undo:()=>{L=JSON.parse(old);save();draw()},all:()=>L,load:a=>{const n=clean(a);if(n.length){L=n;save();draw()}},ics,due,addM};
};
