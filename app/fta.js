/* FTA check: tests the posted books for problems a UAE tax auditor could raise.
   The FTA does not publish how it selects audits, so these are Qaid's own tests, not the FTA's method.
   lv: fix = looks wrong, look = needs proof or an explanation, ok = passed. tax is in fils. */
(function(root){
const Q=root.Qaid,vat=r=>Math.round(Math.abs(r.t.amt)*5/105),day=d=>Date.parse(d)/864e5,sum=(a,f)=>a.reduce((s,x)=>s+f(x),0);
const FOREIGN=/\b(ireland|ie|usa|us|uk|gb|singapore|sgp|netherlands|luxembourg|lux|gmbh|india|china|hong kong|microsoft|google|facebk|facebook|adobe|openai|linkedin|zoom|github|notion|hubspot|dropbox|atlassian|figma)\b/i;
Q.fta=function(S,R,P){
  const reg=S.opt.vatReg,F=[],used=new Set(),post=R.rows.filter(r=>!r.ask),c=r=>Q.CAT[r.cat],cost=r=>c(r).type==='E'||c(r).type==='A';
  const add=(lv,title,why,act,rows,tax,x)=>F.push(Object.assign({lv,title,why,act,rows:rows||[],tax:tax||0},x));
  const take=rows=>rows.filter(r=>!used.has(r.t.id)&&used.add(r.t.id)); // each line's VAT is counted once
  const claims=reg?post.filter(r=>cost(r)&&r.vat==='S5'&&r.t.amt<0):[];
  const test=(rows,lv,title,why,act,okText)=>{const t=take(rows);rows.length?add(lv,title,why,act,rows,sum(t,vat)):add('ok',okText)};
  if(reg){
    test(claims.filter(r=>r.cat==='entertain'),'fix','VAT claimed on entertainment','Input VAT on entertaining non-employees is blocked.','Change the VAT treatment to not recoverable.','No VAT claimed on entertainment');
    test(claims.filter(r=>FOREIGN.test(r.t.desc)),'look','5% claimed from suppliers that look foreign','A foreign supplier with no UAE VAT number does not charge UAE VAT. Reverse charge applies instead.','Look for a UAE tax registration number on the invoice. If there is none, change to reverse charge.','No 5% claims from suppliers that look foreign');
    const lastPaid=new Map(),dup=claims.filter(r=>{const k=r.fp+r.t.amt,p=lastPaid.get(k);lastPaid.set(k,r.t.date);return p&&Math.abs(day(r.t.date)-day(p))<=7});
    test(dup,'fix','VAT claimed twice on a likely duplicate','The same payee and amount appear within seven days.','Move the second payment to supplier advances, or find the second invoice.','No duplicate VAT claims');
    test(post.filter(r=>r.t.amt>0&&c(r).type!=='I'&&!cost(r)&&/\b(inv|invoice|customer|settlement|receipt)\b/i.test(r.t.desc)),'fix','Money in that reads like sales but is not','The bank text mentions an invoice or customer, but the line is not posted as income.','Post it as sales, or keep the document showing why it is not.','No sales-like receipts outside income');
    const noInv=claims.filter(r=>!r.t.inv),t=take(noInv);
    noInv.length?add('look','Input VAT without a confirmed tax invoice','A bank payment does not support a claim. You need a valid tax invoice.','Tick each line once you have seen the invoice.',noInv,sum(t,vat),{tick:'Invoice seen'}):add('ok','Every input VAT claim has a confirmed invoice');
    const ex=post.filter(r=>c(r).type==='I'&&r.vat==='Z'&&!r.t.inv),te=take(ex);
    ex.length?add('look','Zero-rated sales without confirmed proof','If zero rating cannot be proven, the receipt may be treated as including 5% VAT.','Tick once you hold the export evidence, or proof that the customer and service qualify.',ex,sum(te,vat),{tick:'Proof held'}):add('ok','No unproven zero-rated sales');
    const rc=post.filter(r=>r.vat==='RC'&&cost(r)&&!r.t.inv);
    if(rc.length)add('look','Reverse charge lines need supplier documents','Self-invoices are no longer required from 2026, but the supplier invoice must be kept.','Tick once the supplier invoice is on file.',rc,0,{tick:'Document held'});
    P.vatDue<0?add('look','The books show a VAT refund','Refund claims may be reviewed, so expect to support them.','Have the largest invoices ready before filing.'):add('ok','VAT is payable, not refundable');
  }else{
    const s=post.filter(r=>c(r).type==='I'&&(r.vat==='S5'||r.vat==='Z')&&r.t.amt>0);let top=0;
    s.forEach(a=>top=Math.max(top,sum(s.filter(b=>{const d=day(a.t.date)-day(b.t.date);return d>=0&&d<365}),r=>r.t.amt)));
    top>37500000?add('fix','Sales are above the VAT registration threshold','Taxable sales in 12 months pass AED 375,000, but VAT registration is switched off.','Check the registration date and duty now.',s):top>18750000?add('look','Sales are above the voluntary VAT threshold','Taxable sales pass AED 187,500 in 12 months.','Watch the AED 375,000 mandatory threshold.'):add('ok','Sales are below the VAT thresholds');
  }
  const f=S.filed||{};
  if(reg&&f.out!=null&&f.inp!=null){
    const d=P.vatDue-(f.out-f.inp),A=Math.abs(d);
    A<100?add('ok','Filed VAT agrees with the books'):add('fix',d>0?'VAT return is lower than the books':'VAT return is higher than the books','Filed net VAT and the books differ by AED '+(A/100).toLocaleString('en-US',{maximumFractionDigits:0})+'.',d>0?(A>1000000?'Above AED 10,000 underpaid: a voluntary disclosure is due within 20 business days of finding the error.':'At AED 10,000 or less, it can usually be corrected in the next return.'):'Confirm the periods match, then check for sales or claims missing from the books.',[],d>0?d:0,{filed:1});
  }
  if(f.ct!=null){const d=P.revenue-f.ct;Math.abs(d)<=Math.max(100000,Math.abs(P.revenue)*.01)?add('ok','Corporate Tax revenue agrees with the books'):add('fix','Corporate Tax revenue does not match','Reported revenue differs from the books by AED '+(Math.abs(d)/100).toLocaleString('en-US',{maximumFractionDigits:0})+'. Advisers name this VAT to Corporate Tax gap as a common audit trigger.','Prepare a reconciliation covering accruals, exempt income and timing.')}
  const own=post.filter(r=>['capital','drawings','loan'].includes(r.cat)&&!r.t.inv);
  own.length?add('look','Owner and loan movements need paperwork','Without documents, money in can look like undeclared income and money out like disguised salary.','Tick once the loan agreement, resolution or ledger is on file.',own,0,{tick:'Document held'}):add('ok','Owner and loan movements are documented');
  if(P.revenue>270000000||S.opt.sbr&&!P.sbrOk)P.sbrOk?add('look','Revenue is close to the AED 3 million relief limit','One late invoice can remove Small Business Relief.','Check year-end cut-off on an accruals basis.'):S.opt.sbr&&add('fix','Small Business Relief is elected above the limit','Revenue is over AED 3 million.','Switch the election off and compute tax normally.');
  if(R.queue.length)add('look',R.queue.length+' unanswered question'+(R.queue.length>1?'s':''),'Unanswered payments are missing from every tax figure.','Answer them on Home first, then run this check again.');
  if(root.FX&&root.FX.recon(S).some(x=>x.diff))add('fix','Bank does not agree with the statement','Lines may be missing or repeated.','Check the opening balance and re-import the missing dates.');
  const mo=[...new Set(S.tx.map(t=>t.date.slice(0,7)))].sort();
  if(mo.length>1){const n=m=>+m.slice(0,4)*12+ +m.slice(5),gap=n(mo[mo.length-1])-n(mo[0])+1-mo.length;gap?add('look',gap+' month'+(gap>1?'s have':' has')+' no bank lines','A gap can mean a missing statement or a second account.','Import the missing months.'):add('ok','No missing months')}
  const o={fix:0,look:1,ok:2};F.sort((a,b)=>o[a.lv]-o[b.lv]||b.tax-a.tax);
  // A filed difference may be caused by the same lines, so take the larger of the two, not both
  const lines=sum(F.filter(x=>!x.filed),x=>x.tax),filed=sum(F.filter(x=>x.filed),x=>x.tax),tax=Math.max(lines,filed),n=S.months==null?3:S.months;
  const late=Math.round(tax*.14/12*n),vd=Math.round(tax*.01*n);
  return{F,tax,n,late,before:tax+late+vd,after:tax+late+vd+Math.round(tax*.15)};
};
})(window);
