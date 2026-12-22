/* Qaid engine: bank lines in, double-entry journals out.
   Money is held in fils (integers). In a journal line, debit is positive and credit is negative.

   1. classify()  probability of every account for a bank line, from seed words plus the user's own answers
   2. post()      double entry with UAE VAT and Corporate Tax treatment
   3. exposure()  expected AED cost of being wrong = sum over alternatives of p x (tax difference + 1% of amount)
   4. flags()     duplicates, outliers, large cash
   5. run()       posts what is safe, parks the rest in suspense, and ranks questions by AED at stake            */
(function (root) {
const VAT = {
  S5: 'Standard rated 5%', RC: 'Reverse charge', Z: 'Zero rated', X: 'Exempt',
  B: '5% paid, not recoverable', O: 'Out of scope'
};
// id, name, type (I income, E expense, A asset, L liability, Q equity), usual direction, VAT, share deductible/taxable, seed words
const RAW = [
['sales','Sales, UAE','I','in','S5',1,'inward|receipt|invoice|inv|pos settlement|merchant settlement|network intl|cheque deposit|customer|stripe|telr|paytabs|tabby|tamara'],
['export','Sales, exports','I','in','Z',1,'swift inward|export|overseas client|foreign inward'],
['interest_in','Interest and other income','I','in','X',1,'interest credit|profit credit|interest earned|cashback|dividend'],
['capital','Owner capital introduced','Q','in','O',0,'capital|shareholder deposit|capital injection|share capital'],
['loan','Loans received and repaid','L','both','O',0,'loan disbursement|loan principal|loan repayment|principal|finance disbursement'],
['cogs','Purchases for resale','E','out','S5',1,'supplier|supplies|trading llc|wholesale|goods|raw material|stock purchase'],
['subcon','Subcontractors and freelancers','E','out','S5',1,'subcontractor|freelance|freelancer|outsourcing|contractor'],
['salary','Salaries and wages','E','out','O',1,'wps|salary|salaries|payroll|wages|sif|gratuity|leave salary'],
['rent','Office and warehouse rent','E','out','S5',1,'rent|office rent|warehouse rent|ejari|lease|properties|landlord|regus|wework'],
['utility','Electricity and water','E','out','S5',1,'dewa|sewa|addc|aadc|fewa|etihad water|empower|tabreed|electricity'],
['telecom','Phone and internet','E','out','S5',1,'etisalat|du telecom|emirates integrated|eitc|e& uae|virgin mobile|internet'],
['software_f','Foreign software and cloud','E','out','RC',1,'microsoft|google workspace|adobe|zoom|slack|openai|anthropic|github|notion|hubspot|dropbox|canva|atlassian|figma|godaddy|shopify'],
['software_l','Local software and IT','E','out','S5',1,'zoho|it support|computer repair|hosting uae|it services'],
['ads_f','Foreign online advertising','E','out','RC',1,'facebk|facebook|meta ads|google ads|linkedin|tiktok ads|snap inc'],
['ads_l','Local marketing and printing','E','out','S5',1,'printing|signage|marketing|advertising|branding|exhibition|dubizzle|bayut|property finder'],
['fuel','Fuel and vehicle running','E','out','S5',1,'enoc|eppco|adnoc|emarat|fuel|petrol|car service|garage|tyre'],
['toll','Government fees and tolls','E','out','O',1,'salik|darb|rta|parking|mawaqif|mohre|tasheel|amer|gdrfa|icp|economic development|ded|dubai municipality|trade licence|trade license|attestation|visa fee|typing|smart dubai|dubaipay|emirates id'],
['travel','Flights and travel','E','out','Z',1,'emirates airline|flydubai|air arabia|etihad airways|booking com|careem|uber|taxi|airways'],
['courier','Courier and freight','E','out','S5',1,'aramex|dhl|fedex|emirates post|freight|shipping|clearing|cargo|courier'],
['insurance','Insurance','E','out','S5',1,'insurance|takaful|daman|sukoon|axa|orient insurance|medical insurance'],
['prof','Professional and legal fees','E','out','S5',1,'audit|auditors|legal|advocates|consultancy|consultants|accounting|notary|tax agent'],
['bank','Bank charges','E','out','S5',1,'charges|bank charge|service charge|commission|swift charge|fee|vat on charges|monthly fee|cheque book'],
['interest_out','Interest paid','E','out','X',1,'loan interest|interest debit|overdraft interest|interest charged|profit charge'],
['office','Office supplies','E','out','S5',1,'stationery|office supplies|amazon ae|amazon|noon|lulu|carrefour|ikea|sharaf|ace hardware'],
['entertain','Client entertainment','E','out','B',.5,'restaurant|cafe|hotel|dining|catering|steakhouse|lounge|grill|talabat|deliveroo|entertainment'],
['repairs','Repairs and maintenance','E','out','S5',1,'maintenance|repair|cleaning|pest control|ac service|facilities'],
['fines','Fines and penalties','E','out','O',0,'fine|fines|penalty|penalties|traffic fine|violation'],
['donation','Donations, not approved bodies','E','out','O',0,'donation|charity|zakat|sadaqah'],
['asset','Equipment and fixed assets','A','out','S5',0,'equipment|machinery|furniture|laptop|laptops|vehicle purchase|motors'],
['deposit','Deposits and supplier advances','A','both','O',0,'security deposit|advance payment|refundable|deposit paid'],
['drawings','Owner drawings','Q','out','O',0,'drawings|owner|personal|school fee|school fees|tuition'],
['vat_pay','VAT paid to or from the FTA','L','both','O',0,'fta vat|vat payment|vat 201|federal tax authority vat'],
['ct_pay','Corporate Tax paid','L','out','O',0,'corporate tax|fta corporate|ct payment'],
['transfer','Transfers between own accounts','A','both','O',0,'own account|self transfer|between accounts|internal transfer|credit card payment|card payment']
];
const CATS = RAW.map(r => ({ id: r[0], name: r[1], type: r[2], dir: r[3], vat: r[4], ct: r[5], seeds: r[6].split('|') }));
const CAT = Object.fromEntries(CATS.map(c => [c.id, c]));
const EXTRA = {
  BANK: { name: 'Bank', type: 'A', ct: 0 }, VOUT: { name: 'Output VAT', type: 'L', ct: 0 },
  VIN: { name: 'Input VAT', type: 'A', ct: 0 }, SUSP: { name: 'Suspense, waiting for your answer', type: 'A', ct: 0 },
  accrual: { name: 'Accruals and payables', type: 'L', ct: 0 }, receivable: { name: 'Trade receivables', type: 'A', ct: 0 },
  prepay: { name: 'Prepayments', type: 'A', ct: 0 }, accdep: { name: 'Accumulated depreciation', type: 'A', ct: 0 },
  fx: { name: 'Exchange gain or loss', type: 'E', ct: 1 },
  deprec: { name: 'Depreciation', type: 'E', ct: 1 }, opening: { name: 'Opening equity', type: 'Q', ct: 0 }
};
const ACC = Object.assign({}, CAT, EXTRA);

const NOISE = new Set(('the of and for to from by ref no nr trf tfr transfer pos purchase card visa debit credit dr cr aed usd eur gbp uae dubai ae are abu dhabi sharjah llc l c fze fzco fzc fz dmcc ltd limited inc co company ' +
  'ipp ips aani fts uaefts mobn ibft online banking payment pymt pmt txn transaction value date b o via mr ms mrs').split(' '));
function words(s) {
  return String(s).toLowerCase().replace(/l\.?l\.?c\.?/g, ' ').replace(/[^a-z0-9& ]+/g, ' ').split(/\s+/)
    .filter(w => w && !/^\d+$/.test(w) && !(/\d/.test(w) && w.length > 3));
}
function features(desc) {
  const all = words(desc), f = new Set();
  all.forEach((w, i) => {
    if (w.length > 1) f.add(w);
    if (i) f.add(all[i - 1] + ' ' + w);
    if (i > 1) f.add(all[i - 2] + ' ' + all[i - 1] + ' ' + w);
  });
  const key = all.filter(w => !NOISE.has(w) && w.length > 1).slice(0, 3).join(' ') || all.slice(0, 3).join(' ') || 'no description';
  return { list: [...f], fp: key };
}

const ALPHA = 0.01, K = CATS.length;
function train(learn) {
  const W = new Map(), memory = new Map();
  const add = (tok, cat, w) => { let m = W.get(tok); if (!m) W.set(tok, m = { _: 0 }); m[cat] = (m[cat] || 0) + w; m._ += w; };
  // Phrases beat single words: "office rent" says more than "office"
  CATS.forEach(c => c.seeds.forEach(s => add(s, c.id, 1 + .8 * (s.split(' ').length - 1))));
  (learn || []).forEach(l => {
    const f = features(l.desc);
    f.list.forEach(t => { if (!t.split(' ').every(w => NOISE.has(w))) add(t, l.cat, .6); });
    add('=' + l.dir + ':' + f.fp, l.cat, 5);
    memory.set(l.dir + ':' + f.fp, (memory.get(l.dir + ':' + f.fp) || 0) + 1);
  });
  return { W, memory };
}
function classify(t, model) {
  const dir = t.amt > 0 ? 'in' : 'out', f = features(t.desc);
  const toks = f.list.concat('=' + dir + ':' + f.fp), why = {};
  const score = CATS.map(c => {
    // Direction prior: refunds happen, so the wrong direction is unlikely, not impossible
    let s = c.dir === 'both' ? -.7 : c.dir === dir ? 0 : -4;
    for (const tok of toks) {
      const m = model.W.get(tok); if (!m) continue;
      const g = Math.log(((m[c.id] || 0) + ALPHA) / (m._ + ALPHA * K) * K);
      s += g;
      if (g > 0 && (!why[c.id] || g > why[c.id].g)) why[c.id] = { g, tok };
    }
    return s;
  });
  const top = Math.max(...score), e = score.map(s => Math.exp(s - top)), sum = e.reduce((a, b) => a + b, 0);
  const seen = model.memory.get(dir + ':' + f.fp) || 0;
  // Never fully certain. The floor shrinks as you confirm the same payee, so a big one-off always gets asked.
  const eps = .01 / (1 + seen);
  const p = CATS.map((c, i) => ({ id: c.id, p: (1 - eps) * e[i] / sum + eps / K, why: why[c.id] ? why[c.id].tok : '' })).sort((a, b) => b.p - a.p);
  return { p, fp: f.fp, dir, seen };
}

function post(amt, cat, vat, opt) {
  const c = CAT[cat], L = [['BANK', amt]], s = amt > 0 ? 1 : -1, a = Math.abs(amt);
  const code = opt.vatReg ? vat || c.vat : 'O';
  if (code === 'S5') {
    const v = Math.round(a * 5 / 105) * s;
    L.push([cat, -(amt - v)], [c.type === 'I' ? 'VOUT' : 'VIN', -v]);
  } else if (code === 'RC' && c.type !== 'I') {
    const v = Math.round(a * .05) * s;
    L.push([cat, -amt], ['VIN', -v], ['VOUT', v]);
  } else L.push([cat, -amt]);
  return L;
}
function taxOf(lines, opt) {
  let vat = 0, profit = 0;
  for (const [id, x] of lines) {
    if (id === 'VOUT' || id === 'VIN') vat -= x;
    const A = ACC[id]; if (A.type === 'I' || A.type === 'E') profit -= x * A.ct;
  }
  return vat + (opt.sbr ? 0 : profit * .09);
}
function exposure(t, pr, opt) {
  const best = pr[0].id, base = taxOf(post(t.amt, best, t.vat, opt), opt);
  let x = 0;
  for (const q of pr) if (q.id !== best)
    x += q.p * (Math.abs(taxOf(post(t.amt, q.id, null, opt), opt) - base) + .01 * Math.abs(t.amt));
  return x;
}

const day = d => Math.round(Date.parse(d + 'T00:00:00Z') / 864e5);
const median = a => { const b = [...a].sort((x, y) => x - y), m = b.length >> 1; return b.length % 2 ? b[m] : (b[m - 1] + b[m]) / 2; };
function flags(rows) {
  const by = {};
  rows.forEach(r => (by[r.dir + ':' + r.fp] = by[r.dir + ':' + r.fp] || []).push(r));
  for (const g of Object.values(by)) {
    const s = [...g].sort((a, b) => a.t.date < b.t.date ? -1 : a.t.date > b.t.date ? 1 : a.t.id - b.t.id), seen = new Map();
    let m = 0, mad = 1; // group figures are worked out once, so long statements stay fast
    if (g.length >= 5) { const o = g.map(q => Math.log(Math.abs(q.t.amt) || 1)); m = median(o); mad = Math.max(.12, 1.4826 * median(o.map(v => Math.abs(v - m)))); }
    s.forEach(r => {
      if (r.dir === 'out' && Math.abs(r.t.amt) >= 10000) {
        const prev = seen.get(r.t.amt);
        if (prev && day(r.t.date) - day(prev) <= 7) r.flags.push({ k: 'dup', text: 'Same payee and amount as ' + prev + '. Possible duplicate payment.' });
        seen.set(r.t.amt, r.t.date);
      }
      if (g.length >= 5 && (Math.log(Math.abs(r.t.amt) || 1) - m) / mad > 4)
        r.flags.push({ k: 'outlier', text: 'About ' + Math.round(Math.abs(r.t.amt) / Math.exp(m)) + ' times the usual amount for this payee.' });
    });
  }
  rows.forEach(r => {
    if (Math.abs(r.t.amt) >= 5500000 && /\bcash\b|\bcdm\b/i.test(r.t.desc))
      r.flags.push({ k: 'cash', text: 'Cash of AED 55,000 or more. If the client is a DNFBP, check the goAML reporting duty.' });
  });
}

function run(S) {
  const opt = S.opt, model = train(S.learn), tol = opt.tol * 100;
  const memo = new Map(), sort = t => { const k = (t.amt > 0 ? '+' : '-') + t.desc; let c = memo.get(k); if (!c) memo.set(k, c = classify(t, model)); return c; };
  const rows = S.tx.map(t => {
    const c = sort(t), done = !!t.cat;
    const r = { t, fp: c.fp, dir: c.dir, seen: c.seen, p: c.p, flags: [], done };
    r.cat = done ? t.cat : c.p[0].id;
    r.conf = done ? 1 : c.p[0].p;
    r.x = done ? 0 : exposure(t, c.p, opt);
    return r;
  });
  flags(rows);
  const byId = S.pairs && S.pairs.size ? new Map(rows.map(r => [r.t.id, r])) : null;
  if (byId) rows.forEach(r => { const o = S.pairs.get(r.t.id); if (o) { r.pair = byId.get(o); r.flags.unshift({ k: 'xfer', text: 'This may be a move between your own accounts.' }); } });
  rows.forEach(r => {
    r.ask = !r.done && (r.x > tol || r.flags.length > 0);
    r.vat = r.t.vat || CAT[r.cat].vat;
    r.lines = r.ask ? [['BANK', r.t.amt], ['SUSP', -r.t.amt]] : post(r.t.amt, r.cat, r.t.vat, opt);
    r.why = r.done ? 'You decided this' : r.seen ? 'Learned from your earlier answer' : r.p[0].why ? 'Matched "' + r.p[0].why.replace(/^=\w+:/, '') + '"' : 'No known words';
  });
  // One question per payee; flagged lines get their own question
  const Q = new Map();
  rows.filter(r => r.ask).forEach(r => {
    const k = r.pair ? 'x' + Math.min(r.t.id, r.pair.t.id) : r.flags.length ? 'f' + r.t.id : r.dir + ':' + r.fp;
    if (!Q.has(k)) Q.set(k, { key: k, rows: [], x: 0, flags: r.flags, p: r.p, fp: r.fp, dir: r.dir, pair: !!r.pair });
    const q = Q.get(k); q.rows.push(r); q.x += r.x;
  });
  const queue = [...Q.values()].sort((a, b) => b.x - a.x);
  const bal = {}; const add = L => L.forEach(([id, x]) => bal[id] = (bal[id] || 0) + x);
  rows.forEach(r => add(r.lines));
  const open = S.opening + (S.xopen || 0);
  if (open) add([['BANK', open], ['opening', -open]]);
  (S.auto || []).forEach(j => add(j.L));
  (S.adj || []).forEach(j => add([[j.dr, j.amt], [j.cr, -j.amt]]));
  return { rows, queue, bal, model };
}

function reports(S, R) {
  const opt = S.opt, bal = R.bal, box = { b1: 0, v1: 0, b3: 0, v3: 0, b4: 0, b5: 0, b9: 0, v9: 0 };
  if (opt.vatReg) R.rows.forEach(r => {
    if (r.ask) return;
    const c = CAT[r.cat], get = id => r.lines.filter(l => l[0] === id).reduce((a, l) => a + l[1], 0);
    if (c.type === 'I') {
      const n = -get(r.cat);
      if (r.vat === 'S5') { box.b1 += n; box.v1 -= get('VOUT'); } else if (r.vat === 'Z') box.b4 += n; else if (r.vat === 'X') box.b5 += n;
    } else if (c.type === 'E' || c.type === 'A') {
      if (r.vat === 'S5') { box.b9 += get(r.cat); box.v9 += get('VIN'); }
      if (r.vat === 'RC') { box.b3 += get(r.cat); box.v3 += get('VIN'); }
    }
  });
  let revenue = 0, cost = 0, taxable = 0; const addback = [];
  for (const id in bal) {
    const A = ACC[id], v = -bal[id];
    if (A.type === 'I') revenue += v; if (A.type === 'E') cost -= v;
    if (A.type === 'I' || A.type === 'E') { taxable += v * A.ct; if (A.ct < 1 && v) addback.push([A.name, -v * (1 - A.ct)]); }
  }
  const sbrOk = revenue <= 3e8, relief = opt.sbr && sbrOk;
  const ct = relief ? 0 : Math.round(Math.max(0, taxable - 37500000) * .09);
  return { box, vatDue: box.v1 + box.v3 - box.v9 - box.v3, revenue, cost, profit: revenue - cost, taxable, addback, ct, sbrOk, relief,
    sum: Object.values(bal).reduce((a, b) => a + b, 0), risk: R.queue.reduce((a, q) => a + q.x, 0) };
}

/* ---------- statement reading ---------- */
function parseCSV(text) {
  text = text.replace(/^\uFEFF/, '');
  const head = text.slice(0, 3000), n = d => head.split(d).length;
  const sep = n('\t') > 3 && n('\t') >= n(',') / 2 ? '\t' : n(';') > n(',') ? ';' : ',';
  const out = []; let row = [], cur = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (q) { if (ch === '"') { if (text[i + 1] === '"') { cur += '"'; i++; } else q = false; } else cur += ch; }
    else if (ch === '"' && !cur.trim()) { q = true; cur = ''; }
    else if (ch === sep) { row.push(cur); cur = ''; }
    else if (ch === '\n') { row.push(cur); out.push(row); row = []; cur = ''; }
    else if (ch !== '\r') cur += ch;
  }
  if (cur || row.length) { row.push(cur); out.push(row); }
  return out.filter(r => r.some(c => String(c).trim()));
}
function money(v, sc = 100) {
  if (typeof v === 'number') return Math.round(v * sc);
  let s = String(v == null ? '' : v).trim(); if (!s) return null;
  const neg = /^\(.*\)$/.test(s) || /-/.test(s) || /\bdr\b/i.test(s);
  s = s.replace(/[^\d.,]/g, '');
  if (/,\d{1,2}$/.test(s)) s = s.replace(/\./g, '').replace(',', '.'); // 1.234,56
  s = s.replace(/,/g, ''); if (!s || isNaN(+s)) return null;
  return Math.round(+s * sc) * (neg ? -1 : 1);
}
const MON = 'jan feb mar apr may jun jul aug sep oct nov dec'.split(' ');
function date(v, us) {
  let y, m, d, x; const p = n => String(n).padStart(2, '0');
  if (v instanceof Date) { y = v.getFullYear(); m = v.getMonth() + 1; d = v.getDate(); }
  else {
    const s = String(v == null ? '' : v).trim();
    if (typeof v === 'number' && v > 30000 && v < 80000) { const D = new Date(Math.round((v - 25569) * 864e5)); y = D.getUTCFullYear(); m = D.getUTCMonth() + 1; d = D.getUTCDate(); }
    else if (x = s.match(/^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})/)) [, y, m, d] = x.map(Number);
    else if (x = s.match(/^(\d{1,2})[-/. ](\d{1,2})[-/. ](\d{2,4})/)) { [, d, m, y] = x.map(Number); if (us) [d, m] = [m, d]; }
    else if (x = s.match(/^(\d{1,2})[-/. ]?([a-z]{3})[a-z]*[-/., ]*(\d{2,4})/i)) { d = +x[1]; m = MON.indexOf(x[2].toLowerCase()) + 1; y = +x[3]; }
    else return null;
  }
  if (y < 100) y += 2000;
  const D = new Date(Date.UTC(y, m - 1, d));
  return m >= 1 && m <= 12 && D.getUTCDate() === d && D.getUTCMonth() === m - 1 ? y + '-' + p(m) + '-' + p(d) : null;
}
function detect(grid) {
  const pats = { date: /date/i, desc: /desc|narrat|particular|detail|remark|payee|transaction$/i, debit: /debit|withdraw|paid out|money out|^dr$/i, credit: /credit|deposit|paid in|money in|^cr$/i, amount: /amount/i, balance: /balance/i, cur: /^(currency|ccy|curr\.?)$/i };
  let best = { row: -1, n: 0, map: {} };
  grid.slice(0, 40).forEach((r, i) => {
    const map = {}; let n = 0;
    for (const k of ['cur', 'date', 'debit', 'credit', 'balance', 'amount', 'desc']) {
      const j = r.findIndex((c, j) => pats[k].test(String(c).trim()) && String(c).length < 40 && !Object.values(map).includes(j));
      if (j >= 0) { map[k] = j; n++; }
    }
    if (n > best.n) best = { row: i, n, map };
  });
  if (best.n < 2) best = { row: -1, n: 0, map: {} };
  return best;
}
function rowsFrom(grid, start, map, us, sc) {
  const out = []; let bad = 0, opening = null;
  const has = k => map[k] != null && map[k] >= 0;
  for (const r of grid.slice(start + 1)) {
    const d = date(r[map.date], us), desc = String(r[map.desc] == null ? '' : r[map.desc]).replace(/\s+/g, ' ').trim().slice(0, 300);
    let amt = null;
    if (has('debit') || has('credit')) {
      const D = has('debit') ? money(r[map.debit], sc) : 0, C = has('credit') ? money(r[map.credit], sc) : 0;
      if (D || C) amt = Math.abs(C || 0) - Math.abs(D || 0);
    } else if (has('amount')) amt = money(r[map.amount], sc);
    if (!d || !amt) { bad++; continue; }
    const b = has('balance') ? money(r[map.balance], sc) : null;
    const x = { date: d, desc: desc || 'No description', amt, bal: b };
    if (has('cur')) { const k = String(r[map.cur] || '').trim().toUpperCase(); if (/^[A-Z]{3}$/.test(k)) x.cur = k; }
    out.push(x);
  }
  // Statements run oldest first or newest first. Whichever order makes the running balance work wins.
  const fits = a => { const last = {}; let n = 0; for (const t of a) { const k = t.cur || '', p = last[k]; if (p != null && t.bal != null && p + t.amt === t.bal) n++; last[k] = t.bal; } return n; };
  const rev = [...out].reverse(), use = fits(rev) > fits(out) || (fits(rev) === fits(out) && out.length > 1 && out[0].date > out[out.length - 1].date) ? rev : out;
  if (use.length && use[0].bal != null) opening = use[0].bal - use[0].amt;
  const breaks = use.length > 1 && use.every(t => t.bal != null) ? use.length - new Set(use.map(t => t.cur || '')).size - fits(use) : null;
  return { tx: use, bad, opening, breaks };
}

root.Qaid = { VAT, CATS, CAT, ACC, features, train, classify, post, taxOf, exposure, run, reports, parseCSV, money, date, detect, rowsFrom };
if (typeof module !== 'undefined') module.exports = root.Qaid;
})(typeof window !== 'undefined' ? window : globalThis);
