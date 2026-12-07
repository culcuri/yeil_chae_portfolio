import fs from 'fs';
const L=t=>JSON.parse(fs.readFileSync(`${process.env.DATA_DIR||'../company-data'}/data_${t}.json`));
const kp=L('company_kpis'), ls=L('line_summary'); console.log('KPIS',kp); console.log('LINES',ls);
const skus=L('skus'); const S=Object.fromEntries(skus.map(s=>[s.sku_id,s]));
const re=L('reorders'); console.log('REORDERS'); for(const r of re){const d=(a,b)=>a&&b?Math.round((new Date(b)-new Date(a))/864e5):'';console.log(r.sku_id,S[r.sku_id]?.name,'qty',r.qty,'stockout',r.stockout_date,'decide',r.decision_date,'(+',d(r.stockout_date,r.decision_date),'d) ship',r.factory_ship_date,'in',r.warehouse_in_date,'resume',r.sale_resume_date,'| stockout→resume',d(r.stockout_date,r.sale_resume_date),'lead',S[r.sku_id]?.factory_leadtime_days);}
// stockout days and ad on stockout
const inv=L('inventory_daily'), ad=L('ad_daily'), sales=L('sales_daily');
const out=new Set(inv.filter(r=>r.on_hand<=0).map(r=>r.date+'|'+r.sku_id));
const soDays={}; for(const r of inv) if(r.on_hand<=0) soDays[r.sku_id]=(soDays[r.sku_id]||0)+1;
let adTot=0, adOut=0; const adOutBy={}; for(const a of ad){adTot+=a.spend; if(out.has(a.date+'|'+a.sku_id)){adOut+=a.spend; adOutBy[a.sku_id]=(adOutBy[a.sku_id]||0)+a.spend;}}
console.log('AD total',adTot,'on stockout days',adOut,(adOut/adTot*100).toFixed(1)+'%');
console.log('stockout sku-days total',Object.values(soDays).reduce((a,b)=>a+b,0),'skus',Object.keys(soDays).length);
console.log('top stockout', Object.entries(soDays).sort((a,b)=>b[1]-a[1]).slice(0,15).map(([k,v])=>`${k} ${S[k]?.name} ${v}d ad₩${adOutBy[k]||0}`).join('\n'));
// inspection backlog
const insp={}; for(const r of inv){insp[r.date]=(insp[r.date]||0)+r.in_inspection;} const id=Object.entries(insp).sort(); console.log('INSPECTION max', id.reduce((m,x)=>x[1]>m[1]?x:m), 'last',id.at(-1));
// monthly sales/ads
const mon={}; for(const s of sales){const m=s.date.slice(0,7); mon[m]=mon[m]||{u:0,n:0,ad:0}; mon[m].u+=s.units; mon[m].n+=s.net_sales;} for(const a of ad){const m=a.date.slice(0,7); mon[m].ad+=a.spend;} console.log('MONTHLY',mon);
// ad allocation: share of ad spend by bestseller / stock status last 30d
const ret=L('returns_daily'); const rr={}; for(const r of ret) rr[r.reason]=(rr[r.reason]||0)+r.units; const su=sales.reduce((a,s)=>a+s.units,0); console.log('RETURNS',rr,'sold',su);
const cash=L('cash_daily'); console.log('CASH min', cash.reduce((m,c)=>c.balance<m.balance?c:m), 'last', cash.at(-1));
const ev=L('erp_vs_count'); let diff=0,abs=0; for(const e of ev){diff+=e.erp_qty-e.counted_qty; abs+=Math.abs(e.erp_qty-e.counted_qty);} console.log('ERP vs count net',diff,'abs',abs,'rows',ev.length);
